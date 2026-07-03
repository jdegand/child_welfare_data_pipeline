# NJ DCF Quality Assurance & Data Governance Protocols

**Document ID:** SOP-QA-2026-V1  
**Classification:** Internal Operating Procedure  
**Applies To:** Data Specialists, Business Intelligence (BI) Teams, Program Staff  
**Approved By:** Data Acquisition Lead  

---

## 1. Purpose & Scope

This protocol defines the systematic workflows for identifying, isolating, and resolving malformed programmatic data within the Child Welfare Information System (CWIS). Maintaining exceptional data quality is vital to protecting the safety and well-being of the children and families we serve across New Jersey.

---

## 2. Automated Ingestion & Cleaning Workflow (The Pipeline)

Incoming programmatic datasets must be routinely processed via the automated Python utility (`scripts/pipeline.py`) before publication to downstream reporting tools.

```text
 [ Raw Data Ingestion ] 
           │
           ▼
┌──────────────────────────┐
│   Python Pipeline Run    │ ───(Fails Validation)───► [ data/quality_errors.csv ]
│  (Structural Checks)     │                                   │
└──────────────────────────┘                                   ▼
           │ (Passes Validation)                       [ Remediation Protocol ]
           ▼                                                   │
┌──────────────────────────┐                                   ▼
│ data/clean_nj_welfare.csv│ ◄────────(Corrected)──────────────┘
└──────────────────────────┘
           │
           ▼
 [ Power BI Consumption ]
```

1. **Daily Execution:** Programmatic data compiled from tracking tools (Salesforce, Excel logs) must be pushed into the intake framework.
2. **Algorithmic Separation:** The pipeline separates rows based on constraints detailed in the `data_dictionary.md`.
3. **No Loss of Records:** Malformed rows are *never deleted*. They are safely quarantined into `data/quality_errors.csv` to ensure structural data accountability.

---

## 3. Data Quality Exception Remediation Protocol

When rows fail programmatic checks and appear in the `quality_errors.csv` file, Data Specialists must execute the following remediation steps within **48 hours** of discovery:

### Protocol 1: Geographic Error Remediation (`County` Anomalies)

* **Root Cause:** Free-text data entry leading to regional spelling typos (e.g., `"Monmoth"`).
* **Remediation Action:**
  * Cross-reference the record's primary address against municipal lookups.
  * Correct the spelling to match the approved 21-county master list.
  * Provide direct feedback/guidance to the originating program staff member regarding data entry expectations.

### Protocol 2: Boundary Violation Remediation (`Safety_Score` Anomalies)

* **Root Cause:** Out-of-bounds metrics (e.g., `99`) utilized as placeholder flags by staff when a safety assessment has not yet occurred.
* **Remediation Action:**
  * Contact the assigned caseworker immediately to request the missing safety assessment matrix results.
  * Manually update the score with the valid standard rating (`1` through `10`).

### Protocol 3: Logical Sequence Validation (`Closure_Date` Missing)

* **Root Cause:** A case is marked `Closed` via an operational status checkbox, but the mandatory final authorization timestamp field was left blank.
* **Remediation Action:**
  * Coordinate with the regional supervisor to verify the exact calendar date the case was resolved.
  * If resolution cannot be verified, revert the operational status back to `Active` to maintain accurate reporting metrics.

---

## 4. Version Control & Data Stewardship Best Practices

To ensure transparency and rigorous data auditing, all project contributors must follow these strict guidelines:

* **No Local Database Silos:** Production data models must not be edited locally on private storage. Changes to logic must happen transparently inside the version-controlled `scripts/pipeline.py` script.
* **Git Commit Standards:** Any change to automated pipeline logic, validation rules, or codebooks must be pushed via Git with a descriptive message prefix (e.g., `feat(validation): add strict date check`).
* **Stakeholder Transparency:** Any structural changes to fields or business metric logics must be updated in the `data_dictionary.md` immediately, keeping BI developers fully informed before dashboards are republished.
