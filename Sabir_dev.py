import json
import os 
import logging


SCRIPT_PATH = os.path.dirname(__file__)
logging.basicConfig(
    filename=os.path.join(SCRIPT_PATH, 'dev.txt'),
    level=logging.INFO,
    filemode='w',
    format='%(levelname)s -- %(asctime)s -- %(message)s'
)
# 1- extract data from api
data = {
    "account_id": 542378451575902208,
    "quotas": {
        "month": {
            "total": 300,
            "used": 5,
            "remaining": 295
        },
        "grace": {
            "total": 0,
            "used": 0,
            "remaining": 0
        }
    }
}

# 2- phele staging table create krni h
create_staging_table_query = f"""
    IF NOT EXISTS (
        SELECT * 
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_NAME = 'stg_currency_convertor_status'
        AND TABLE_SCHEMA = 'cc'
        )
    BEGIN
        create table cc.stg_currency_convertor_status(
            json_data nvarchar(max),
            _elt_insert_datetime datetime2 default getdate()
        )
    END;
"""
logging.info(f"create_staging_table_query: \n{create_staging_table_query}")
# 2- json data ko string me convert krna h
string_json_data = json.dumps(data)
# print(string_json_data)   

# 2- insert data into staging table
staging_data_query = f"""
    INSERT INTO cc.stg_currency_convertor_status
    (
        json_data
    )
    VALUES(
        '{string_json_data}'
    );
"""

logging.info(f"staging_data_query: \n{staging_data_query}")
# print(staging_data_query)

# 2- create operational table 
create_operational_table_query = f"""
    IF NOT EXISTS (
        SELECT * 
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_NAME = 'currency_convertor_status'
        AND TABLE_SCHEMA = 'cc'
        )
    BEGIN
        create table cc.currency_convertor_status(
            account_id varchar(50),
            quotas_month_total int,
            quotas_month_used int,
            quotas_month_remaining int,
            quotas_grace_total int,
            quotas_grace_used int,
            quotas_grace_remaining int,
            _elt_insert_datetime datetime2 default getdate(),
            _elt_update_datetime datetime2 default getdate()
        )
    END;
"""

logging.info(f"create_operational_table_query: \n{create_operational_table_query}")
# 3- transforme the data and insert or update into operational table

# Insert query will create dublicasy
# INSERT INTO cc.currency_convertor_status
# (
#     account_id,
#     quotas_month_total,
#     quotas_month_used,
#     quotas_month_remaining,
#     quotas_grace_total,
#     quotas_grace_used,
#     quotas_grace_remaining
# )

transforme_query = f"""
    select 
        JSON_VALUE(json_data, '$.account_id') as account_id,
        JSON_VALUE(json_data, '$.quotas.month.total') as quotas_month_total,
        JSON_VALUE(json_data, '$.quotas.month.used') as quotas_month_used,
        JSON_VALUE(json_data, '$.quotas.month.remaining') as quotas_month_remaining,
        JSON_VALUE(json_data, '$.quotas.grace.total') as quotas_grace_total,
        JSON_VALUE(json_data, '$.quotas.grace.used') as quotas_grace_used,
        JSON_VALUE(json_data, '$.quotas.grace.remaining') as quotas_grace_remaining
    from cc.stg_currency_convertor_status;
"""


# USING cc.stg_currency_convertor_status AS src
# notes: instead of using staging table we will use our transforme query in bracket
merge_query = f"""
    MERGE INTO cc.currency_convertor_status AS tar
    USING (
        select 
            JSON_VALUE(json_data, '$.account_id') as account_id,
            JSON_VALUE(json_data, '$.quotas.month.total') as quotas_month_total,
            JSON_VALUE(json_data, '$.quotas.month.used') as quotas_month_used,
            JSON_VALUE(json_data, '$.quotas.month.remaining') as quotas_month_remaining,
            JSON_VALUE(json_data, '$.quotas.grace.total') as quotas_grace_total,
            JSON_VALUE(json_data, '$.quotas.grace.used') as quotas_grace_used,
            JSON_VALUE(json_data, '$.quotas.grace.remaining') as quotas_grace_remaining
        from cc.stg_currency_convertor_status
    ) AS src
    ON 
        src.account_id = tar.account_id
        AND src.quotas_month_total = tar.quotas_month_total
        AND src.quotas_month_used = tar.quotas_month_used
        AND src.quotas_month_remaining = tar.quotas_month_remaining
    WHEN NOT MATCHED BY TARGET THEN
        INSERT
            (
                account_id,
                quotas_month_total,
                quotas_month_used,
                quotas_month_remaining,
                quotas_grace_total,
                quotas_grace_used,
                quotas_grace_remaining
            )
        VALUES
            (
                src.account_id,
                src.quotas_month_total,
                src.quotas_month_used,
                src.quotas_month_remaining,
                src.quotas_grace_total,
                src.quotas_grace_used,
                src.quotas_grace_remaining
            )
    WHEN MATCHED THEN
        UPDATE
            SET
                account_id = src.account_id,
                quotas_month_total = src.quotas_month_total,
                quotas_month_used = src.quotas_month_used,
                quotas_month_remaining = src.quotas_month_remaining,
                quotas_grace_total = src.quotas_grace_total,
                quotas_grace_used = src.quotas_grace_used,
                quotas_grace_remaining = src.quotas_grace_remaining,
                _elt_update_datetime = getdate();
"""



logging.info(f"merge_query: \n{merge_query}")
