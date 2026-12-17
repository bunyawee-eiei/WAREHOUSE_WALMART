select
    s.row_id,
    s.order_id,
    cast(strftime(s.order_date, '%Y%m%d') as integer) as order_date_key,
    cast(strftime(s.ship_date, '%Y%m%d') as integer) as ship_date_key,
    p.product_key,
    c.customer_key,
    l.location_key,
    sh.shipping_key,
    s.order_quantity,
    s.sales,
    s.discount,
    s.profit,
    s.shipping_cost,
    s.unit_price,
    s.product_base_margin
from {{ ref('stg_walmart_sales') }} s
left join {{ ref('dim_product') }} p
    on s.product_name = p.product_name
    and s.product_category = p.product_category
    and s.product_sub_category = p.product_sub_category
    and s.product_container = p.product_container
left join {{ ref('dim_customer') }} c
    on s.customer_name = c.customer_name
    and s.customer_segment = c.customer_segment
    and coalesce(cast(s.customer_age as varchar), '') = coalesce(cast(c.customer_age as varchar), '')
left join {{ ref('dim_location') }} l
    on s.city = l.city
    and s.state = l.state
    and s.region = l.region
    and s.zip_code = l.zip_code
left join {{ ref('dim_shipping') }} sh
    on s.ship_mode = sh.ship_mode
    and s.order_priority = sh.order_priority