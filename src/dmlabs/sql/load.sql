-- The list of refused lines always describes the newest version of a file.
delete from shop.rejected where source = %(source)s;

insert into shop.product (stock_code, description)
select distinct on (stock_code) stock_code, description
from checked
where cardinality(reasons) = 0
order by stock_code, description is null, sold_at desc
on conflict (stock_code) do update
set description = excluded.description
where product.description is null and excluded.description is not null;

insert into shop.customer
select distinct customer_id from checked where cardinality(reasons) = 0 and customer_id is not null
on conflict do nothing;

with last_line as (
    select invoice, max(line_no) as line_no
    from shop.sale_line
    where invoice in (select invoice from checked)
    group by invoice
),
added as (
    insert into shop.sale_line (invoice, line_no, stock_code, customer_id, country, quantity, price, sold_at)
    select invoice, coalesce(last_line.line_no, 0) + row_number() over (partition by invoice order by source_row),
           stock_code, customer_id, country, quantity, price, sold_at
    from checked
    left join last_line using (invoice)
    where cardinality(reasons) = 0 and not known
    returning 1
),
refused as (
    insert into shop.rejected (source, source_row, reasons, line)
    select %(source)s, c.source_row, c.reasons, to_jsonb(l) - 'source_row'
    from checked c
    join staging.line l using (source_row)
    where cardinality(c.reasons) > 0
    returning 1
),
counted as (
    select (select count(*) from checked) as lines,
           (select count(*) from added)   as loaded,
           (select count(*) from refused) as rejected
)
insert into shop.run (source, read_lines, loaded_lines, known_lines, rejected_lines)
select %(source)s, lines, loaded, lines - loaded - rejected, rejected
from counted
returning read_lines, loaded_lines, known_lines, rejected_lines;
