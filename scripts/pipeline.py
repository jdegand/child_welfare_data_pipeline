import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def build_welfare_dataset(num_records=1000):
    np.random.seed(42) # Keeps data identical every run
    
    # 1. Setup Base Variables - Updated with all 21 official NJ Counties
    nj_counties = [
        'Atlantic', 'Bergen', 'Burlington', 'Camden', 'Cape May', 'Cumberland', 'Essex', 
        'Gloucester', 'Hudson', 'Hunterdon', 'Mercer', 'Middlesex', 'Monmouth', 'Morris', 
        'Ocean', 'Passaic', 'Salem', 'Somerset', 'Sussex', 'Union', 'Warren'
    ]
    placements = ['Kinship Care', 'Foster Care', 'In-Home Support', 'Residential Group Home']
    statuses = ['Closed', 'Active']
    start_date = datetime(2026, 1, 1)

    # 2. Generate Lists
    case_ids = [f"CS-{1000 + i}" for i in range(num_records)]
    child_ids = [f"CH-{np.random.randint(5000, 5200)}" for _ in range(num_records)] # Intentional duplicates
    
    # Generate random intake dates spread out across early 2026
    intake_dates = [start_date + timedelta(days=int(_)) for _ in np.random.randint(0, 90, num_records)]
    
    # Choose random values
    counties = np.random.choice(nj_counties, num_records).tolist()
    placement_types = np.random.choice(placements, num_records).tolist()
    case_statuses = np.random.choice(statuses, num_records, p=[0.6, 0.4]).tolist() # 60% closed, 40% active
    
    # Core numeric assignments
    investigation_days = np.random.randint(5, 45, num_records).tolist()
    target_days = [30] * num_records
    safety_scores = np.random.randint(1, 11, num_records).tolist()

    # Initialize Closure Date List
    closure_dates = []
    for intake, status, days in zip(intake_dates, case_statuses, investigation_days):
        if status == 'Closed':
            closure_dates.append((intake + timedelta(days=days)).strftime('%Y-%m-%d'))
        else:
            closure_dates.append(None)

    # 3. Create DataFrame
    df = pd.DataFrame({
        'Case_ID': case_ids,
        'Child_ID': child_ids,
        'County': counties,
        'Intake_Date': [d.strftime('%Y-%m-%d') for d in intake_dates],
        'Closure_Date': closure_dates,
        'Investigation_Days': investigation_days,
        'Target_Resolution_Days': target_days,
        'Placement_Type': placement_types,
        'Safety_Score': safety_scores,
        'Case_Status': case_statuses
    })

    # 4. Inject Intentional Data Governance/Quality Errors (Role 1 Focus)
    # Inject Typo in County for 15 records
    df.loc[np.random.choice(df.index, 15, replace=False), 'County'] = 'Monmoth'
    
    # Inject Out-of-Bounds Safety Scores for 10 records
    df.loc[np.random.choice(df.index, 10, replace=False), 'Safety_Score'] = 99
    
    # Inject Logical Errors: Status is "Closed" but Closure_Date is completely missing (NaN)
    closed_indices = df[df['Case_Status'] == 'Closed'].index
    df.loc[np.random.choice(closed_indices, 12, replace=False), 'Closure_Date'] = None

    print(f"Generated {num_records} raw records. Processing pipeline...")
    return df

def run_pipeline(df):
    # Ensure the target directory exists before saving files
    output_dir = '/app/data'
    os.makedirs(output_dir, exist_ok=True)

    # --- PIPELINE RULE A: Find Out-Of-Bounds Safety Scores ---
    err_score = df[df['Safety_Score'] > 10]

    # --- PIPELINE RULE B: Find Typos / Non-Standard Regions ---
    valid_nj_counties = [
        'Atlantic', 'Bergen', 'Burlington', 'Camden', 'Cape May', 'Cumberland', 'Essex', 
        'Gloucester', 'Hudson', 'Hunterdon', 'Mercer', 'Middlesex', 'Monmouth', 'Morris', 
        'Ocean', 'Passaic', 'Salem', 'Somerset', 'Sussex', 'Union', 'Warren'
    ]
    err_county = df[~df['County'].isin(valid_nj_counties)]

    # --- PIPELINE RULE C: Find Logical Violations (Closed but missing date) ---
    err_logic = df[(df['Case_Status'] == 'Closed') & (df['Closure_Date'].isna())]

    # Combine all anomalies into a master Error Registry
    df_errors = pd.concat([err_score, err_county, err_logic]).drop_duplicates()

    # Path configuration optimized for the project folder structure mount
    error_file_path = os.path.join(output_dir, 'quality_errors.csv')
    df_errors.to_csv(error_file_path, index=False)
    print(f"Isolated {len(df_errors)} data entries containing structural or logical violations to '{error_file_path}'.")

    # Create the clean production dataset by removing the errors
    df_clean = df.drop(df_errors.index)
    clean_file_path = os.path.join(output_dir, 'clean_nj_welfare_data.csv')
    df_clean.to_csv(clean_file_path, index=False)
    print(f"Exported {len(df_clean)} verified records to '{clean_file_path}'.")

if __name__ == '__main__':
    raw_data = build_welfare_dataset(2000) # Generates 2,000 cases
    run_pipeline(raw_data)
