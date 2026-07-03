# NJ Child Welfare Data Pipeline & Governance Project

An end-to-end data engineering and data governance pipeline designed to generate synthetic New Jersey child welfare case records, run programmatic quality checks, isolate data integrity violations, and export verified records for analytical dashboards.

## Screenshots

![NJ Child Welfare Dashboard](screenshots/nj-child-welfare-dashboard-screenshot.png)

***

![Data Quality Audit Dashboard](screenshots/data-quality-audit-dashboard-screenshot.png)

***

## Project Structure

```text
.
├── dashboards/                 # Bi/Analytics dashboards (e.g., Tableau, PowerBI, or Streamlit)
├── data/                       # Dynamic data storage volume
│   ├── clean_nj_welfare_data.csv # Verified production data
│   └── quality_errors.csv      # Isolated governance and logic violations
├── Dockerfile                  # Containerization blueprint
├── documentation/              # Data standards and catalogs
│   ├── data_dictionary.md      # Fields, constraints, and data types
│   └── data_protocols.md       # Quality rules and triage workflows
├── README.md                   # Project overview and run guides
├── requirements.txt            # Python dependencies (pandas, numpy)
└── scripts/
    └── pipeline.py             # Data generation and processing engine
```

## Features

- **Synthetic Data Generation**: Simulates 2,000 realistic NJ child welfare cases spanning all 21 official counties, handling multi-placement types and timeline tracking.
- **Intentional Chaos Engineering**: Systematically injects structural typos, boundary violations, and logical data breaches to rigorously test the governance layer.
- **Automated Quality Rules Engine**: Runs multi-stage validation checks to catch anomalies instantly.
- **Data Quarantine Architecture**: Seamlessly splits raw intake feeds into a production-ready clean layer and an isolated data-quality error registry for easy manual triage.

## Data Governance & Quality Rules

The pipeline enforces three main rules inside `scripts/pipeline.py`:

| Rule Code | Target Column | Validation Check | Injected Error Example |
| :--- | :--- | :--- | :--- |
| **Rule A** | `Safety_Score` | Must fall strictly between `1` and `10`. | Values forced to `99`. |
| **Rule B** | `County` | Must exactly match one of NJ's 21 official counties. | Misspelled as `"Monmoth"`. |
| **Rule C** | `Case_Status` / `Closure_Date` | Logical alignment: If status is `Closed`, a valid `Closure_Date` string must exist. | Status is `Closed` but date is `NaN` / `None`. |

## Quick Start Guide

### Prerequisites

Make sure you have [Docker](https://docker.com) installed on your machine.

### 1. Build the Docker Image

Navigate to the root directory containing the `Dockerfile` and execute:

```bash
sudo docker build -t child_welfare_data_pipeline .
```

### 2. Run the Container with a Host Volume Mount

To ensure the pipeline outputs (`clean_nj_welfare_data.csv` and `quality_errors.csv`) save directly to your host machine's `./data` folder, execute the container with a bind volume mount:

```bash
sudo docker run -v "\$(pwd)/data:/app/data" child_welfare_data_pipeline
```

*(Note: If using Windows PowerShell, replace `$(pwd)` with `${PWD}`)*

### How it Works Under the Hood

1. The engine checks for the existence of the `/app/data` target directory inside the container and creates it safely if missing.
2. `pipeline.py` synthesizes the records and runs evaluation rules against the DataFrame.
3. Records violating any rules are cleanly dropped from the main branch and saved into `data/quality_errors.csv`.
4. Clean records are exported to `data/clean_nj_welfare_data.csv` for downstream consumption by tools located in the `/dashboards` directory.
