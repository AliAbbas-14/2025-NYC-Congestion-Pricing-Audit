# 2025 NYC Congestion Pricing Audit

This project analyzes the impact of the Manhattan Congestion Relief Zone Toll using NYC TLC Taxi Data.

## Prerequisites
- Python 3.13+
- Installed packages: `pip install -r requirements.txt`

## Components
1.  **`pipeline.py`**: The main ETL and Analysis script.
    - Downloads data (default: Jan 2024, Jan 2025 samples).
    - Processes using DuckDB (Big Data Stack).
    - Handles "Ghost Trip" filtering and Imputation.
    - Exports aggregated data to `output/`.
    - Usage: `python pipeline.py` (Demo Mode) or `python pipeline.py --full` (All Data).

2.  **`src/`**: Modular source code.
    - `ingestion.py`: Data downloading.
    - `processing.py`: DuckDB operations.
    - `weather.py`: Fetch weather API data.
    - `config.py`: Configuration.

3.  **`dashboard.py`**: Interactive Streamlit Dashboard.
    - Visualizes the audit findings.
    - Usage: `streamlit run dashboard.py`

4.  **`generate_report.py`**: Generates the Executive Summary.
    - Usage: `python generate_report.py`
    - Output: `audit_report.md` (Markdown format).

## Quick Start
1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the pipeline:
    ```bash
    python pipeline.py
    ```
3.  Generate the report:
    ```bash
    python generate_report.py
    ```
4.  Launch the dashboard:
    ```bash
    streamlit run dashboard.py
    ```

## Deliverables
- `pipeline.py`: Modularized script.
- `audit_report.md`: Executive Summary.
- `output/`: CSVs supporting the dashboard.

## Notes
- The pipeline defaults to a constrained "Demo Mode" downloading only January data for 2024/2025 to save bandwidth and time. Use `--full` to attempt full 2024-2025 download (requires ~20GB+ space and time).
- Weather data is fetched from Open-Meteo for 2025.
- Ghost Trip logic includes speed > 65mph, short trips with high fare, and zero distance trips.
