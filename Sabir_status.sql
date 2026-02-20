    
IF NOT EXISTS ( SELECT * FROM sys.schemas WHERE name = 'cc' )
BEGIN
    EXEC('CREATE SCHEMA cc')
END;


-- staging table 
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

-- operational table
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

