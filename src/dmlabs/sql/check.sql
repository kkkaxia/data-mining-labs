-- Turns text into types and lists everything that is wrong with a line.
create temp table checked on commit drop as
with tidy as (
    select source_row,
           nullif(upper(trim(invoice)), '')    as invoice,
           nullif(upper(trim(stock_code)), '') as stock_code,
           nullif(trim(description), '')       as description,
           trim(quantity)                      as quantity,
           replace(trim(price), ',', '.')      as price,
           -- 05.03.2010 14:20 and 2010-03-05 14:20 are the same moment; any other order is not guessed
           regexp_replace(trim(sold_at), '^(\d\d)\.(\d\d)\.(\d{4})', '\3-\2-\1') as sold_at,
           nullif(trim(customer_id), '')       as customer_id,
           nullif(trim(country), '')           as country
    from staging.line
),
typed as (
    select source_row, invoice, stock_code, description, country,
           case when quantity ~ '^-?\d{1,9}$' then quantity::integer end           as quantity,
           case when price ~ '^-?\d{1,8}(\.\d+)?$' then price::numeric(12, 4) end  as price,
           case when sold_at ~ '^\d{4}-\d\d-\d\d \d\d:\d\d'
                 and pg_input_is_valid(sold_at, 'timestamp') then sold_at::timestamp end as sold_at,
           case when customer_id ~ '^\d{1,9}$' then customer_id::integer end       as customer_id
    from tidy
),
numbered as (
    select *,
           row_number() over (partition by invoice order by source_row) as line_no,
           row_number() over (partition by invoice, stock_code, quantity, price, sold_at order by source_row) as copy_no
    from typed
)
select source_row, invoice, line_no, stock_code, description, customer_id, country, quantity, price, sold_at,
       array_remove(array[
           case when invoice is null then 'no invoice number' end,
           case when stock_code is null then 'no stock code' end,
           case when quantity is null then 'quantity is not a whole number' end,
           case when price is null then 'price is not a number' end,
           case when price <= 0 then 'price is not above zero' end,
           case when sold_at is null then 'date does not exist' end,
           case when quantity = 0 or (quantity < 0) <> (invoice like 'C%') then 'sign does not match the invoice type' end,
           case when copy_no > 1 and num_nulls(invoice, stock_code, quantity, price, sold_at) = 0
                then 'repeats an earlier line' end
       ], null) as reasons,
       false as known
from numbered;

-- A later file may bring an invoice again, with its lines in another order. A line with the same content is known.
update checked c
set known = true
from shop.sale_line s
where cardinality(c.reasons) = 0
  and s.invoice = c.invoice
  and (s.stock_code, s.quantity, s.price, s.sold_at) = (c.stock_code, c.quantity, c.price, c.sold_at);

-- Other content in a place that is already taken is a change of a stored invoice, and nobody has confirmed it.
update checked c
set reasons = array['stored earlier with other values']
from shop.sale_line s
where cardinality(c.reasons) = 0
  and not c.known
  and (s.invoice, s.line_no) = (c.invoice, c.line_no);
