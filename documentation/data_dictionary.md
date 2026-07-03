# NJ DCF Child Welfare Information System (CWIS) Data Dictionary

**Version:** 1.0.0  
**Domain:** Child Protection and Permanency (CP&P)  
**Classification:** Internal Operating Data / Portfolio Simulation  
**Maintainer:** Office of Data Management & Reporting

---

## 1. Core Analytical Dataset (`clean_nj_welfare_data.csv`)

This table represents the verified production dataset utilized by Business Intelligence (BI) developers for core organizational performance dashboards. All records here have passed structural, geographic, and logical validation checks.

| Column Name | Technical Data Type | Valid Options / Constraints | Required? | Business Definitions & Constraints |
| :--- | :--- | :--- | :--- | :--- |
| **`Case_ID`** | Alphanumeric (String) | Prefixed with `CS-` followed by integers (e.g., `CS-1001`) | **YES** | Unique alphanumeric tracker identifying an individual child welfare intake investigation event. |
| **`Child_ID`** | Alphanumeric (String) | Prefixed with `CH-` followed by integers (e.g., `CH-5021`) | **YES** | System entity ID assigned to a unique child. Allows tracking of repeat system contact across distinct cases. |
| **`County`** | Text (String) | Enumerated list of the **21 Official NJ Counties** (Title Case) | **YES** | The physical New Jersey county where the incident was reported and is currently being managed. |
| **`Intake_Date`** | Date (`YYYY-MM-DD`) | Historical dates starting `2026-01-01` | **YES** | The official calendar date the screening hotline or walk-in referral was opened and processed by the division. |
| **`Closure_Date`** | Date (`YYYY-MM-DD`) | Must be $\ge$ `Intake_Date`. Can be `NULL` only if `Case_Status` is 'Active'. | NO | The official calendar date the investigation field assessment was formally finalized and authorized by a supervisor. |
| **`Investigation_Days`** | Integer | Positive integer $\ge 0$ | **YES** | Calculated lifecycle duration representing elapsed days from `Intake_Date` to `Closure_Date` (or current date if active). |
| **`Target_Resolution_Days`** | Integer | Constant value of `30` | **YES** | The internal agency statutory performance target window (30 days) to complete a child welfare investigation. |
| **`Placement_Type`** | Text (String) | `Kinship Care`, `Foster Care`, `In-Home Support`, `Residential Group Home` | **YES** | The current living arrangement or localized intervention framework designated for the child during systemic contact. |
| **`Safety_Score`** | Integer | Value bound strictly between `1` (Low Risk) and `10` (Immediate Danger) | **YES** | Actuarial safety assessment metric determined by the caseworker field investigation matrix. |
| **`Case_Status`** | Text (String) | `Active`, `Closed` | **YES** | Current workflow metric indicating whether the operational investigation lifecycle is underway or complete. |

---

## 2. Validation & Quality Rules (Automated Code Enforcement)

To adhere to organization data governance policies, the automated script `scripts/pipeline.py` flags and removes entries failing any of the following parameters, routing them instantly into `data/quality_errors.csv`:

### Rule A: Regional Standardization Verification

* **Logic:** `County` must strictly exist within the approved New Jersey geographical master list.
* **Failure Example:** `"Monmoth"` (Typo), `"Essex "` (Leading/Trailing whitespaces).
* **Action:** Flagged and routed to error log for staff retraining.

### Rule B: Analytical Bound Matrix Checks

* **Logic:** `Safety_Score` value must be $\ge 1$ and $\le 10$.
* **Failure Example:** `99` (Arbitrary data entry placeholder for missing assessments).
* **Action:** Quarantined to maintain mathematical consistency in downstream BI average models.

### Rule C: Operational Workflow Logic Check

* **Logic:** If `Case_Status` == `'Closed'`, then `Closure_Date` cannot be empty (`NaN`/`Null`).
* **Failure Example:** An incident marked completed with no transactional history of a final closure timestamp.
* **Action:** Isolated instantly to prevent visual rendering anomalies or null-pointer errors in Power BI trend calculations.

---

## 3. Reference: Approved Geographic Master List (21 NJ Counties)

The following string formats are the only authorized inputs allowed to pass into production to guarantee Power BI geographic map visual convergence:

* Atlantic, Bergen, Burlington, Camden, Cape May, Cumberland, Essex, Gloucester, Hudson, Hunterdon, Mercer, Middlesex, Monmouth, Morris, Ocean, Passaic, Salem, Somerset, Sussex, Union, Warren.
