-- Voice-to-Agile MVP Database Schema
-- SQLite
-- Owner: Abhishek (Team 1)
-- Version: 1.0.0

-- Enable foreign keys (must run at connection time)
PRAGMA foreign_keys = ON;

-- ============== SESSIONS ==============
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    current_stage TEXT DEFAULT 'initialized',
    input_type TEXT DEFAULT 'text' CHECK(input_type IN ('text', 'voice', 'document')),
    raw_input TEXT,
    status TEXT DEFAULT 'active' CHECK(status IN ('active', 'completed', 'error'))
);
CREATE INDEX IF NOT EXISTS idx_sessions_session_id ON sessions(session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);

-- ============== PROBLEM BRIEFS ==============
CREATE TABLE IF NOT EXISTS problem_briefs (
    id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL,
    domain_name TEXT NOT NULL,
    business_entities TEXT NOT NULL,   -- JSON array
    user_personas TEXT NOT NULL,       -- JSON array
    functional_areas TEXT NOT NULL,    -- JSON array
    constraints TEXT,                  -- JSON array
    compliance_hints TEXT,             -- JSON array
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_problem_briefs_session ON problem_briefs(session_id);

-- ============== MODULES ==============
CREATE TABLE IF NOT EXISTS modules (
    id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL,
    module_id TEXT NOT NULL,           -- MOD-001
    name TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE,
    UNIQUE(session_id, module_id)
);
CREATE INDEX IF NOT EXISTS idx_modules_session ON modules(session_id);

-- ============== EPICS ==============
CREATE TABLE IF NOT EXISTS epics (
    id INTEGER PRIMARY KEY,
    module_id INTEGER NOT NULL,
    epic_id TEXT NOT NULL,             -- EPIC-001
    title TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (module_id) REFERENCES modules(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_epics_module ON epics(module_id);

-- ============== STORIES ==============
CREATE TABLE IF NOT EXISTS stories (
    id INTEGER PRIMARY KEY,
    epic_id INTEGER NOT NULL,
    story_id TEXT NOT NULL,            -- US-001
    title TEXT NOT NULL,
    as_a TEXT NOT NULL,
    i_want TEXT NOT NULL,
    so_that TEXT NOT NULL,
    full_description TEXT,
    priority TEXT DEFAULT 'should-have'
        CHECK(priority IN ('must-have', 'should-have', 'could-have', 'wont-have')),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (epic_id) REFERENCES epics(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_stories_epic ON stories(epic_id);
CREATE INDEX IF NOT EXISTS idx_stories_priority ON stories(priority);

-- ============== ACCEPTANCE CRITERIA ==============
CREATE TABLE IF NOT EXISTS acceptance_criteria (
    id INTEGER PRIMARY KEY,
    story_id INTEGER NOT NULL,
    ac_id TEXT NOT NULL,               -- AC-001
    given_clause TEXT NOT NULL,
    when_clause TEXT NOT NULL,
    then_clause TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (story_id) REFERENCES stories(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_ac_story ON acceptance_criteria(story_id);

-- ============== TEST SCENARIOS ==============
CREATE TABLE IF NOT EXISTS test_scenarios (
    id INTEGER PRIMARY KEY,
    story_id INTEGER NOT NULL,
    test_id TEXT NOT NULL,             -- TEST-001
    name TEXT NOT NULL,
    test_type TEXT NOT NULL CHECK(test_type IN ('positive', 'negative', 'boundary', 'integration')),
    steps TEXT NOT NULL,
    expected_result TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (story_id) REFERENCES stories(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_tests_story ON test_scenarios(story_id);
CREATE INDEX IF NOT EXISTS idx_tests_type ON test_scenarios(test_type);

-- ============== COMPLIANCE MAPPINGS ==============
CREATE TABLE IF NOT EXISTS compliance_mappings (
    id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL,
    control_id TEXT NOT NULL,
    control_name TEXT NOT NULL,
    framework TEXT NOT NULL,
    coverage_level TEXT NOT NULL CHECK(coverage_level IN ('full', 'partial', 'none')),
    linked_story_ids TEXT,             -- JSON array
    rationale TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_compliance_session ON compliance_mappings(session_id);
CREATE INDEX IF NOT EXISTS idx_compliance_framework ON compliance_mappings(framework);

-- ============== DEPENDENCY EDGES ==============
CREATE TABLE IF NOT EXISTS dependency_edges (
    id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL,
    from_id TEXT NOT NULL,
    to_id TEXT NOT NULL,
    dependency_type TEXT NOT NULL CHECK(dependency_type IN ('requires', 'blocks', 'related_to')),
    description TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_deps_session ON dependency_edges(session_id);
CREATE INDEX IF NOT EXISTS idx_deps_from ON dependency_edges(from_id);
CREATE INDEX IF NOT EXISTS idx_deps_to ON dependency_edges(to_id);

-- ============== STAGE TIMINGS ==============
CREATE TABLE IF NOT EXISTS stage_timings (
    id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL,
    stage_name TEXT NOT NULL,
    duration_seconds REAL NOT NULL,
    started_at TEXT,
    completed_at TEXT,
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE,
    UNIQUE(session_id, stage_name)
);
CREATE INDEX IF NOT EXISTS idx_timings_session ON stage_timings(session_id);
