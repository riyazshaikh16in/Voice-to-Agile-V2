"""
Excel Export Module.
=====================
Exports pipeline results to formatted .xlsx files using openpyxl.

Sheets:
1. Backlog: All stories with details
2. Acceptance Criteria: GWT format
3. Test Scenarios: All tests
4. Compliance: Framework mappings
5. Dependencies: Edge list

Owner: Dhayananth (Team 2)
Version: 1.0.0
"""

import os
from datetime import datetime
from typing import Dict, Optional

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from models.state import AgentState


# Style constants
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
HEADER_FILL = PatternFill(start_color="2B579A", end_color="2B579A", fill_type="solid")
HEADER_ALIGNMENT = Alignment(horizontal="center", vertical="center", wrap_text=True)
CELL_ALIGNMENT = Alignment(vertical="top", wrap_text=True)
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)
GATE_APPROVED_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
MUST_HAVE_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")


def _style_header_row(ws, num_cols: int):
    """Apply header styling to first row."""
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = HEADER_ALIGNMENT
        cell.border = THIN_BORDER


def _auto_width(ws, min_width: int = 12, max_width: int = 50):
    """Auto-adjust column widths."""
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        adjusted = min(max(max_len + 2, min_width), max_width)
        ws.column_dimensions[col_letter].width = adjusted


def _write_backlog_sheet(wb: Workbook, state: AgentState):
    """Write Backlog sheet with all stories."""
    ws = wb.active
    ws.title = "Backlog"

    headers = [
        "Module ID", "Module", "Epic ID", "Epic", "Story ID",
        "Title", "As a", "I want", "So that", "Priority", "Description",
    ]
    ws.append(headers)
    _style_header_row(ws, len(headers))

    skeleton = state.get("backlog_skeleton")
    expanded = state.get("expanded_stories", [])
    expanded_map = {}
    for es in expanded:
        expanded_map[es.story_stub.story_id] = es

    if skeleton:
        for mod in skeleton.modules:
            for epic in mod.epics:
                for story in epic.stories:
                    es = expanded_map.get(story.story_id)
                    row = [
                        mod.module_id, mod.name,
                        epic.epic_id, epic.title,
                        story.story_id, story.title,
                        story.as_a, story.i_want, story.so_that,
                        es.priority if es else "should-have",
                        es.full_description if es else "",
                    ]
                    ws.append(row)

                    # Highlight must-have stories
                    if es and es.priority == "must-have":
                        for col in range(1, len(headers) + 1):
                            ws.cell(row=ws.max_row, column=col).fill = MUST_HAVE_FILL

    _auto_width(ws)
    ws.auto_filter.ref = ws.dimensions


def _write_ac_sheet(wb: Workbook, state: AgentState):
    """Write Acceptance Criteria sheet."""
    ws = wb.create_sheet("Acceptance Criteria")

    headers = ["Story ID", "Story Title", "AC ID", "Given", "When", "Then"]
    ws.append(headers)
    _style_header_row(ws, len(headers))

    for es in state.get("expanded_stories", []):
        for ac in es.acceptance_criteria:
            ws.append([
                es.story_stub.story_id,
                es.story_stub.title,
                ac.ac_id,
                ac.given_clause,
                ac.when_clause,
                ac.then_clause,
            ])

    _auto_width(ws)
    ws.auto_filter.ref = ws.dimensions


def _write_tests_sheet(wb: Workbook, state: AgentState):
    """Write Test Scenarios sheet."""
    ws = wb.create_sheet("Test Scenarios")

    headers = ["Story ID", "Test ID", "Name", "Type", "Steps", "Expected Result"]
    ws.append(headers)
    _style_header_row(ws, len(headers))

    for es in state.get("expanded_stories", []):
        for test in es.test_scenarios:
            ws.append([
                es.story_stub.story_id,
                test.test_id,
                test.name,
                test.test_type,
                test.steps,
                test.expected_result,
            ])

    _auto_width(ws)
    ws.auto_filter.ref = ws.dimensions


def _write_compliance_sheet(wb: Workbook, state: AgentState):
    """Write Compliance Mappings sheet."""
    ws = wb.create_sheet("Compliance")

    headers = [
        "Framework", "Control ID", "Control Name",
        "Coverage", "Linked Stories", "Rationale",
    ]
    ws.append(headers)
    _style_header_row(ws, len(headers))

    for mapping in state.get("compliance_mappings", []):
        ws.append([
            mapping.framework,
            mapping.control_id,
            mapping.control_name,
            mapping.coverage_level,
            ", ".join(mapping.linked_story_ids),
            mapping.rationale,
        ])

    _auto_width(ws)
    ws.auto_filter.ref = ws.dimensions


def _write_dependencies_sheet(wb: Workbook, state: AgentState):
    """Write Dependencies sheet."""
    ws = wb.create_sheet("Dependencies")

    headers = ["From", "To", "Type", "Description"]
    ws.append(headers)
    _style_header_row(ws, len(headers))

    dep_graph = state.get("dependency_graph")
    if dep_graph:
        for edge in dep_graph.edges:
            ws.append([
                edge.from_id,
                edge.to_id,
                edge.dependency_type,
                edge.description,
            ])

        # Add critical path info
        ws.append([])
        ws.append(["CRITICAL PATH"])
        ws.cell(row=ws.max_row, column=1).font = Font(bold=True)
        ws.append([" → ".join(dep_graph.critical_path)])

    _auto_width(ws)


def _write_summary_sheet(wb: Workbook, state: AgentState):
    """Write Summary sheet with pipeline stats."""
    ws = wb.create_sheet("Summary")

    ws.append(["Voice-to-Agile Pipeline Report"])
    ws.cell(row=1, column=1).font = Font(size=14, bold=True)

    ws.append([])
    ws.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws.append(["Session ID", state.get("session_id", "N/A")])

    pb = state.get("problem_brief")
    if pb:
        ws.append(["Domain", pb.domain_name])
        ws.append(["Entities", ", ".join(pb.business_entities)])
        ws.append(["Personas", ", ".join(pb.user_personas)])
        ws.append(["Compliance", ", ".join(pb.compliance_hints) or "None"])

    ws.append([])
    ws.append(["METRICS"])
    ws.cell(row=ws.max_row, column=1).font = Font(bold=True)

    skeleton = state.get("backlog_skeleton")
    if skeleton:
        ws.append(["Modules", len(skeleton.modules)])
        ws.append(["Total Stories", skeleton.total_stories])

    ws.append(["Expanded Stories", len(state.get("expanded_stories", []))])
    ws.append(["Compliance Mappings", len(state.get("compliance_mappings", []))])

    dep_graph = state.get("dependency_graph")
    if dep_graph:
        ws.append(["Dependencies", len(dep_graph.edges)])

    _auto_width(ws)
    # Move summary to first position
    wb.move_sheet(ws, offset=-(len(wb.sheetnames) - 1))


def export_to_xlsx(state: AgentState, output_path: str = None) -> str:
    """
    Export full pipeline results to Excel.

    Args:
        state: Final AgentState from pipeline
        output_path: Output file path (auto-generated if None)

    Returns:
        Path to generated .xlsx file
    """
    if output_path is None:
        session_id = state.get("session_id", "unknown")[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"backlog_export_{session_id}_{timestamp}.xlsx"

    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)

    wb = Workbook()

    _write_backlog_sheet(wb, state)
    _write_ac_sheet(wb, state)
    _write_tests_sheet(wb, state)
    _write_compliance_sheet(wb, state)
    _write_dependencies_sheet(wb, state)
    _write_summary_sheet(wb, state)

    wb.save(output_path)
    print(f"Export: Saved to {output_path}")
    return output_path


__all__ = ["export_to_xlsx"]
