select
    row_number() over (order by ship_mode, order_priority) as shipping_key,
    ship_mode,
    order_priority
from (
    select distinct
        ship_mode,
        order_priority
    from {{ ref('stg_walmart_sales') }}
)