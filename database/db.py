"""
Database Manager for Voice-to-Agile MVP.
=========================================
This module provides all database operations using SQLite.

Owner: Abhishek (Team 1)
Version: 1.0.0
"""

import sqlite3
import json
import os
from typing import List, Dict, Optional, Any
from datetime import datetime
from config.settings import DATABASE_PATH


class DatabaseError(Exception):
    """Custom exception for database errors."""
    pass


class DatabaseManager:
    """
    Manages all database operations for Voice-to-Agile.

    Usage:
        db = DatabaseManager()
        db.init_db()
        db.create_session(session_id)
        # ... use methods ...
        db.close()

    Or use context manager:
        with DatabaseManager() as db:
            db.create_session(session_id)
    """

    def __init__(self, db_path: str = None):
        """
        Initialize database connection.

        Args:
            db_path: Path to SQLite database file. Use ':memory:' for testing.
        """
        self.db_path = db_path or DATABASE_PATH
        self._conn = None

        # Ensure directory exists (skip for in-memory)
        if self.db_path != ":memory:":
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

    def connect(self) -> sqlite3.Connection:
        """Get or create database connection."""
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON")
        return self._conn

    @property
    def conn(self) -> sqlite3.Connection:
        """Connection property with auto-connect."""
        return self.connect()

    def close(self):
        """Close database connection."""
        if self._conn:
            self._conn.close()
            self._conn = None

    def init_db(self, schema_path: str = None):
        """
        Initialize database with schema.

        Args:
            schema_path: Path to schema.sql file
        """
        if schema_path is None:
            schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")

        if not os.path.exists(schema_path):
            raise DatabaseError(f"Schema file not found: {schema_path}")

        with open(schema_path, "r") as f:
            schema_sql = f.read()

        self.conn.executescript(schema_sql)
        self.conn.commit()

    # ============== SESSION METHODS ==============

    def create_session(
        self, session_id: str, raw_input: str = "", input_type: str = "text"
    ) -> int:
        """
        Create a new pipeline session.

        Args:
            session_id: Unique session identifier
            raw_input: Initial user input
            input_type: Type of input (text/voice/document)

        Returns:
            Database row ID
        """
        cursor = self.conn.execute(
            """INSERT INTO sessions (session_id, raw_input, input_type)
               VALUES (?, ?, ?)""",
            (session_id, raw_input, input_type),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session by ID."""
        cursor = self.conn.execute(
            "SELECT * FROM sessions WHERE session_id = ?", (session_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_session_stage(self, session_id: str, stage: str):
        """Update current pipeline stage."""
        self.conn.execute(
            """UPDATE sessions
               SET current_stage = ?, updated_at = datetime('now')
               WHERE session_id = ?""",
            (stage, session_id),
        )
        self.conn.commit()

    def update_session_status(self, session_id: str, status: str):
        """Update session status (active/completed/error)."""
        self.conn.execute(
            """UPDATE sessions
               SET status = ?, updated_at = datetime('now')
               WHERE session_id = ?""",
            (status, session_id),
        )
        self.conn.commit()

    # ============== PROBLEM BRIEF METHODS ==============

    def save_problem_brief(self, session_id: str, problem_brief) -> int:
        """
        Save problem brief from Agent 1.

        Args:
            session_id: Session identifier
            problem_brief: ProblemBrief Pydantic model

        Returns:
            Database row ID
        """
        cursor = self.conn.execute(
            """INSERT INTO problem_briefs
               (session_id, domain_name, business_entities, user_personas,
                functional_areas, constraints, compliance_hints)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                session_id,
                problem_brief.domain_name,
                json.dumps(problem_brief.business_entities),
                json.dumps(problem_brief.user_personas),
                json.dumps(problem_brief.functional_areas),
                json.dumps(problem_brief.constraints),
                json.dumps(problem_brief.compliance_hints),
            ),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_problem_brief(self, session_id: str) -> Optional[Dict]:
        """Get problem brief for session."""
        cursor = self.conn.execute(
            "SELECT * FROM problem_briefs WHERE session_id = ?", (session_id,)
        )
        row = cursor.fetchone()
        if not row:
            return None
        result = dict(row)
        result["business_entities"] = json.loads(result["business_entities"])
        result["user_personas"] = json.loads(result["user_personas"])
        result["functional_areas"] = json.loads(result["functional_areas"])
        result["constraints"] = json.loads(result["constraints"] or "[]")
        result["compliance_hints"] = json.loads(result["compliance_hints"] or "[]")
        return result

    # ============== BACKLOG METHODS ==============

    def save_module(self, session_id: str, module) -> int:
        """Save a module from Agent 4."""
        cursor = self.conn.execute(
            """INSERT INTO modules (session_id, module_id, name, description)
               VALUES (?, ?, ?, ?)""",
            (session_id, module.module_id, module.name, module.description),
        )
        self.conn.commit()
        return cursor.lastrowid

    def save_epic(self, module_db_id: int, epic) -> int:
        """Save an epic."""
        cursor = self.conn.execute(
            """INSERT INTO epics (module_id, epic_id, title, description)
               VALUES (?, ?, ?, ?)""",
            (module_db_id, epic.epic_id, epic.title, epic.description),
        )
        self.conn.commit()
        return cursor.lastrowid

    def save_story(self, epic_db_id: int, story, priority: str = "should-have") -> int:
        """Save a user story."""
        cursor = self.conn.execute(
            """INSERT INTO stories
               (epic_id, story_id, title, as_a, i_want, so_that, priority)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                epic_db_id,
                story.story_id,
                story.title,
                story.as_a,
                story.i_want,
                story.so_that,
                priority,
            ),
        )
        self.conn.commit()
        return cursor.lastrowid

    def save_backlog_skeleton(self, session_id: str, skeleton) -> Dict[str, int]:
        """
        Save complete backlog skeleton.

        Args:
            session_id: Session identifier
            skeleton: BacklogSkeleton Pydantic model

        Returns:
            Dictionary of saved IDs
        """
        stats = {"modules": 0, "epics": 0, "stories": 0}
        for module in skeleton.modules:
            module_db_id = self.save_module(session_id, module)
            stats["modules"] += 1
            for epic in module.epics:
                epic_db_id = self.save_epic(module_db_id, epic)
                stats["epics"] += 1
                for story in epic.stories:
                    self.save_story(epic_db_id, story)
                    stats["stories"] += 1
        return stats

    def get_full_backlog(self, session_id: str) -> Dict:
        """Get complete backlog for session. Returns nested structure."""
        modules_cursor = self.conn.execute(
            "SELECT * FROM modules WHERE session_id = ? ORDER BY module_id",
            (session_id,),
        )
        result = {"modules": [], "total_stories": 0}

        for mod_row in modules_cursor:
            module = dict(mod_row)
            module["epics"] = []
            epics_cursor = self.conn.execute(
                "SELECT * FROM epics WHERE module_id = ? ORDER BY epic_id",
                (mod_row["id"],),
            )
            for epic_row in epics_cursor:
                epic = dict(epic_row)
                epic["stories"] = []
                stories_cursor = self.conn.execute(
                    "SELECT * FROM stories WHERE epic_id = ? ORDER BY story_id",
                    (epic_row["id"],),
                )
                for story_row in stories_cursor:
                    story = dict(story_row)
                    epic["stories"].append(story)
                    result["total_stories"] += 1
                module["epics"].append(epic)
            result["modules"].append(module)
        return result

    # ============== STORY DETAILS METHODS ==============

    def save_acceptance_criteria(self, story_db_id: int, ac) -> int:
        """Save acceptance criterion."""
        cursor = self.conn.execute(
            """INSERT INTO acceptance_criteria
               (story_id, ac_id, given_clause, when_clause, then_clause)
               VALUES (?, ?, ?, ?, ?)""",
            (story_db_id, ac.ac_id, ac.given_clause, ac.when_clause, ac.then_clause),
        )
        self.conn.commit()
        return cursor.lastrowid

    def save_test_scenario(self, story_db_id: int, test) -> int:
        """Save test scenario."""
        cursor = self.conn.execute(
            """INSERT INTO test_scenarios
               (story_id, test_id, name, test_type, steps, expected_result)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                story_db_id,
                test.test_id,
                test.name,
                test.test_type,
                test.steps,
                test.expected_result,
            ),
        )
        self.conn.commit()
        return cursor.lastrowid

    def update_story_details(self, story_id: str, full_description: str = None, priority: str = None):
        """Update story with expanded details."""
        updates = []
        params = []
        if full_description:
            updates.append("full_description = ?")
            params.append(full_description)
        if priority:
            updates.append("priority = ?")
            params.append(priority)
        if updates:
            params.append(story_id)
            self.conn.execute(
                f"UPDATE stories SET {', '.join(updates)} WHERE story_id = ?", params
            )
            self.conn.commit()

    def get_story_by_id(self, story_id: str) -> Optional[Dict]:
        """Get story by story_id (US-001)."""
        cursor = self.conn.execute(
            "SELECT * FROM stories WHERE story_id = ?", (story_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_story_details(self, story_db_id: int) -> Optional[Dict]:
        """Get story with AC and tests."""
        story = self.conn.execute(
            "SELECT * FROM stories WHERE id = ?", (story_db_id,)
        ).fetchone()
        if not story:
            return None
        result = dict(story)
        ac_cursor = self.conn.execute(
            "SELECT * FROM acceptance_criteria WHERE story_id = ? ORDER BY ac_id",
            (story_db_id,),
        )
        result["acceptance_criteria"] = [dict(row) for row in ac_cursor]
        test_cursor = self.conn.execute(
            "SELECT * FROM test_scenarios WHERE story_id = ? ORDER BY test_id",
            (story_db_id,),
        )
        result["test_scenarios"] = [dict(row) for row in test_cursor]
        return result

    # ============== COMPLIANCE METHODS ==============

    def save_compliance_mapping(self, session_id: str, mapping) -> int:
        """Save compliance mapping from Agent 6."""
        cursor = self.conn.execute(
            """INSERT INTO compliance_mappings
               (session_id, control_id, control_name, framework,
                coverage_level, linked_story_ids, rationale)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                session_id,
                mapping.control_id,
                mapping.control_name,
                mapping.framework,
                mapping.coverage_level,
                json.dumps(mapping.linked_story_ids),
                mapping.rationale,
            ),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_compliance_mappings(self, session_id: str) -> List[Dict]:
        """Get all compliance mappings for session."""
        cursor = self.conn.execute(
            "SELECT * FROM compliance_mappings WHERE session_id = ? ORDER BY framework, control_id",
            (session_id,),
        )
        results = []
        for row in cursor:
            mapping = dict(row)
            mapping["linked_story_ids"] = json.loads(
                mapping["linked_story_ids"] or "[]"
            )
            results.append(mapping)
        return results

    # ============== DEPENDENCY METHODS ==============

    def save_dependency_edge(self, session_id: str, edge) -> int:
        """Save dependency edge from Agent 7."""
        cursor = self.conn.execute(
            """INSERT INTO dependency_edges
               (session_id, from_id, to_id, dependency_type, description)
               VALUES (?, ?, ?, ?, ?)""",
            (
                session_id,
                edge.from_id,
                edge.to_id,
                edge.dependency_type,
                edge.description,
            ),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_dependencies(self, session_id: str) -> List[Dict]:
        """Get all dependencies for session."""
        cursor = self.conn.execute(
            "SELECT * FROM dependency_edges WHERE session_id = ?", (session_id,)
        )
        return [dict(row) for row in cursor]

    # ============== TIMING METHODS ==============

    def save_stage_timing(self, session_id: str, stage_name: str, duration_seconds: float):
        """Save timing for a pipeline stage."""
        self.conn.execute(
            """INSERT OR REPLACE INTO stage_timings
               (session_id, stage_name, duration_seconds, completed_at)
               VALUES (?, ?, ?, datetime('now'))""",
            (session_id, stage_name, duration_seconds),
        )
        self.conn.commit()

    def get_stage_timings(self, session_id: str) -> Dict[str, float]:
        """Get all stage timings for session."""
        cursor = self.conn.execute(
            "SELECT stage_name, duration_seconds FROM stage_timings WHERE session_id = ?",
            (session_id,),
        )
        return {row["stage_name"]: row["duration_seconds"] for row in cursor}


# ============== EXPORTS ==============
__all__ = ["DatabaseManager", "DatabaseError"]
