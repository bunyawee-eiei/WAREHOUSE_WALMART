select
    row_number() over (order by region, state, city, zip_code) as location_key,
    city,
    state,
    region,
    zip_code
from (
    select distinct
        city,
        state,
        region,
        zip_code
    from {{ ref('stg_walmart_sales') }}
)