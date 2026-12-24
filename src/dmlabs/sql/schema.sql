-- Landing table: every column is text, so that no line is lost before it is checked.
create schema if not exists staging;
create table if not exists staging.line (
    source_row  integer generated always as identity primary key,
    invoice     text,
    stock_code  text,
    description text,
    quantity    text,
    sold_at     text,
    price       text,
    customer_id text,
    country     text
);

create schema if not exists shop;
create table if not exists shop.product (
    stock_code  text primary key,
    description text,
    is_goods    boolean generated always as (stock_code ~ '^\d{5}') stored
);
create table if not exists shop.customer (
    customer_id integer primary key
);
create table if not exists shop.sale_line (
    invoice     text      not null,
    line_no     integer   not null, -- the order in which the lines of an invoice arrived
    stock_code  text      not null references shop.product,
    customer_id integer   references shop.customer,
    country     text,
    quantity    integer   not null,
    price       numeric(12, 4) not null check (price > 0),
    sold_at     timestamp not null,
    primary key (invoice, line_no),
    constraint sign_matches_invoice_type check (quantity <> 0 and (quantity < 0) = (invoice like 'C%'))
);

-- Rejected lines keep the text as it came, so that they can be repaired and sent again.
create table if not exists shop.rejected (
    source     text    not null,
    source_row integer not null,
    reasons    text[]  not null check (cardinality(reasons) > 0),
    line       jsonb   not null,
    primary key (source, source_row)
);
create table if not exists shop.run (
    run_id         integer generated always as identity primary key,
    source         text        not null,
    started_at     timestamptz not null default now(),
    read_lines     integer     not null,
    loaded_lines   integer     not null,
    known_lines    integer     not null,
    rejected_lines integer     not null,
    check (read_lines = loaded_lines + known_lines + rejected_lines)
);
