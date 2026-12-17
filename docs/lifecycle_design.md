# Lifecycle Design
Today = 2026-11-16. A customer is a lead with at least one order.
Rules are checked top to bottom; the first match wins.

| # | Stage | Entry condition | Team | Priority |
|---|---|---|---|---|
| 1 | Support Risk | Unresolved ticket that is High or Escalated | Service | P1 |
| 2 | Churned | Customer, latest contract has ended | Win-back | P2 |
| 3 | Renewal Due | Customer, contract ends within 90 days | Renewals | P1 |
| 4 | Onboarding | Customer, first order within last 90 days | Customer Success | P2 |
| 5 | Active Customer | Any other customer | Account Management | P3 |
| 6 | Opportunity | Open opportunity, amount >= 50,000 or company size >= 500 | Enterprise Sales | P1 |
| 7 | Opportunity | Any other open opportunity | Inside Sales | P2 |
| 8 | Lost | Status Lost or Disqualified, or has a Closed Lost opportunity | Reactivation | P4 |
| 9 | SQL | Score >= 60, company size >= 500 | Enterprise Sales | P2 |
| 10 | SQL | Score >= 60 | Inside Sales | P2 |
| 11 | Dormant | Created over 180 days ago, no activity in last 180 days | Reactivation | P4 |
| 12 | MQL | Score 30 to 59 | Marketing Nurture | P3 |
| 13 | Subscriber | Everyone else | Marketing Nurture | P4 |

## Why this order
Unhappy customers must not get sales messages, so support comes first.
Existing revenue (churn, renewal) comes before new sales.

## Lead score (last 90 days, maximum 100)
demo_request 30, meeting 20, form_submit 15, call 10, web_visit 3, email_open 2.
Actions showing stronger buying intent get more points.

## Assumptions and questions for the business
1. Renewal window is 90 days. How early does the Renewals team start?
2. Enterprise means 500+ employees or a 50,000+ deal. What is your cut-off?
3. Unresolved means Open, Pending or Escalated. Does Pending block sales outreach?

## Why each team owns its stage
- Service: fixes problems before any selling.
- Win-back, Renewals: protect lost or expiring revenue.
- Customer Success, Account Management: support new and existing customers.
- Enterprise, Inside Sales: close bigger and smaller deals.
- Marketing Nurture: warms up leads not ready for sales.
- Reactivation: retries lost or silent leads.