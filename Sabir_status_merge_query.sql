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