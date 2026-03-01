# GDPR — General Data Protection Regulation (EU 2016/679)

## Overview

The General Data Protection Regulation (GDPR) is a comprehensive data
protection law enacted by the European Union, effective May 25, 2018.
It governs the processing of personal data of individuals within the
EU/EEA, regardless of where the data processor is located.

---

## Key Principles (Article 5)

### Article 5(1) — Principles relating to processing of personal data

- **(a) Lawfulness, fairness, and transparency:** Data must be processed
  lawfully, fairly, and in a transparent manner.
- **(b) Purpose limitation:** Data collected for specified, explicit, and
  legitimate purposes; not further processed incompatibly.
- **(c) Data minimisation:** Data must be adequate, relevant, and limited
  to what is necessary for the purposes of processing.
- **(d) Accuracy:** Data must be accurate and kept up to date; reasonable
  steps to erase or rectify inaccurate data without delay.
- **(e) Storage limitation:** Data kept in identifiable form no longer
  than necessary for the purposes of processing.
- **(f) Integrity and confidentiality:** Data processed with appropriate
  security measures to protect against unauthorized or unlawful processing,
  accidental loss, destruction, or damage.

### Article 5(2) — Accountability
The controller is responsible for and must be able to demonstrate
compliance with the principles in Article 5(1).

---

## Lawful Bases for Processing (Article 6)

### Article 6(1) — At least one must apply:

- **(a) Consent:** The data subject has given clear consent for processing.
- **(b) Contract:** Processing is necessary to fulfill a contract.
- **(c) Legal obligation:** Processing is necessary to comply with the law.
- **(d) Vital interests:** Processing is necessary to protect someone's life.
- **(e) Public task:** Processing is necessary for a task in the public interest.
- **(f) Legitimate interests:** Processing is necessary for legitimate interests
  of the controller, unless overridden by the data subject's interests.

---

## Consent (Article 7)

- **Article 7(1):** Controller must demonstrate that the data subject consented.
- **Article 7(2):** Written consent requests must be clearly distinguishable,
  in an intelligible and easily accessible form, using clear and plain language.
- **Article 7(3):** Data subjects have the right to withdraw consent at any time.
  Withdrawal must be as easy as giving consent.
- **Article 7(4):** Consent must not be a precondition for service where not
  necessary for contract performance.

---

## Data Subject Rights

### Article 12 — Transparent information and communication
Controllers must provide information in a concise, transparent, intelligible,
and easily accessible form. Respond to requests within one month.

### Article 13 — Information to be provided at collection
- Identity and contact details of the controller and DPO
- Purposes and legal basis for processing
- Recipients or categories of recipients
- Retention period
- Data subject rights
- Right to lodge a complaint with a supervisory authority

### Article 14 — Information when data not obtained from the subject
Same as Article 13 but must include the source of the personal data.

### Article 15 — Right of access
Data subjects have the right to obtain confirmation of processing and
access to their personal data plus processing details.

### Article 16 — Right to rectification
Data subjects may request correction of inaccurate personal data.

### Article 17 — Right to erasure ("Right to be forgotten")
Data subjects may request deletion of personal data when:
- No longer necessary for original purpose
- Consent is withdrawn
- Data subject objects to processing
- Data processed unlawfully

### Article 18 — Right to restriction of processing
Data subjects may request restriction of processing in certain circumstances.

### Article 20 — Right to data portability
Data subjects have the right to receive their data in a structured,
commonly used, machine-readable format and transmit it to another controller.

### Article 21 — Right to object
Data subjects may object to processing based on legitimate interests or
direct marketing at any time.

### Article 22 — Automated individual decision-making, including profiling
Data subjects have the right not to be subject to decisions based solely
on automated processing, including profiling, that produce legal or
similarly significant effects.

---

## Data Protection by Design and Default (Article 25)

### Article 25(1) — Data protection by design
Controllers must implement appropriate technical and organizational measures
designed to implement data protection principles effectively (e.g.,
pseudonymization, data minimization) at the time of design and processing.

### Article 25(2) — Data protection by default
Controllers must ensure that, by default, only personal data necessary
for each specific purpose is processed. This applies to amount collected,
extent of processing, period of storage, and accessibility.

---

## Security of Processing (Article 32)

### Article 32(1) — Appropriate security measures:
- **(a)** Pseudonymisation and encryption of personal data
- **(b)** Ability to ensure ongoing confidentiality, integrity, availability,
  and resilience of processing systems and services
- **(c)** Ability to restore availability and access to personal data in a
  timely manner in the event of a physical or technical incident
- **(d)** Process for regularly testing, assessing, and evaluating the
  effectiveness of technical and organizational measures

---

## Data Protection Impact Assessment (Article 35)

Required when processing is likely to result in a high risk to individuals,
including: systematic and extensive profiling, large-scale processing of
special categories of data, and systematic monitoring of publicly
accessible areas.

---

## Data Breach Notification

### Article 33 — Notification to supervisory authority
Controllers must notify the supervisory authority within 72 hours of
becoming aware of a personal data breach (unless unlikely to result in risk).

### Article 34 — Communication to data subjects
When a breach is likely to result in a high risk to the rights and freedoms
of individuals, the controller must communicate the breach to affected
data subjects without undue delay.

---

## Software Development Implications

1. **Consent Management (Art. 6, 7):** Implement granular consent collection
   and withdrawal mechanisms.
2. **Privacy by Design (Art. 25):** Build data minimization into system
   architecture from the start.
3. **Data Subject Rights (Art. 15–22):** Implement self-service portals for
   access, rectification, erasure, and portability.
4. **Security (Art. 32):** Encryption at rest and in transit, access controls,
   regular security testing.
5. **Breach Notification (Art. 33–34):** Automated breach detection and
   notification workflows within 72 hours.
6. **DPIA (Art. 35):** Document risk assessments for high-risk processing.
7. **Records of Processing (Art. 30):** Maintain processing activity records.
8. **Data Retention:** Implement automated data deletion policies per
   storage limitation principle.
