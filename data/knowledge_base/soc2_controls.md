# SOC 2 Trust Service Criteria (TSC)

## Overview

SOC 2 (System and Organization Controls 2) is a compliance framework developed
by the AICPA. It evaluates an organization's information systems relevant to
security, availability, processing integrity, confidentiality, and privacy.
SOC 2 Type II reports cover controls over a period (typically 6-12 months).

---

## Security (Common Criteria — CC)

Security is the foundational category required in every SOC 2 examination.

### CC1 — Control Environment

- **CC1.1:** The entity demonstrates a commitment to integrity and ethical values.
- **CC1.2:** The board of directors demonstrates independence from management and
  exercises oversight of internal controls.
- **CC1.3:** Management establishes structures, reporting lines, and appropriate
  authorities and responsibilities.
- **CC1.4:** The entity demonstrates a commitment to attract, develop, and retain
  competent individuals in alignment with objectives.
- **CC1.5:** The entity holds individuals accountable for their internal control
  responsibilities.

### CC2 — Communication and Information

- **CC2.1:** The entity obtains or generates and uses relevant, quality information
  to support the functioning of internal control.
- **CC2.2:** The entity internally communicates information necessary to support
  the functioning of internal control.
- **CC2.3:** The entity communicates with external parties regarding matters
  affecting the functioning of internal control.

### CC3 — Risk Assessment

- **CC3.1:** The entity specifies objectives with sufficient clarity to enable
  identification and assessment of risks.
- **CC3.2:** The entity identifies risks to the achievement of its objectives and
  analyzes risks as a basis for determining how they should be managed.
- **CC3.3:** The entity considers the potential for fraud in assessing risks.
- **CC3.4:** The entity identifies and assesses changes that could significantly
  impact the system of internal control.

### CC4 — Monitoring Activities

- **CC4.1:** The entity selects, develops, and performs ongoing and/or separate
  evaluations to ascertain whether components of internal control are present.
- **CC4.2:** The entity evaluates and communicates internal control deficiencies
  in a timely manner.

### CC5 — Control Activities

- **CC5.1:** The entity selects and develops control activities that contribute
  to the mitigation of risks to acceptable levels.
- **CC5.2:** The entity deploys control activities through policies that establish
  expectations and procedures that put policies into action.
- **CC5.3:** The entity deploys control activities through the use of technology.

### CC6 — Logical and Physical Access Controls

- **CC6.1:** The entity implements logical access security software, infrastructure,
  and architectures to protect information assets. Includes: firewalls,
  intrusion detection, access control lists, network segmentation.
- **CC6.2:** The entity requires registration and authorization prior to issuing
  system credentials and granting access. User provisioning and de-provisioning.
- **CC6.3:** The entity authorizes, modifies, or removes access to data based
  on roles and responsibilities. RBAC implementation.
- **CC6.4:** The entity restricts physical access to facilities and protected
  information assets. Data center controls.
- **CC6.5:** The entity discontinues logical and physical protections over
  physical assets only by authorized personnel. Asset disposal.
- **CC6.6:** The entity implements logical access security measures to protect
  against threats from sources outside its system boundaries. Includes:
  encryption, boundary protection, DDoS mitigation, WAF.
- **CC6.7:** The entity restricts the transmission, movement, and removal of
  information to authorized internal and external users. Data loss prevention.
- **CC6.8:** The entity implements controls to prevent or detect and act upon
  the introduction of unauthorized or malicious software. Endpoint protection.

### CC7 — System Operations

- **CC7.1:** The entity uses detection and monitoring procedures to identify
  changes to configurations that result in new vulnerabilities. Vulnerability
  scanning, SIEM, log monitoring.
- **CC7.2:** The entity monitors system components and the operation of those
  components for anomalies that are indicative of malicious acts, natural
  disasters, and errors. Real-time alerting.
- **CC7.3:** The entity evaluates security events to determine whether they
  could or have resulted in a failure to meet objectives. Incident triage.
- **CC7.4:** The entity responds to identified security incidents by executing
  a defined incident response program. Playbooks, communication plans.
- **CC7.5:** The entity identifies, develops, and implements activities to
  recover from identified security incidents.

### CC8 — Change Management

- **CC8.1:** The entity authorizes, designs, develops or acquires, configures,
  documents, tests, approves, and implements changes to meet its objectives.
  Includes: change approval boards, testing requirements, rollback plans.

### CC9 — Risk Mitigation

- **CC9.1:** The entity identifies, selects, and develops risk mitigation
  activities for risks arising from potential business disruptions.
- **CC9.2:** The entity assesses and manages risks associated with vendors
  and business partners.

---

## Availability (A Series)

- **A1.1:** The entity maintains, monitors, and evaluates current processing
  capacity and use of system components to manage capacity demand.
- **A1.2:** The entity authorizes, designs, develops or acquires, implements,
  operates, approves, maintains, and monitors environmental protections,
  software, data backup, and recovery infrastructure.
- **A1.3:** The entity tests recovery plan procedures supporting system
  recovery to meet its objectives. Disaster recovery testing.

---

## Processing Integrity (PI Series)

- **PI1.1:** The entity obtains or generates, uses, and communicates relevant,
  quality information regarding the objectives related to processing.
- **PI1.2:** The entity implements policies and procedures over system inputs.
  Input validation, data quality checks.
- **PI1.3:** The entity implements policies and procedures over system processing
  to ensure completeness, validity, accuracy, and timeliness.
- **PI1.4:** The entity implements policies for system output to ensure the
  integrity of processed data. Output validation.
- **PI1.5:** The entity implements policies to store inputs, items in processing,
  and outputs completely, accurately, and timely.

---

## Confidentiality (C Series)

- **C1.1:** The entity identifies and maintains confidential information to
  meet the entity's objectives related to confidentiality.
- **C1.2:** The entity disposes of confidential information to meet objectives.

---

## Privacy (P Series)

- **P1.1:** The entity provides notice to data subjects about its privacy practices.
- **P2.1:** The entity communicates choices available regarding collection, use,
  retention, disclosure, and disposal of personal information.
- **P3.1:** Personal information is collected consistent with the entity's objectives.
- **P3.2:** The entity collects personal information only for identified purposes.
- **P4.1:** The entity limits the use of personal information to the purposes
  identified in the notice.
- **P5.1:** The entity retains personal information consistent with objectives.
- **P5.2:** The entity disposes of personal information when no longer needed.
- **P6.1 – P6.7:** Access, correction, disclosure, and third-party obligations.
- **P7.1:** The entity collects and maintains accurate, up-to-date, complete,
  and relevant personal information.
- **P8.1:** The entity provides individuals access to their data for review.

---

## Software Development Implications

1. **Access Controls (CC6.1–CC6.8):** Implement RBAC, MFA, session management
2. **Audit Logging (CC7.1–CC7.2):** Log all data access and modifications
3. **Change Management (CC8.1):** Version control, code review, CI/CD gates
4. **Incident Response (CC7.3–CC7.5):** Alerting, escalation, recovery playbooks
5. **Data Protection (C1.1–C1.2):** Encryption, classification, DLP
6. **Availability (A1.1–A1.3):** Uptime monitoring, backups, DR testing
7. **Input Validation (PI1.2):** Sanitize inputs, validate data types
8. **Vendor Management (CC9.2):** Assess third-party integrations
