# Agile Best Practices for Backlog Generation

## Overview

This document covers core Agile practices relevant to generating high-quality
product backlogs, user stories, acceptance criteria, and test scenarios. It
serves as the foundational knowledge for the Voice-to-Agile pipeline.

---

## INVEST Criteria for User Stories

Well-formed user stories follow the INVEST acronym:

### Independent
Stories should be self-contained with no inherent dependencies on other stories.
Each story should be deliverable on its own. When dependencies exist, they should
be explicit and documented, not implicit.

**Anti-pattern:** "As a user, I want to log in" depends on "As an admin, I want
to create user accounts." These should be sequenced, not merged.

### Negotiable
Stories are not contracts. Details should be negotiated between the product owner,
development team, and stakeholders. The story captures the intent, not the
implementation specification.

### Valuable
Every story must deliver value to the end user or the business. If a story only
provides value to the development team (e.g., "refactor database"), it should be
rephrased to express the user benefit or captured as a technical task, not a story.

### Estimable
The team must be able to estimate the story's effort. If a story is too large or
ambiguous to estimate, it needs to be split or refined through conversation.

### Small
Stories should be completable within a single sprint iteration (typically 1-2 weeks).
If a story takes more than a few days, it should be split into smaller stories.
Target: 1-8 story points.

### Testable
Every story must have clear criteria for determining when it is "done."
Acceptance criteria must be verifiable, either manually or through automated tests.

---

## User Story Format

### Standard Template
```
As a [user persona],
I want [goal/desire],
So that [benefit/value].
```

### Examples of Well-Written Stories

**Good:**
- As a hospital administrator, I want to register new patients with their
  demographic information, so that they can be uniquely identified in the system.
- As a doctor, I want to view a patient's medical history chronologically,
  so that I can make informed treatment decisions.
- As a patient, I want to receive appointment reminders via email 24 hours
  before my visit, so that I don't miss my appointment.

**Bad (too vague):**
- As a user, I want the system to work.
- As an admin, I want to manage things.

**Bad (too technical):**
- As a developer, I want to normalize the database to 3NF.
- As a DevOps engineer, I want to set up Kubernetes clusters.

---

## Acceptance Criteria — Given-When-Then Format

Acceptance criteria (AC) define the conditions that must be met for a user story
to be considered complete. The Given-When-Then format provides a structured,
testable specification.

### Template
```
Given [precondition/context],
When [action/trigger],
Then [expected outcome/result].
```

### Guidelines for Writing AC

1. **Be Specific:** Avoid vague terms like "quickly" or "properly." Use
   measurable criteria: "within 3 seconds," "returns HTTP 200."

2. **Cover Happy Path First:** Write the primary success scenario first, then
   add edge cases, error conditions, and boundary cases.

3. **One Behavior Per AC:** Each criterion should test one specific behavior.
   Don't combine multiple conditions into a single AC.

4. **Include Negative Cases:** Always include at least one negative test case
   (what should NOT happen or how errors are handled).

5. **Consider Boundaries:** For numeric inputs, test minimum, maximum, and
   boundary values. For text, test empty, maximum length, and special characters.

### Examples

**Story:** As an admin, I want to register a new patient.

- **AC-001 (Positive):**
  Given the admin is logged in and on the registration page,
  When they enter valid patient details and click "Register,"
  Then the patient record is created and a confirmation message is shown.

- **AC-002 (Negative):**
  Given the admin is on the registration page,
  When they submit the form with a missing required field (e.g., name),
  Then an error message specifies which field is missing and the record is not created.

- **AC-003 (Boundary):**
  Given the admin enters a phone number,
  When the phone number exceeds 15 digits,
  Then the system rejects the input with a validation error.

- **AC-004 (Duplicate):**
  Given a patient with the same SSN already exists,
  When the admin attempts to register a new patient with that SSN,
  Then the system warns about the potential duplicate and prevents creation.

---

## Test Scenario Types

### Positive Tests
Verify that the system behaves correctly under normal/expected conditions.
The "happy path" that most users will follow.

### Negative Tests
Verify that the system handles invalid inputs, unauthorized access, and
error conditions gracefully. Essential for robustness.

### Boundary Tests
Test the limits of acceptable input values. Includes minimum, maximum,
just below minimum, just above maximum, and exact boundary values.

### Integration Tests
Verify that multiple components work together correctly. Test data flow
between modules, API contract adherence, and cross-service interactions.

---

## MoSCoW Prioritization

MoSCoW is a prioritization technique that categorizes requirements into
four groups to help teams focus on what matters most.

### Must-Have
Critical requirements that the system cannot function without. If these
are not delivered, the release should not proceed. These represent the
Minimum Viable Product (MVP).

**Criteria:** Without this, the system is unusable or unsafe.
**Typical allocation:** 60% of total effort.

### Should-Have
Important requirements that are not critical for launch but add significant
value. These should be included if at all possible.

**Criteria:** Important but the system can function without them temporarily.
**Typical allocation:** 20% of total effort.

### Could-Have
Desirable requirements that provide nice-to-have improvements. Include
only if time and resources permit.

**Criteria:** Small improvement to user satisfaction, not essential.
**Typical allocation:** 20% of total effort.

### Won't-Have (This Time)
Requirements that are explicitly out of scope for the current release.
Documenting these prevents scope creep and sets expectations.

**Criteria:** Agreed to be deferred to a future release.

---

## Story Splitting Patterns

When stories are too large, use these patterns to split them effectively.

### 1. Split by Workflow Steps
Break a complex workflow into its individual steps.
- "Register patient" → "Enter demographics" + "Verify insurance" + "Assign MRN"

### 2. Split by Business Rules
Separate different business rules into distinct stories.
- "Calculate billing" → "Calculate for insured patients" + "Calculate for
  self-pay patients" + "Calculate for Medicare patients"

### 3. Split by Data Variations
Handle different data types or inputs as separate stories.
- "Upload medical records" → "Upload PDF records" + "Upload scanned images" +
  "Upload lab results from API"

### 4. Split by User Personas
Create separate stories for each user type.
- "View dashboard" → "Admin dashboard" + "Doctor dashboard" + "Nurse dashboard"

### 5. Split by Operations (CRUD)
Separate create, read, update, delete operations.
- "Manage appointments" → "Create appointment" + "View appointments" +
  "Reschedule appointment" + "Cancel appointment"

### 6. Split by Performance
Separate functional requirements from performance requirements.
- "Search patients" → "Basic patient search" + "Search returns results in
  under 2 seconds for 100K records"

### 7. Split by Interface
Separate UI-specific requirements from core functionality.
- "Patient registration" → "Registration API endpoint" + "Registration web form"

---

## Epic Structure

Epics are large bodies of work that can be broken down into multiple stories.

### Epic Naming Convention
Use a clear, descriptive name that captures the business capability:
- "Patient Management" (not "Patient CRUD")
- "Appointment Scheduling" (not "Calendar Feature")
- "Clinical Documentation" (not "Notes Module")

### Epic-Story Hierarchy
```
Module: Patient Care
├── Epic: Patient Registration
│   ├── US-001: Register new patient with demographics
│   ├── US-002: Verify patient insurance
│   └── US-003: Generate Medical Record Number (MRN)
├── Epic: Patient Search
│   ├── US-004: Search patients by name
│   ├── US-005: Search patients by MRN
│   └── US-006: Advanced search with multiple filters
└── Epic: Patient Profile
    ├── US-007: View patient demographics
    ├── US-008: Update patient contact information
    └── US-009: Manage patient emergency contacts
```

---

## Definition of Done (DoD)

A story is "done" when ALL of the following are met:

1. All acceptance criteria pass
2. Code is peer-reviewed and merged
3. Unit tests written and passing (>80% coverage)
4. Integration tests passing
5. No critical or high-severity bugs
6. Documentation updated (if applicable)
7. Product owner accepts the story

---

## Estimation Quick Reference

| Story Points | Complexity  | Typical Duration | Example                    |
|-------------|-------------|------------------|----------------------------|
| 1           | Trivial     | < 1 day          | Fix a label, add a field   |
| 2           | Simple      | 1-2 days         | Add a search filter        |
| 3           | Moderate    | 2-3 days         | Build a form with validation|
| 5           | Complex     | 3-5 days         | Build a report dashboard   |
| 8           | Very Complex| 5-8 days         | Full CRUD with audit trail |
| 13          | Epic-level  | > 1 sprint       | Should be split further    |
