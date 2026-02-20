from config.config import BASE_URL, API_KEY
import requests
import json
from datetime import datetime
import os
import logging
import config.logging_functionality
from db.connection import get_connection



# 1. fethcing data from APIs
endpoint = "status"
url = BASE_URL + endpoint

headers = {
    "apikey": API_KEY
}

response = requests.get(url, headers=headers)
response.raise_for_status()

data = response.json()
logging.info(f"Raw Data: \n{data}")


# 2.  Saving raw data in date based folder
today = datetime.now()
year = today.strftime("%Y")
month = today.strftime("%B")
day = today.strftime("%d")

current_path = os.path.dirname(__file__)
path = f"response\\{endpoint}\\{year}\\{month}\\{day}"
file_name = f"{endpoint}.json"

combined_path = os.path.join(current_path, path)
os.makedirs(combined_path, exist_ok=True)

file_path = os.path.join(combined_path, file_name)

with open(file_path, "w") as file:
    json.dump(data, file, indent=4)

logging.info(f"Raw response saved at {file_path}")


# 3. Database Queryies

conn = get_connection()
cursor = conn.cursor()

try:

    # -------------------------------
    # Create Staging Table
    # -------------------------------

    create_stg_table_query = """
    IF NOT EXISTS(
        SELECT *
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME = 'staging_status_table'
        AND TABLE_SCHEMA = 'ccdp'
    )
    BEGIN 
        CREATE TABLE ccdp.staging_status_table(
            json_data NVARCHAR(MAX),
            _elt_insert_datetime DATETIME2 DEFAULT GETDATE()
        )
    END;
    """

    cursor.execute(create_stg_table_query)
    logging.info("Staging table checked/created successfully.")


    # -------------------------------
    # Create Operational Table
    # -------------------------------

    create_operational_table_query = """
    IF NOT EXISTS (
        SELECT *
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME = 'currency_convert_status'
        AND TABLE_SCHEMA = 'ccdp'
    )
    BEGIN
        CREATE TABLE ccdp.currency_convert_status(
            account_id VARCHAR(50) PRIMARY KEY,
            quotas_month_total INT,
            quotas_month_used INT,
            quotas_month_remaining INT,
            quotas_grace_total INT,
            quotas_grace_used INT,
            quotas_grace_remaining INT,
            _elt_insert_datetime DATETIME2 DEFAULT GETDATE(),
            _elt_update_datetime DATETIME2 DEFAULT GETDATE()
        )
    END;
    """

    cursor.execute(create_operational_table_query)
    logging.info("Operational table checked/created successfully.")


    # -------------------------------
    # Delete Old Staging Data (optional but recommended)
    # -------------------------------

    cursor.execute("DELETE FROM ccdp.staging_status_table")
    logging.info("Old staging data deleted.")


    # -------------------------------
    # Insert into Staging (SAFE WAY)
    # -------------------------------

    string_data = json.dumps(data)

    staging_insert_query = """
    INSERT INTO ccdp.staging_status_table (json_data)
    VALUES (?)
    """

    cursor.execute(staging_insert_query, string_data)
    logging.info("Data inserted into staging table.")


    # -------------------------------
    # Merge into Operational Table
    # -------------------------------

    merge_query = """
    MERGE INTO ccdp.currency_convert_status AS tar
    USING (
        SELECT 
            JSON_VALUE(json_data, '$.account_id') AS account_id,
            JSON_VALUE(json_data, '$.quotas.month.total') AS quotas_month_total,
            JSON_VALUE(json_data, '$.quotas.month.used') AS quotas_month_used,
            JSON_VALUE(json_data, '$.quotas.month.remaining') AS quotas_month_remaining,
            JSON_VALUE(json_data, '$.quotas.grace.total') AS quotas_grace_total,
            JSON_VALUE(json_data, '$.quotas.grace.used') AS quotas_grace_used,
            JSON_VALUE(json_data, '$.quotas.grace.remaining') AS quotas_grace_remaining
        FROM ccdp.staging_status_table
    ) AS src
    ON src.account_id = tar.account_id

    WHEN MATCHED THEN
        UPDATE SET
            quotas_month_total = src.quotas_month_total,
            quotas_month_used = src.quotas_month_used,
            quotas_month_remaining = src.quotas_month_remaining,
            quotas_grace_total = src.quotas_grace_total,
            quotas_grace_used = src.quotas_grace_used,
            quotas_grace_remaining = src.quotas_grace_remaining,
            _elt_update_datetime = GETDATE()

    WHEN NOT MATCHED BY TARGET THEN
        INSERT (
            account_id,
            quotas_month_total,
            quotas_month_used,
            quotas_month_remaining,
            quotas_grace_total,
            quotas_grace_used,
            quotas_grace_remaining
        )
        VALUES (
            src.account_id,
            src.quotas_month_total,
            src.quotas_month_used,
            src.quotas_month_remaining,
            src.quotas_grace_total,
            src.quotas_grace_used,
            src.quotas_grace_remaining
        );
    """

    cursor.execute(merge_query)
    logging.info("Merge completed successfully.")


    
    conn.commit()
    logging.info("Transaction committed successfully.")


except Exception as e:
    conn.rollback()
    logging.error(f"Error occurred: {e}")
    raise

finally:
    cursor.close()
    conn.close()
    logging.info("Database connection closed.")

