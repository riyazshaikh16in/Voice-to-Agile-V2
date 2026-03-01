# 🎙️ Voice-to-Agile MVP

**AI-Powered Agile Backlog Generator** — Converts natural language (voice or text) requirements into structured, compliance-mapped Agile backlogs using a Test-First (BDD) approach.

> Outskill AI Fellowship — Cohort 3 | Version 2.1.0

---

## Overview

Voice-to-Agile is a 7-agent LangGraph pipeline that transforms raw project descriptions into production-ready Agile backlogs with:

- **Modules, Epics, and User Stories** (As a / I want / So that format)
- **Test Cases designed FIRST** (BDD/Test-Driven approach — positive, negative, boundary)
- **Acceptance Criteria derived from each Test Case** (Given-When-Then, 1:1 linked)
- **Compliance Mappings** across 7 frameworks (HIPAA, SOC2, GDPR, ISO 27001, PCI-DSS, RBI, FERPA)
- **Dependency Graphs** with critical path analysis
- **LLM-as-Judge Evaluation** (5 dimensions, scored 0–5)

Three **human approval gates** ensure quality at every stage.

---

## Architecture

```
Input (Voice/Text)
    │
    ▼
┌─────────────────────────┐
│  Agent 1: Intake        │  Extract ProblemBrief from raw input
│  Agent 2: RAG Retrieval │  Enrich with knowledge base (ChromaDB)
│  Agent 3: Elicitation   │  Generate clarification questions
└────────────┬────────────┘
             ▼
        ╔═══════════╗
        ║  GATE 1   ║  User reviews & answers questions
        ╚═════╤═════╝
              ▼
┌─────────────────────────┐
│  Agent 4: Skeleton      │  Generate backlog (modules/epics/stories)
└────────────┬────────────┘
             ▼
        ╔═══════════╗
        ║  GATE 2   ║  User reviews backlog structure
        ╚═════╤═════╝
              ▼
┌─────────────────────────┐
│  Agent 5: Expansion     │  Test-First: TC → AC (BDD approach)
└────────────┬────────────┘
             ▼
        ╔═══════════╗
        ║  GATE 3   ║  User reviews expanded stories
        ╚═════╤═════╝
              ▼
┌─────────────────────────┐
│  Agent 6: Compliance    │  Map to 7 regulatory frameworks
│  Agent 7: Dependencies  │  Build dependency graph + critical path
└────────────┬────────────┘
             ▼
        📊 Results + 📥 Export
```

### Agent Ownership

| Agent | Function | Owner |
|-------|----------|-------|
| Agent 1 | Extract ProblemBrief from raw input | Vijay (Team 1) |
| Agent 2 | Enrich with RAG knowledge base (ChromaDB + all-MiniLM-L6-v2) | Raushan (Team 2) |
| Agent 3 | Generate clarification questions (scope/priority/technical/compliance) | Dr. Michael (Team 3) |
| Agent 4 | Generate BacklogSkeleton (3–5 modules, 2–3 epics each, 3–5 stories each) | Vijay (Team 1) |
| Agent 5 | Test-First Expansion: TC → AC with 1:1 linkage (BDD methodology) | Dr. Michael (Team 3) |
| Agent 6 | Map stories to compliance controls (7 frameworks, real control IDs) | Riyaz (Team 3) |
| Agent 7 | Build dependency graph + identify critical path | Riyaz (Team 3) |

---

## Test-First Expansion (BDD Approach)

Agent 5 follows **Behavior-Driven Development** methodology:

1. **Design Test Cases first** — "How would I verify this story works?"
2. **Derive Acceptance Criteria from each test** — "What business rule does this test prove?"

This produces a clean traceability chain:

```
User Story (US-001)
  ├── TEST-001 [positive] Verify successful account opening
  │     └── AC-001: Given valid KYC → When submit → Then account created
  ├── TEST-002 [negative] Verify rejection with invalid docs
  │     └── AC-002: Given expired ID → When attempt eKYC → Then rejected with error
  └── TEST-003 [boundary] Verify concurrent session handling
        └── AC-003: Given active session → When second login → Then first invalidated
```

Each story gets exactly **3 Test Cases** and **3 Acceptance Criteria** with 1:1 mapping.

---

## Compliance Frameworks (7 Supported)

| Framework | Controls | Use Case |
|-----------|----------|----------|
| **HIPAA** | 9 controls (164.308–164.312) | Healthcare / ePHI protection |
| **SOC2** | 7 controls (CC6–CC8) | SaaS / infrastructure security |
| **GDPR** | 10 articles (Art.5–Art.33) | EU data privacy |
| **ISO 27001** | 6 controls (A.5–A.8) | Information security management |
| **PCI-DSS** | 12 requirements (Req.1–Req.12) | Payment card data security |
| **RBI** | 8 controls (KYC, STR, CSCRF, etc.) | Indian banking regulations |
| **FERPA** | 6 sections (99.3–99.35) | US student education records |

The compliance agent uses **fuzzy matching** — inputs like "RBI guidelines", "PCI DSS", or "pci-dss" all resolve correctly.

---

## Tech Stack

| Package | Version | Purpose |
|---------|---------|---------|
| Python | 3.11.9 | Runtime |
| Pydantic | ≥2.8.0 | Schema validation (14 models) |
| LangChain Core | ≥0.3.0 | Prompt templates |
| LangChain OpenAI | ≥0.2.0 | GPT-4o-mini integration |
| LangGraph | ≥0.2.0 | Pipeline graph definition |
| OpenAI | ≥1.40.0 | GPT-4o-mini model |
| Streamlit | ≥1.40.0 | Web UI (5 pages) |
| ChromaDB | ≥0.5.0 | Vector store for RAG |
| sentence-transformers | ≥3.0.0 | Embeddings (all-MiniLM-L6-v2) |
| openpyxl | ≥3.1.2 | Excel export |
| pytest | ≥8.0.0 | Testing |

---

## Quick Start

### 1. Clone and Setup

```bash
git clone <repo-url>
cd voice-to-agile
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env:
#   OPENAI_API_KEY=sk-...
#   HF_TOKEN=hf_...  (optional)
```

### 3. Initialize

```bash
# Build RAG knowledge base index (132 chunks from 5 markdown files)
python main.py index

# Initialize SQLite database
python main.py initdb
```

### 4. Run

```bash
# Launch Streamlit UI (recommended)
python main.py ui

# CLI mode (auto-approves all gates)
python main.py run --input "Build a hospital management system with HIPAA compliance"

# CLI with Excel export
python main.py run --file requirements.txt --xlsx output.xlsx
```

---

## Pipeline Execution (Phase-Based)

The `PipelineRunner` executes agents **phase by phase** so Streamlit can pause at human gates:

| Phase | Agents | Gate |
|-------|--------|------|
| Phase 1 | Intake → RAG → Elicitation | Gate 1 (review questions) |
| Phase 2 | Skeleton | Gate 2 (review backlog) |
| Phase 3 | Expansion (Test-First) | Gate 3 (review TC + AC) |
| Phase 4 | Compliance → Dependencies | Pipeline Complete |

State is preserved between phases — approving Gate 1 continues to Agent 4, not back to Agent 1.

---

## Project Structure

```
voice-to-agile/
├── main.py                          # CLI entry (ui, run, index, initdb, test)
├── requirements.txt                 # Dependencies (flexible pins)
├── Dockerfile                       # Container deployment
├── .env.example                     # Environment template
├── config/
│   ├── settings.py                  # Central config (API keys, paths, temperatures)
│   ├── logging_config.py            # Logging setup
│   └── prompts/                     # Versioned YAML-header prompt templates
│       ├── intake.txt               # Agent 1 prompt
│       ├── rag_retrieval.txt        # Agent 2 prompt
│       ├── elicitation.txt          # Agent 3 prompt
│       ├── skeleton.txt             # Agent 4 prompt
│       ├── expansion.txt            # Agent 5 prompt (Test-First BDD v3.0)
│       ├── compliance.txt           # Agent 6 prompt
│       └── dependencies.txt         # Agent 7 prompt
├── models/
│   ├── schemas.py                   # 14 Pydantic v2 models (w/ TestScenario.linked_ac_id)
│   └── state.py                     # AgentState TypedDict + helpers
├── agents/
│   ├── intake.py                    # Agent 1: Extract ProblemBrief
│   ├── rag_retrieval.py             # Agent 2: RAG enrichment
│   ├── elicitation.py               # Agent 3: Clarification questions
│   ├── skeleton.py                  # Agent 4: BacklogSkeleton
│   ├── expansion.py                 # Agent 5: Test-First expansion (TC → AC)
│   ├── compliance.py                # Agent 6: 7-framework compliance mapping
│   ├── dependencies.py              # Agent 7: Dependency graph
│   └── transcriber.py               # Whisper API voice transcription
├── orchestration/
│   ├── graph_builder.py             # LangGraph StateGraph (7 agents + 3 gates)
│   ├── human_gates.py               # Gate routing functions
│   └── runner.py                    # PipelineRunner (phase-based execution)
├── rag/
│   ├── chunker.py                   # Document chunking (paragraph + sentence aware)
│   └── embeddings.py                # sentence-transformers + ChromaDB indexing
├── database/
│   ├── schema.sql                   # SQLite schema
│   └── db.py                        # DatabaseManager class
├── guardrails/
│   ├── input_guard.py               # Input validation + prompt injection detection
│   └── output_guard.py              # Output validation + hallucination checks
├── evaluation/
│   ├── llm_judge.py                 # LLM-as-Judge (5 dimensions, 0–5 scoring)
│   └── rag_metrics.py               # RAG retrieval quality metrics
├── export/
│   └── xlsx_export.py               # Excel export (5 styled sheets)
├── ui/
│   ├── app.py                       # Streamlit main app + page routing
│   ├── page_input.py                # Input (text/voice/file upload)
│   ├── page_pipeline.py             # Pipeline progress + gate detection
│   ├── page_gate_review.py          # Gate review (TC→AC display for Gate 3)
│   ├── page_results.py              # Results visualization
│   └── page_export.py               # Excel download
├── data/
│   ├── knowledge_base/              # RAG source documents
│   │   ├── hipaa_controls.md
│   │   ├── soc2_controls.md
│   │   ├── gdpr_articles.md
│   │   ├── iso27001_controls.md
│   │   └── agile_practices.md
│   ├── chroma_db/                   # Vector store (generated)
│   └── eval_reports/                # Evaluation reports (generated)
├── tests/
│   ├── conftest.py                  # Shared fixtures
│   ├── test_schema_contracts.py     # Schema validation (14 models)
│   ├── test_integration.py          # Integration tests (mocked LLM)
│   ├── test_e2e.py                  # End-to-end tests
│   └── fixtures/
│       ├── sample_input.json
│       └── sample_state.json
└── .github/
    └── workflows/
        └── ci.yml                   # CI: lint, schema check, test, Docker build
```

---

## Team Structure

| Team | Members | Responsibility |
|------|---------|----------------|
| Team Lead | Kaustubh | Repository admin, integration, merge authority |
| Team 1 | Vijay + Abhishek | Schemas, State, Database, Agents 1 & 4 |
| Team 2 | Raushan + Dhayananth | RAG pipeline, Streamlit UI, Agent 2, Export |
| Team 3 | Dr. Michael + Riyaz | LangGraph orchestration, Agents 3/5/6/7 |
| Team 4 | Shamim + Mahendra | QA, Guardrails, LLM-as-Judge evaluation |

---

## Git Workflow

- **Branches:** `main` (protected) → `develop` → `feature/team-X-*`
- **Merge Window:** 4:00–6:00 PM IST daily
- **Schema Freeze:** February 28, 2026 (changes require Vijay + Kaustubh approval)
- **PR Reviews:** Kaustubh approval required for `develop` → `main`

---

## Testing

```bash
python main.py test              # All tests
python main.py test --coverage   # With coverage report
pytest tests/ -m "unit" -v       # Unit tests only
pytest tests/ -m "not requires_api" -v  # Skip API-dependent tests
```

---

## Docker

```bash
docker build -t voice-to-agile .
docker run -p 8501:8501 --env-file .env voice-to-agile
# Access at http://localhost:8501
```

---

## Example Domains Tested

| Domain | Compliance Frameworks | Stories Generated |
|--------|-----------------------|-------------------|
| Hospital Management System | HIPAA, SOC2 | 25–30 stories |
| Digital Banking Application | RBI, PCI-DSS, SOC2 | 30–35 stories |
| University LMS | FERPA | 20–25 stories |
| E-Commerce Platform | SOC2, GDPR | 25–30 stories |

---

## License

Internal project — Outskill AI Fellowship Cohort 3.