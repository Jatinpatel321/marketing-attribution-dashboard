-- Synthetic only. Run in marketing_analytics. Each named block returns one result.
SET search_path TO day3_synthetic;
-- @channels
SELECT channel_name, count(DISTINCT t.lead_id) AS linked_leads,
 count(DISTINCT t.lead_id) FILTER (WHERE l.is_qualified) AS qualified
FROM marketing_channels c LEFT JOIN marketing_touchpoints t USING(channel_id)
LEFT JOIN leads l USING(lead_id)
GROUP BY channel_name ORDER BY linked_leads DESC;

-- @coverage
WITH links AS (
 SELECT lead_id, count(DISTINCT channel_id) AS n
 FROM leads LEFT JOIN marketing_touchpoints USING(lead_id) GROUP BY lead_id
)
SELECT count(*) AS leads, count(*) FILTER(WHERE n=0) AS unlinked,
 count(*) FILTER(WHERE n>1) AS multi_channel, sum(n) AS lead_channel_pairs FROM links;

-- @outlets
SELECT outlet_name, o.region, count(order_id) AS purchases, coalesce(sum(net_sales),0) AS net_inr
FROM outlets o LEFT JOIN orders s ON s.outlet_id=o.outlet_id AND net_sales>0
GROUP BY outlet_name,o.region ORDER BY net_inr DESC;

-- @regions
SELECT region, count(*) AS purchases, sum(net_sales) AS net_inr
FROM orders WHERE net_sales>0 GROUP BY region ORDER BY net_inr DESC;

-- @segments
WITH inquiries AS (SELECT customer_type,count(*) AS leads FROM leads GROUP BY customer_type),
sales AS (SELECT customer_type,count(*) AS purchases,sum(net_sales) AS net_inr
 FROM orders WHERE net_sales>0 GROUP BY customer_type)
SELECT * FROM inquiries FULL JOIN sales USING(customer_type) ORDER BY customer_type;

-- @months
SELECT to_char(order_date,'YYYY-MM') AS month, count(*) AS purchases, sum(net_sales) AS net_inr
FROM orders WHERE net_sales>0 GROUP BY month ORDER BY month;

-- @campaigns
SELECT coalesce(campaign_name,'Unassigned') AS campaign, count(*) AS cost_lines, sum(amount) AS spend_inr
FROM marketing_expenditure LEFT JOIN campaigns USING(campaign_id,channel_id)
GROUP BY campaign_id,campaign_name ORDER BY spend_inr DESC, campaign;

-- @frequency
WITH history AS (
 SELECT customers.customer_id, count(order_id) AS purchases
 FROM customers LEFT JOIN orders ON orders.customer_id=customers.customer_id AND net_sales>0
 GROUP BY customers.customer_id
)
SELECT purchases, count(*) AS customers FROM history GROUP BY purchases ORDER BY purchases;

-- @eligibility
SELECT status, customer_type, count(*) AS orders, sum(net_sales) AS net_inr
FROM orders GROUP BY status,customer_type ORDER BY status,customer_type;
