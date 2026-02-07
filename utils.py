
import os
import duckdb

def ensure_directory(path):
    """
    Creates a directory if it does not already exist.
    TA Note: This prevents 'FileNotFoundError' when saving data.
    """
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"Created directory: {path}")

def get_duckdb_connection(memory=True, db_file='analytics.duckdb'):
    """
    Returns a DuckDB connection.
    TA Note: We use an in-memory database for speed during aggregation steps.
    If 'memory' is False, it saves to a file for persistence.
    """
    if memory:
        conn = duckdb.connect(':memory:')
        print("Connected to DuckDB (In-Memory)")
    else:
        conn = duckdb.connect(db_file)
        print(f"Connected to DuckDB (File: {db_file})")
    
    # Enable multithreading for faster processing
    conn.execute("SET threads TO 4")
    return conn
