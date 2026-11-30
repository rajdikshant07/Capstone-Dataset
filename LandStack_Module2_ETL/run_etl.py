"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 2: ETL, Data Cleaning, Geospatial Validation, and Data Integration
Master Automated Pipeline Orchestrator (run_etl.py)
"""

import os
import sys
import time
import argparse
import subprocess
from datetime import datetime
from pathlib import Path

# Add script directory to path
BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "10_Logs" / "etl_pipeline.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

STAGES = [
    {
        "id": "01",
        "name": "Data Extraction & Ingestion Verification",
        "script": "09_ETL_Scripts/Extraction/01_extract_data.py",
        "mandatory": True
    },
    {
        "id": "02",
        "name": "Data Profiling & Statistical Inspection",
        "script": "09_ETL_Scripts/Profiling/02_profile_data.py",
        "mandatory": True
    },
    {
        "id": "03",
        "name": "Missing Value Detection & Handling",
        "script": "09_ETL_Scripts/Cleaning/03_handle_missing_values.py",
        "mandatory": True
    },
    {
        "id": "04",
        "name": "Duplicate Detection & Disambiguation",
        "script": "09_ETL_Scripts/Cleaning/04_detect_duplicates.py",
        "mandatory": True
    },
    {
        "id": "05",
        "name": "Attribute & Schema Standardisation",
        "script": "09_ETL_Scripts/Cleaning/05_standardise_attributes.py",
        "mandatory": True
    },
    {
        "id": "06",
        "name": "Geometry Validation & Topology Screening",
        "script": "09_ETL_Scripts/Geometry/06_validate_geometries.py",
        "mandatory": True
    },
    {
        "id": "07",
        "name": "Geometry Repair & Polygon Normalisation",
        "script": "09_ETL_Scripts/Geometry/07_repair_geometries.py",
        "mandatory": True
    },
    {
        "id": "08",
        "name": "CRS Validation & Metric Transformation",
        "script": "09_ETL_Scripts/CRS/08_transform_crs.py",
        "mandatory": True
    },
    {
        "id": "09",
        "name": "Spatial Topology & Hierarchy Containment",
        "script": "09_ETL_Scripts/Validation/09_validate_topology.py",
        "mandatory": True
    },
    {
        "id": "10",
        "name": "Referential Integrity & Relational Validation",
        "script": "09_ETL_Scripts/Validation/10_validate_referential_integrity.py",
        "mandatory": True
    },
    {
        "id": "11",
        "name": "Cross-Departmental Data Integration",
        "script": "09_ETL_Scripts/Integration/11_integrate_datasets.py",
        "mandatory": True
    },
    {
        "id": "12",
        "name": "Clean Data Generation & Lineage Tracking",
        "script": "09_ETL_Scripts/Reporting/12_generate_clean_outputs.py",
        "mandatory": True
    },
    {
        "id": "13",
        "name": "Quality Assessment, Charts & Excel Dashboard",
        "script": "09_ETL_Scripts/Reporting/13_generate_quality_reports.py",
        "mandatory": True
    }
]

def log_message(msg, log_fp):
    """Prints to console and appends to pipeline log."""
    print(msg)
    log_fp.write(msg + "\n")
    log_fp.flush()

def run_pipeline(selected_stage=None, from_stage=None, to_stage=None):
    """Executes the master automated ETL pipeline."""
    total_start = time.time()
    with open(LOG_FILE, "a", encoding="utf-8") as log_fp:
        log_message("=" * 85, log_fp)
        log_message("LAND STACK: INTEGRATED GIS-BASED DIGITAL PUBLIC INFRASTRUCTURE FOR LAND GOVERNANCE", log_fp)
        log_message("MODULE 2: AUTOMATED MASTER ETL PIPELINE EXECUTION", log_fp)
        log_message(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", log_fp)
        log_message(f"Working Directory: {BASE_DIR}", log_fp)
        log_message("=" * 85, log_fp)

        stages_to_run = []
        for s in STAGES:
            stage_num = int(s["id"])
            if selected_stage and s["id"] != selected_stage:
                continue
            if from_stage and stage_num < int(from_stage):
                continue
            if to_stage and stage_num > int(to_stage):
                continue
            stages_to_run.append(s)

        if not stages_to_run:
            log_message(f"No matching stages found for criteria (selected={selected_stage}, from={from_stage}, to={to_stage}).", log_fp)
            return

        pipeline_results = []
        pipeline_failed = False

        for idx, stage in enumerate(stages_to_run, start=1):
            stage_id = stage["id"]
            stage_name = stage["name"]
            script_rel = stage["script"]
            script_full = BASE_DIR / script_rel

            log_message(f"\n[{idx}/{len(stages_to_run)}] EXECUTING STAGE {stage_id}: {stage_name.upper()} ...", log_fp)
            log_message(f"Script: {script_rel}", log_fp)
            log_message("-" * 85, log_fp)

            if not script_full.exists():
                err_msg = f"ERROR: Script not found: {script_full}"
                log_message(err_msg, log_fp)
                pipeline_results.append({
                    "stage_id": stage_id,
                    "stage_name": stage_name,
                    "status": "MISSING_SCRIPT",
                    "duration_sec": 0.0
                })
                if stage["mandatory"]:
                    pipeline_failed = True
                    break
                continue

            stage_start = time.time()
            try:
                proc = subprocess.run(
                    [sys.executable, str(script_full)],
                    cwd=str(BASE_DIR),
                    capture_output=True,
                    text=True,
                    check=False
                )
                duration = round(time.time() - stage_start, 2)

                if proc.stdout:
                    log_message(proc.stdout.strip(), log_fp)

                if proc.returncode == 0:
                    log_message(f"--> STAGE {stage_id} COMPLETED SUCCESSFULLY in {duration}s", log_fp)
                    pipeline_results.append({
                        "stage_id": stage_id,
                        "stage_name": stage_name,
                        "status": "SUCCESS",
                        "duration_sec": duration
                    })
                else:
                    log_message(f"--> STAGE {stage_id} FAILED with return code {proc.returncode} in {duration}s", log_fp)
                    if proc.stderr:
                        log_message("Error details:\n" + proc.stderr.strip(), log_fp)
                    pipeline_results.append({
                        "stage_id": stage_id,
                        "stage_name": stage_name,
                        "status": "FAILED",
                        "duration_sec": duration
                    })
                    if stage["mandatory"]:
                        pipeline_failed = True
                        log_message(f"Mandatory stage {stage_id} failed. Halting pipeline execution.", log_fp)
                        break

            except Exception as e:
                duration = round(time.time() - stage_start, 2)
                log_message(f"CRITICAL EXCEPTION during stage {stage_id}: {str(e)}", log_fp)
                pipeline_results.append({
                    "stage_id": stage_id,
                    "stage_name": stage_name,
                    "status": "EXCEPTION",
                    "duration_sec": duration
                })
                if stage["mandatory"]:
                    pipeline_failed = True
                    break

        total_duration = round(time.time() - total_start, 2)
        log_message("\n" + "=" * 85, log_fp)
        log_message("LAND STACK MODULE 2: PIPELINE EXECUTION SUMMARY", log_fp)
        log_message("=" * 85, log_fp)
        log_message(f"{'Stage':<8} | {'Stage Description':<48} | {'Status':<10} | {'Duration'}", log_fp)
        log_message("-" * 85, log_fp)
        for r in pipeline_results:
            status_symbol = "[OK]" if r["status"] == "SUCCESS" else "[FAIL]"
            log_message(f"{r['stage_id']:<8} | {r['stage_name']:<48} | {status_symbol} {r['status']:<6} | {r['duration_sec']}s", log_fp)
        log_message("-" * 85, log_fp)
        overall_status = "FAILED" if pipeline_failed else "ALL STAGES COMPLETED SUCCESSFULLY"
        log_message(f"Pipeline Status:   {overall_status}", log_fp)
        log_message(f"Total Time:        {total_duration} seconds", log_fp)
        log_message(f"Execution Log:     {LOG_FILE}", log_fp)
        log_message("=" * 85, log_fp)

def main():
    parser = argparse.ArgumentParser(description="Land Stack Module 2 Master Automated ETL Pipeline Orchestrator")
    parser.add_argument("--stage", type=str, help="Run a specific stage only (e.g. 01, 02, ..., 13)")
    parser.add_argument("--from-stage", type=str, help="Start execution from a specific stage")
    parser.add_argument("--to-stage", type=str, help="End execution at a specific stage")
    args = parser.parse_args()

    run_pipeline(selected_stage=args.stage, from_stage=args.from_stage, to_stage=args.to_stage)

if __name__ == "__main__":
    main()
