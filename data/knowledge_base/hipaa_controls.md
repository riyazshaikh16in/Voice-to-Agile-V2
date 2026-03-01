# HIPAA Security Rule — Technical & Physical Safeguards

## Overview

The Health Insurance Portability and Accountability Act (HIPAA) Security Rule
establishes national standards for protecting electronic protected health
information (ePHI). Covered entities and business associates must implement
administrative, physical, and technical safeguards.

---

## Technical Safeguards (45 CFR § 164.312)

### 164.312(a)(1) — Access Control
Implement technical policies and procedures for electronic information systems
that maintain ePHI to allow access only to authorized persons or software programs.

**Implementation Specifications:**
- 164.312(a)(2)(i) — **Unique User Identification (Required):** Assign a unique
  name and/or number for identifying and tracking user identity.
- 164.312(a)(2)(ii) — **Emergency Access Procedure (Required):** Establish
  procedures for obtaining necessary ePHI during an emergency.
- 164.312(a)(2)(iii) — **Automatic Logoff (Addressable):** Implement electronic
  procedures that terminate an electronic session after a predetermined time of
  inactivity.
- 164.312(a)(2)(iv) — **Encryption and Decryption (Addressable):** Implement a
  mechanism to encrypt and decrypt ePHI.

### 164.312(b) — Audit Controls
Implement hardware, software, and/or procedural mechanisms that record and
examine activity in information systems that contain or use ePHI.

**Key Requirements:**
- Log all access to ePHI including read, write, update, delete operations
- Maintain audit logs with user identity, timestamp, action type, and resource
- Retain audit logs for minimum 6 years per HIPAA retention requirements
- Implement automated alerting for unusual access patterns

### 164.312(c)(1) — Integrity
Implement policies and procedures to protect ePHI from improper alteration
or destruction.

- 164.312(c)(2) — **Mechanism to Authenticate ePHI (Addressable):** Implement
  electronic mechanisms to corroborate that ePHI has not been altered or
  destroyed in an unauthorized manner (e.g., checksums, digital signatures).

### 164.312(d) — Person or Entity Authentication
Implement procedures to verify that a person or entity seeking access to ePHI
is the one claimed. Multi-factor authentication strongly recommended.

### 164.312(e)(1) — Transmission Security
Implement technical security measures to guard against unauthorized access to
ePHI being transmitted over an electronic communications network.

- 164.312(e)(2)(i) — **Integrity Controls (Addressable):** Implement security
  measures to ensure that electronically transmitted ePHI is not improperly
  modified without detection until disposed of.
- 164.312(e)(2)(ii) — **Encryption (Addressable):** Implement a mechanism to
  encrypt ePHI whenever deemed appropriate. TLS 1.2+ required for data in transit.

---

## Administrative Safeguards (45 CFR § 164.308)

### 164.308(a)(1) — Security Management Process
Implement policies and procedures to prevent, detect, contain, and correct
security violations.

- 164.308(a)(1)(ii)(A) — **Risk Analysis (Required):** Conduct an accurate and
  thorough assessment of potential risks and vulnerabilities to ePHI.
- 164.308(a)(1)(ii)(B) — **Risk Management (Required):** Implement security
  measures sufficient to reduce risks to a reasonable and appropriate level.
- 164.308(a)(1)(ii)(C) — **Sanction Policy (Required):** Apply appropriate
  sanctions against workforce members who fail to comply.
- 164.308(a)(1)(ii)(D) — **Information System Activity Review (Required):**
  Implement procedures to regularly review records of system activity.

### 164.308(a)(3) — Workforce Security
Implement policies and procedures to ensure all workforce members have
appropriate access to ePHI and to prevent unauthorized access.

- 164.308(a)(3)(ii)(A) — **Authorization and/or Supervision (Addressable)**
- 164.308(a)(3)(ii)(B) — **Workforce Clearance Procedure (Addressable)**
- 164.308(a)(3)(ii)(C) — **Termination Procedures (Addressable)**

### 164.308(a)(4) — Information Access Management
Implement policies for authorizing access to ePHI consistent with the
minimum necessary standard.

### 164.308(a)(5) — Security Awareness and Training
Implement a security awareness and training program for all workforce members.

- 164.308(a)(5)(ii)(A) — Security reminders
- 164.308(a)(5)(ii)(B) — Protection from malicious software
- 164.308(a)(5)(ii)(C) — Log-in monitoring
- 164.308(a)(5)(ii)(D) — Password management

### 164.308(a)(6) — Security Incident Procedures
Implement policies and procedures to address security incidents.

- 164.308(a)(6)(ii) — **Response and Reporting (Required):** Identify and
  respond to suspected or known security incidents; mitigate harmful effects;
  document incidents and their outcomes.

### 164.308(a)(7) — Contingency Plan
Establish policies and procedures for responding to an emergency or other
occurrence that damages systems containing ePHI.

- 164.308(a)(7)(ii)(A) — Data Backup Plan (Required)
- 164.308(a)(7)(ii)(B) — Disaster Recovery Plan (Required)
- 164.308(a)(7)(ii)(C) — Emergency Mode Operation Plan (Required)

---

## Physical Safeguards (45 CFR § 164.310)

### 164.310(a)(1) — Facility Access Controls
Implement policies to limit physical access to electronic information systems
and the facilities in which they are housed.

### 164.310(b) — Workstation Use
Implement policies specifying proper functions, physical attributes of
surroundings, and manner of use for workstations accessing ePHI.

### 164.310(c) — Workstation Security
Implement physical safeguards for all workstations that access ePHI to restrict
access to authorized users.

### 164.310(d)(1) — Device and Media Controls
Implement policies governing the receipt and removal of hardware and electronic
media that contain ePHI.

- 164.310(d)(2)(i) — Disposal (Required)
- 164.310(d)(2)(ii) — Media Re-use (Required)
- 164.310(d)(2)(iii) — Accountability (Addressable)
- 164.310(d)(2)(iv) — Data Backup and Storage (Addressable)

---

## Breach Notification Rule (45 CFR §§ 164.400–164.414)

- Notify affected individuals within 60 days of breach discovery
- Notify HHS for breaches affecting 500+ individuals immediately
- Notify HHS annually for breaches affecting fewer than 500 individuals
- Notify prominent media outlets for breaches affecting 500+ in a state

---

## Software Development Implications

When building healthcare applications, implement:
1. **Role-Based Access Control (RBAC)** mapped to 164.312(a)(1)
2. **Comprehensive Audit Logging** mapped to 164.312(b)
3. **Data Encryption** at rest (AES-256) and in transit (TLS 1.2+)
4. **Session Management** with automatic logoff per 164.312(a)(2)(iii)
5. **Authentication** with MFA support per 164.312(d)
6. **Data Integrity** checks with checksums per 164.312(c)
7. **Backup and Recovery** procedures per 164.308(a)(7)
8. **Incident Response** workflows per 164.308(a)(6)
9. **Minimum Necessary** data access per 164.308(a)(4)
10. **Training and Awareness** features per 164.308(a)(5)
