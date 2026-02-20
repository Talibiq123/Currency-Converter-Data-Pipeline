from config.config import API_KEY, BASE_URL
from config import logging_functionality
from db.connection import get_connection
import logging
import requests
import json
import os
from datetime import datetime


endpoint = "currencies"

url = BASE_URL + endpoint
headers = {
    "apikey": API_KEY
}

params = {
    "currencies": "INR,USD,EUR,GBP,CAD,SAR,AED,AFN,AUD,AZN,BDT,BHD,CNY"
}

logging.info("Starting currencies extraction")

response = requests.get(url, headers=headers, params=params)
response.raise_for_status()

logging.info(f"API response status code: {response.status_code}")

data = response.json()

today = datetime.now()
year = today.strftime('%Y')
month = today.strftime('%B')
day = today.strftime('%d')

current_path = os.path.dirname(__file__)
path = f"response\\{endpoint}\\{year}\\{month}\\{day}"
file_name = f"{endpoint}.json"

combined_path = os.path.join(current_path, path)
os.makedirs(combined_path, exist_ok=True)

file_path = os.path.join(combined_path, file_name)

with open(file_path, "w") as file:
    json.dump(data, file, indent=4)

logging.info(f"Raw response saved at {file_path}")

conn = get_connection()
cursor = conn.cursor()

create_staging_table_query = """
IF NOT EXISTS (
    SELECT *
    FROM INFORMATION_SCHEMA.TABLES
    WHERE TABLE_NAME = 'stg_currency_converter_currencies'
    AND TABLE_SCHEMA = 'ccdp'
)
BEGIN
    CREATE TABLE ccdp.stg_currency_converter_currencies(
        json_data NVARCHAR(MAX),
        _elt_insert_datetime DATETIME2 DEFAULT GETDATE()
    )
END;
"""

cursor.execute(create_staging_table_query)
conn.commit()
logging.info("Staging table ensured")

string_json_data = json.dumps(data)

staging_insert_query = """
INSERT INTO ccdp.stg_currency_converter_currencies (json_data)
VALUES (?);
"""

cursor.execute(staging_insert_query, string_json_data)
conn.commit()
logging.info("Data inserted into staging table")

create_operational_table_query = """
IF NOT EXISTS (
    SELECT *
    FROM INFORMATION_SCHEMA.TABLES
    WHERE TABLE_NAME = 'currency_converter_currencies'
    AND TABLE_SCHEMA = 'ccdp'
)
BEGIN
    CREATE TABLE ccdp.currency_converter_currencies(
        currency_code VARCHAR(10),
        currency_name VARCHAR(100),
        symbol VARCHAR(10),
        decimal_digits INT,
        _elt_insert_datetime DATETIME2 DEFAULT GETDATE(),
        _elt_update_datetime DATETIME2 DEFAULT GETDATE()
    )
END;
"""

cursor.execute(create_operational_table_query)
conn.commit()
logging.info("Operational table ensured")

merge_query = """
MERGE INTO ccdp.currency_converter_currencies AS tar
USING (
    SELECT
        JSON_VALUE(value, '$.code') AS currency_code,
        JSON_VALUE(value, '$.name') AS currency_name,
        JSON_VALUE(value, '$.symbol') AS symbol,
        JSON_VALUE(value, '$.decimal_digits') AS decimal_digits
    FROM ccdp.stg_currency_converter_currencies
    CROSS APPLY OPENJSON(json_data, '$.data')
) AS src
ON src.currency_code = tar.currency_code
WHEN NOT MATCHED BY TARGET THEN
    INSERT (
        currency_code,
        currency_name,
        symbol,
        decimal_digits
    )
    VALUES (
        src.currency_code,
        src.currency_name,
        src.symbol,
        src.decimal_digits
    )
WHEN MATCHED THEN
    UPDATE SET
        currency_name = src.currency_name,
        symbol = src.symbol,
        decimal_digits = src.decimal_digits,
        _elt_update_datetime = GETDATE();
"""

cursor.execute(merge_query)
conn.commit()
logging.info("Merge operation completed successfully")

cursor.close()
conn.close()

logging.info("Currencies pipeline finished successfully")
