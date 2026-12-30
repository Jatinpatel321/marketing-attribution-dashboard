-- Run inside marketing_analytics. Dedicated to the Day 2 simulation.
CREATE SCHEMA IF NOT EXISTS day3_synthetic;
SET search_path TO day3_synthetic;
CREATE TABLE IF NOT EXISTS outlets (
 data_origin text NOT NULL CHECK(data_origin='SYNTHETIC'),
 outlet_id integer PRIMARY KEY, outlet_name text UNIQUE NOT NULL,
 region text NOT NULL CHECK(region IN ('North','South','East','West')),
 active boolean NOT NULL, UNIQUE(outlet_id, region)
);
CREATE TABLE IF NOT EXISTS marketing_channels (
 data_origin text NOT NULL CHECK(data_origin='SYNTHETIC'),
 channel_id integer PRIMARY KEY, channel_name text UNIQUE NOT NULL, is_paid boolean NOT NULL
);
CREATE TABLE IF NOT EXISTS customers (
 data_origin text NOT NULL CHECK(data_origin='SYNTHETIC'),
 customer_id bigint PRIMARY KEY, created_at timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS campaigns (
 data_origin text NOT NULL CHECK(data_origin='SYNTHETIC'),
 campaign_id bigint PRIMARY KEY, channel_id integer NOT NULL REFERENCES marketing_channels,
 campaign_name text NOT NULL, objective text NOT NULL CHECK(objective IN ('Acquisition','Sales')),
 start_date date NOT NULL, end_date date CHECK(end_date >= start_date),
 UNIQUE(campaign_id, channel_id)
);
CREATE TABLE IF NOT EXISTS leads (
 data_origin text NOT NULL CHECK(data_origin='SYNTHETIC'),
 lead_id bigint PRIMARY KEY, customer_id bigint NOT NULL REFERENCES customers,
 outlet_id integer NOT NULL, region text NOT NULL, lead_at timestamptz NOT NULL,
 is_qualified boolean NOT NULL, customer_type text NOT NULL CHECK(customer_type IN ('New','Returning')),
 FOREIGN KEY(outlet_id,region) REFERENCES outlets(outlet_id,region),
 UNIQUE(lead_id,customer_id)
);
CREATE TABLE IF NOT EXISTS marketing_touchpoints (
 data_origin text NOT NULL CHECK(data_origin='SYNTHETIC'),
 touch_id bigint PRIMARY KEY, customer_id bigint NOT NULL REFERENCES customers,
 lead_id bigint NOT NULL, channel_id integer NOT NULL REFERENCES marketing_channels,
 campaign_id bigint, touch_at timestamptz NOT NULL,
 event_type text NOT NULL CHECK(event_type IN ('Click','Visit')),
 FOREIGN KEY(lead_id,customer_id) REFERENCES leads(lead_id,customer_id),
 FOREIGN KEY(campaign_id,channel_id) REFERENCES campaigns(campaign_id,channel_id)
);
CREATE TABLE IF NOT EXISTS orders (
 data_origin text NOT NULL CHECK(data_origin='SYNTHETIC'),
 order_id bigint PRIMARY KEY, customer_id bigint NOT NULL REFERENCES customers,
 outlet_id integer NOT NULL, region text NOT NULL, ordered_at timestamptz NOT NULL,
 order_date date NOT NULL CHECK(order_date=(ordered_at AT TIME ZONE 'Asia/Kolkata')::date),
 status text NOT NULL CHECK(status IN ('Completed','Cancelled')),
 sale_amount numeric(16,2) NOT NULL CHECK(sale_amount>=0),
 refund_amount numeric(16,2) NOT NULL CHECK(refund_amount BETWEEN 0 AND sale_amount),
 currency char(3) NOT NULL CHECK(currency='INR'),
 customer_type text NOT NULL CHECK(customer_type IN ('New','Returning','Ineligible')),
 net_sales numeric(16,2) NOT NULL CHECK(net_sales=CASE WHEN status='Completed'
 THEN sale_amount-refund_amount ELSE 0 END),
 CHECK((net_sales>0)=(customer_type<>'Ineligible')),
 FOREIGN KEY(outlet_id,region) REFERENCES outlets(outlet_id,region)
);
CREATE TABLE IF NOT EXISTS marketing_expenditure (
 data_origin text NOT NULL CHECK(data_origin='SYNTHETIC'),
 spend_id bigint PRIMARY KEY, source_line_ref text UNIQUE NOT NULL,
 spend_date date NOT NULL, channel_id integer NOT NULL REFERENCES marketing_channels,
 campaign_id bigint, outlet_id integer REFERENCES outlets,
 region text NOT NULL CHECK(region IN ('North','South','East','West')),
 CHECK(outlet_id IS NULL), amount numeric(16,2) NOT NULL CHECK(amount>=0),
 currency char(3) NOT NULL CHECK(currency='INR'),
 FOREIGN KEY(campaign_id,channel_id) REFERENCES campaigns(campaign_id,channel_id)
);
CREATE INDEX IF NOT EXISTS campaigns_channel ON campaigns(channel_id);
CREATE INDEX IF NOT EXISTS lead_history ON leads(customer_id,lead_at);
CREATE INDEX IF NOT EXISTS lead_location ON leads(outlet_id,lead_at);
CREATE INDEX IF NOT EXISTS contact_lead ON marketing_touchpoints(lead_id,customer_id);
CREATE INDEX IF NOT EXISTS contact_channel ON marketing_touchpoints(channel_id,campaign_id,lead_id);
CREATE INDEX IF NOT EXISTS contact_history ON marketing_touchpoints(customer_id,touch_at);
CREATE INDEX IF NOT EXISTS purchases ON orders(customer_id,ordered_at,order_id) WHERE net_sales>0;
CREATE INDEX IF NOT EXISTS outlet_sales ON orders(outlet_id,order_date);
CREATE INDEX IF NOT EXISTS sales_date ON orders(order_date);
CREATE INDEX IF NOT EXISTS cost_campaign ON marketing_expenditure(campaign_id,channel_id,spend_date);
CREATE INDEX IF NOT EXISTS cost_region ON marketing_expenditure(region,spend_date);
