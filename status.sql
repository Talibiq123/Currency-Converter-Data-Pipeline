-- First of all create a schema in database if It is not exist
IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'ccdp')
BEGIN
    EXEC('CREATE SCHEMA ccdp')
END

-- Then create an staging table
-- Staging Table
IF NOT EXISTS(
    SELECT *
    FROM INFORMATION_SCHEMA.TABLES
    WHERE TABLE_NAME = 'staging_status_table'
    AND TABLE_SCHEMA = 'ccdp'
)
BEGIN 
    create table ccdp.staging_status_table(
        json_data nvarchar(max),
        _elt_insert_datetime datetime2 default getdate()
    )
END;

-- Then create a operational table
-- Operational Table
IF NOT EXISTS (
    SELECT *
    FROM INFORMATION_SCHEMA.TABLES
    WHERE TABLE_NAME = 'status_table'
    AND TABLE_SCHEMA = 'ccdp'
)
BEGIN
    create table ccdp.status_table(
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
