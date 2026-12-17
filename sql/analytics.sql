-- Q1. Leads in each lifecycle stage
SELECT stage, COUNT(*) AS leads
FROM routed_leads
GROUP BY stage
ORDER BY leads DESC, stage;

-- Q2. Workload per team and priority
SELECT team, priority, COUNT(*) AS leads
FROM routed_leads
GROUP BY team, priority
ORDER BY team, priority;

-- Q3. Customer lifetime value (all orders) in the 90-day renewal window
WITH customers AS (
    SELECT lead_id, SUM(amount) AS lifetime_value, MAX(contract_end_date) AS end_date
    FROM orders
    GROUP BY lead_id
)
SELECT COUNT(*) AS customers, SUM(lifetime_value) AS value_in_window
FROM customers
WHERE end_date BETWEEN '2026-11-16' AND date('2026-11-16', '+90 days');

-- Q4. Share of SQL-or-better leads by source (customers count as better)
SELECT source,
       COUNT(*) AS leads,
       SUM(stage IN ('SQL', 'Opportunity')
           OR lead_id IN (SELECT lead_id FROM orders)) AS sql_or_better,
       ROUND(100.0 * SUM(stage IN ('SQL', 'Opportunity')
           OR lead_id IN (SELECT lead_id FROM orders)) / COUNT(*), 1) AS share_pct
FROM routed_leads
GROUP BY source
ORDER BY share_pct DESC;

-- Q5. Customers with an unresolved high-severity ticket, ranked by value
SELECT r.lead_id, r.first_name, r.last_name, r.company,
       (SELECT SUM(amount) FROM orders o WHERE o.lead_id = r.lead_id) AS lifetime_value
FROM routed_leads r
WHERE r.lead_id IN (SELECT lead_id FROM orders)
  AND r.lead_id IN (SELECT lead_id FROM tickets
                    WHERE severity = 'High' AND status <> 'Closed')
ORDER BY lifetime_value DESC, r.lead_id;