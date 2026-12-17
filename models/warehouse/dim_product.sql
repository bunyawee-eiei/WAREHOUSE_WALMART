select
    row_number() over (order by product_category, product_sub_category, product_name, product_container) as product_key,
    product_name,
    product_category,
    product_sub_category,
    product_container
from (
    select distinct
        product_name,
        product_category,
        product_sub_category,
        product_container
    from {{ ref('stg_walmart_sales') }}
)