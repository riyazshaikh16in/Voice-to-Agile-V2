"""
Voice-to-Agile MVP — Main Entry Point
=======================================
CLI for running the pipeline end-to-end or launching the Streamlit UI.

Usage:
    # Launch Streamlit UI (default)
    python main.py ui

    # Run pipeline from CLI with text input
    python main.py run --input "Build a hospital management system with HIPAA compliance"

    # Run pipeline from a file
    python main.py run --file requirements.txt

    # Build / rebuild the RAG knowledge base index
    python main.py index

    # Initialize the SQLite database
    python main.py initdb

    # Run all tests
    python main.py test

Version: 2.1.0
"""

import argparse
import sys
import os
import json

# Ensure project root on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def cmd_ui(args):
    """Launch Streamlit UI."""
    import subprocess
    project_root = os.path.dirname(os.path.abspath(__file__))
    ui_path = os.path.join(project_root, "ui", "app.py")
    print("Launching Streamlit UI...")
    subprocess.run(
        ["streamlit", "run", ui_path, "--server.port=8501"],
        cwd=project_root,  # Run from project root so imports resolve
    )


def cmd_run(args):
    """Run pipeline from CLI."""
    from config.settings import validate_config
    from orchestration.runner import PipelineRunner

    # Validate config before running
    missing = validate_config()
    if missing:
        print(f"ERROR: Missing configuration: {', '.join(missing)}")
        sys.exit(1)

    # Get input text
    if args.file:
        if not os.path.exists(args.file):
            print(f"ERROR: File not found: {args.file}")
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8") as f:
            raw_input = f.read()
        input_type = "document"
    elif args.input:
        raw_input = args.input
        input_type = "text"
    else:
        print("ERROR: Provide --input TEXT or --file PATH")
        sys.exit(1)

    print(f"Input: {len(raw_input)} chars ({input_type})")
    print("-" * 60)

    # Initialize and run
    runner = PipelineRunner()
    session_id = runner.start(raw_input, input_type=input_type)
    print(f"Session: {session_id}")

    try:
        # Auto-approve all gates for CLI mode
        final_state = runner.run_full(auto_approve=True)

        # Print summary
        summary = runner.get_progress_summary()
        print("\n" + "=" * 60)
        print("PIPELINE COMPLETE")
        print("=" * 60)
        print(f"Stage: {summary['stage']}")
        print(f"Progress: {summary['progress']}%")

        if summary.get("errors"):
            print(f"\nErrors ({len(summary['errors'])}):")
            for err in summary["errors"]:
                print(f"  ❌ {err}")

        if summary.get("warnings"):
            print(f"\nWarnings ({len(summary['warnings'])}):")
            for warn in summary["warnings"]:
                print(f"  ⚠️  {warn}")

        # Print backlog summary
        skeleton = final_state.get("backlog_skeleton")
        if skeleton:
            print(f"\nBacklog: {len(skeleton.modules)} modules, {skeleton.total_stories} stories")
            for mod in skeleton.modules:
                print(f"  📦 {mod.module_id}: {mod.name} ({len(mod.epics)} epics)")

        expanded = final_state.get("expanded_stories", [])
        if expanded:
            print(f"\nExpanded Stories: {len(expanded)}")
            total_ac = sum(len(s.acceptance_criteria) for s in expanded)
            total_tests = sum(len(s.test_scenarios) for s in expanded)
            print(f"  Acceptance Criteria: {total_ac}")
            print(f"  Test Scenarios: {total_tests}")

        compliance = final_state.get("compliance_mappings", [])
        if compliance:
            frameworks = set(m.framework for m in compliance)
            print(f"\nCompliance: {len(compliance)} mappings across {', '.join(frameworks)}")

        deps = final_state.get("dependency_graph")
        if deps:
            print(f"\nDependencies: {len(deps.edges)} edges, critical path: {len(deps.critical_path)} nodes")

        # Export to JSON if requested
        if args.output:
            from models.state import get_state_summary
            output_data = get_state_summary(final_state)
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(output_data, f, indent=2, default=str)
            print(f"\nOutput saved to: {args.output}")

        # Export to Excel if requested
        if args.xlsx:
            from export.xlsx_export import export_backlog
            export_backlog(final_state, args.xlsx)
            print(f"Excel export saved to: {args.xlsx}")

    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        sys.exit(1)


def cmd_index(args):
    """Build/rebuild RAG knowledge base index."""
    from rag.embeddings import EmbeddingManager

    manager = EmbeddingManager()

    if args.reset:
        print("Resetting existing index...")
        manager.reset_index()

    count = manager.build_index()
    print(f"Indexed {count} chunks into ChromaDB")

    stats = manager.get_collection_stats()
    print(f"Collection: {stats['name']} ({stats['count']} total chunks)")


def cmd_initdb(args):
    """Initialize SQLite database."""
    from database.db import DatabaseManager

    with DatabaseManager() as db:
        db.init_db()
        print(f"Database initialized at: {db.db_path}")


def cmd_test(args):
    """Run test suite."""
    import subprocess
    cmd = ["python", "-m", "pytest", "tests/", "-v"]
    if args.coverage:
        cmd.extend(["--cov=.", "--cov-report=term-missing"])
    if args.marker:
        cmd.extend(["-m", args.marker])
    subprocess.run(cmd)


def main():
    parser = argparse.ArgumentParser(
        description="Voice-to-Agile MVP — AI-Powered Agile Backlog Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py ui                                    # Launch Streamlit
  python main.py run --input "Build a CRM system"      # CLI pipeline
  python main.py run --file reqs.txt --xlsx output.xlsx # File input + Excel export
  python main.py index                                 # Build RAG index
  python main.py initdb                                # Init database
  python main.py test --coverage                       # Run tests
        """,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # UI command
    subparsers.add_parser("ui", help="Launch Streamlit UI")

    # Run command
    run_parser = subparsers.add_parser("run", help="Run pipeline from CLI")
    run_parser.add_argument("--input", "-i", type=str, help="Raw requirements text")
    run_parser.add_argument("--file", "-f", type=str, help="Path to requirements file")
    run_parser.add_argument("--output", "-o", type=str, help="JSON output path")
    run_parser.add_argument("--xlsx", "-x", type=str, help="Excel output path")

    # Index command
    index_parser = subparsers.add_parser("index", help="Build RAG knowledge base index")
    index_parser.add_argument("--reset", action="store_true", help="Reset existing index")

    # InitDB command
    subparsers.add_parser("initdb", help="Initialize SQLite database")

    # Test command
    test_parser = subparsers.add_parser("test", help="Run test suite")
    test_parser.add_argument("--coverage", action="store_true", help="Include coverage report")
    test_parser.add_argument("--marker", "-m", type=str, help="Run specific marker (e.g., 'unit')")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    commands = {
        "ui": cmd_ui,
        "run": cmd_run,
        "index": cmd_index,
        "initdb": cmd_initdb,
        "test": cmd_test,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
