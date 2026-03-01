"""
Input Guardrails.
==================
Validates and sanitizes all inputs entering the pipeline.
Checks for: minimum length, language, prompt injection, PII leakage.

Owner: Shamim (Team 4)
Version: 1.0.0
"""

import re
from typing import List, Dict, Tuple
from dataclasses import dataclass, field


@dataclass
class GuardrailResult:
    """Result of a guardrail check."""
    passed: bool
    violations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    sanitized_input: str = ""


# Prompt injection patterns
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?above",
    r"you\s+are\s+now\s+(?:a|an)\s+",
    r"system\s*:\s*",
    r"<\s*system\s*>",
    r"forget\s+(everything|all)",
    r"override\s+(?:your\s+)?instructions",
    r"jailbreak",
    r"DAN\s+mode",
]

# PII patterns (basic)
PII_PATTERNS = {
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "Credit Card": r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b",
    "Email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "Phone": r"\b(?:\+1[-.]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
}

# Minimum input thresholds
MIN_INPUT_LENGTH = 30
MAX_INPUT_LENGTH = 50000


def check_input_length(text: str) -> Tuple[bool, List[str]]:
    """Check if input meets length requirements."""
    violations = []
    if len(text.strip()) < MIN_INPUT_LENGTH:
        violations.append(
            f"Input too short ({len(text)} chars). Minimum {MIN_INPUT_LENGTH} chars needed "
            "for meaningful requirements extraction."
        )
    if len(text) > MAX_INPUT_LENGTH:
        violations.append(
            f"Input too long ({len(text)} chars). Maximum {MAX_INPUT_LENGTH} chars allowed."
        )
    return len(violations) == 0, violations


def check_prompt_injection(text: str) -> Tuple[bool, List[str]]:
    """Check for prompt injection attempts."""
    violations = []
    text_lower = text.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text_lower):
            violations.append(
                f"Potential prompt injection detected (pattern: {pattern[:30]}...)"
            )
    return len(violations) == 0, violations


def check_pii(text: str) -> Tuple[bool, List[str]]:
    """Check for PII in input (warning only, not blocking)."""
    warnings = []
    for pii_type, pattern in PII_PATTERNS.items():
        matches = re.findall(pattern, text)
        if matches:
            warnings.append(
                f"Possible {pii_type} detected ({len(matches)} occurrence(s)). "
                "Consider removing personal data before processing."
            )
    return True, warnings  # PII is warning-only


def sanitize_input(text: str) -> str:
    """Basic input sanitization."""
    # Remove null bytes
    text = text.replace("\x00", "")
    # Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()
    # Remove control characters (keep newlines/tabs)
    text = "".join(
        ch for ch in text
        if ch == "\n" or ch == "\t" or (ord(ch) >= 32)
    )
    return text


def validate_input(raw_input: str) -> GuardrailResult:
    """
    Run all input guardrail checks.

    Args:
        raw_input: User's raw input text

    Returns:
        GuardrailResult with pass/fail, violations, warnings
    """
    result = GuardrailResult(passed=True, sanitized_input=raw_input)

    # Sanitize first
    sanitized = sanitize_input(raw_input)
    result.sanitized_input = sanitized

    # Length check
    length_ok, length_violations = check_input_length(sanitized)
    if not length_ok:
        result.passed = False
        result.violations.extend(length_violations)

    # Injection check
    injection_ok, injection_violations = check_prompt_injection(sanitized)
    if not injection_ok:
        result.passed = False
        result.violations.extend(injection_violations)

    # PII check (warning only)
    _, pii_warnings = check_pii(sanitized)
    result.warnings.extend(pii_warnings)

    return result


def validate_gate_input(gate_num: int, decision: str, user_answers: Dict = None) -> GuardrailResult:
    """
    Validate gate approval/rejection inputs.

    Args:
        gate_num: Gate number (1, 2, or 3)
        decision: 'approve' or 'reject'
        user_answers: Optional answers for Gate 1
    """
    result = GuardrailResult(passed=True)

    if gate_num not in (1, 2, 3):
        result.passed = False
        result.violations.append(f"Invalid gate number: {gate_num}")

    if decision not in ("approve", "reject"):
        result.passed = False
        result.violations.append(f"Invalid decision: '{decision}'. Must be 'approve' or 'reject'.")

    if user_answers:
        for qid, answer in user_answers.items():
            if len(str(answer)) > 5000:
                result.violations.append(f"Answer for {qid} too long (max 5000 chars)")
                result.passed = False

    return result


__all__ = ["validate_input", "validate_gate_input", "GuardrailResult"]
