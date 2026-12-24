-- Turns text into types and lists everything that is wrong with a line.
-- A value that cannot be read, or that would have to be changed to fit its type, is a reason. It never becomes null in silence.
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
           case when quantity ~ '^-?\d{1,9}$' then quantity::integer end               as quantity,
           case when price ~ '^-?\d{1,8}(\.\d{1,4})?$' then price::numeric(12, 4) end  as price,
           case when sold_at ~ '^\d{4}-\d\d-\d\d \d\d:\d\d(:\d\d)?$'
                 and pg_input_is_valid(sold_at, 'timestamp') then sold_at::timestamp end as sold_at,
           case when customer_id ~ '^\d{1,9}$' then customer_id::integer end           as customer_id,
           customer_id is not null and customer_id !~ '^\d{1,9}$'                      as customer_unreadable
    from tidy
),
numbered as (
    select *,
           -- a copy with a readable customer number counts as the first one
           row_number() over (partition by invoice, stock_code, quantity, price, sold_at
                              order by customer_unreadable, source_row) as copy_no
    from typed
)
select source_row, invoice, stock_code, description, customer_id, country, quantity, price, sold_at,
       array_remove(array[
           case when invoice is null then 'no invoice number' end,
           case when stock_code is null then 'no stock code' end,
           case when quantity is null then 'quantity is not a whole number' end,
           case when price is null then 'price is not a number' end,
           case when price <= 0 then 'price is not above zero' end,
           case when sold_at is null then 'date does not exist' end,
           case when customer_unreadable then 'customer number is not a whole number' end,
           case when quantity = 0 or (quantity < 0) <> starts_with(invoice, 'C') then 'sign does not match the invoice type' end,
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
  and (s.stock_code, s.quantity, s.price, s.sold_at) = (c.stock_code, c.quantity, c.price, c.sold_at)
  and (s.customer_id, s.country) is not distinct from (c.customer_id, c.country);

-- A stored invoice may get a product that it did not have. Other values for a product that it already has are a change,
-- and nobody has confirmed it. The exception is a repaired file: it may bring as many lines of the product as were refused
-- from the same file before, if every stored line of the product is there too.
with stored as (
    select invoice, stock_code, count(*) as lines
    from shop.sale_line
    where invoice in (select invoice from checked)
    group by invoice, stock_code
),
sent as (
    select invoice, stock_code,
           count(*) filter (where known) as known_lines,
           count(*) filter (where not known) as new_lines
    from checked
    where cardinality(reasons) = 0
    group by invoice, stock_code
),
to_repair as (
    select upper(trim(line ->> 'invoice')) as invoice, upper(trim(line ->> 'stock_code')) as stock_code, count(*) as lines
    from shop.rejected
    where source = %(source)s
      and not reasons && array['stored earlier with other values', 'repeats an earlier line']
    group by 1, 2
),
changed as (
    select invoice, stock_code
    from stored
    join sent using (invoice, stock_code)
    left join to_repair using (invoice, stock_code)
    where new_lines > 0
      and (known_lines < stored.lines or new_lines > coalesce(to_repair.lines, 0))
)
update checked c
set reasons = array['stored earlier with other values']
from changed
where cardinality(c.reasons) = 0
  and not c.known
  and (c.invoice, c.stock_code) = (changed.invoice, changed.stock_code);
