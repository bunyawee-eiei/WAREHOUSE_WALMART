select
    row_number() over (order by customer_name, customer_segment) as customer_key,
    customer_name,
    customer_segment,
    customer_age
from (
    select distinct
        customer_name,
        customer_segment,
        customer_age
    from {{ ref('stg_walmart_sales') }}
)