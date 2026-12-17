with all_dates as (
    select order_date as full_date from {{ ref('stg_walmart_sales') }}
    union
    select ship_date as full_date from {{ ref('stg_walmart_sales') }}
)
select
    cast(strftime(full_date, '%Y%m%d') as integer) as date_key,
    full_date,
    extract(year from full_date) as year,
    extract(quarter from full_date) as quarter,
    extract(month from full_date) as month,
    strftime(full_date, '%B') as month_name,
    extract(day from full_date) as day
from all_dates
where full_date is not null
order by full_date