# Query results

## Q1. Leads in each lifecycle stage
```
          stage  leads
     Subscriber     71
            SQL     40
    Opportunity     23
           Lost     18
            MQL     17
     Onboarding     16
Active Customer     15
        Churned     15
        Dormant      9
    Renewal Due      9
   Support Risk      7
```

## Q2. Workload per team and priority
```
              team priority  leads
Account Management       P3     15
  Customer Success       P2     16
  Enterprise Sales       P1      8
  Enterprise Sales       P2     12
      Inside Sales       P2     43
 Marketing Nurture       P3     17
 Marketing Nurture       P4     71
      Reactivation       P4     27
          Renewals       P1      9
           Service       P1      7
          Win-back       P2     15
```

## Q3. Customer lifetime value (all orders) in the 90-day renewal window
```
 customers  value_in_window
        12           423000
```

## Q4. Share of SQL-or-better leads by source (customers count as better)
```
     source  leads  sql_or_better  share_pct
 Trade Show     30             19       63.3
Paid Search     34             21       61.8
    Webinar     34             18       52.9
    Website     40             21       52.5
   Referral     34             17       50.0
    Partner     36             16       44.4
   Outbound     32             13       40.6
```

## Q5. Customers with an unresolved high-severity ticket, ranked by value
```
lead_id first_name last_name              company  lifetime_value
  L0118       Isha    Kapoor   Pioneer Finance 91          120000
  L0139       Emma     Singh        Apex Foods 36           60000
  L0175       Nina     Mehta       Summit Labs 79           60000
  L0228       Hana      Khan       Apex Health 48           24000
  L0133      Rohan     Brown      Cedar Studio 72           12000
  L0037      Kabir       Roy Pioneer Logistics 58            5000
  L0123        Dev     Patel     North Finance 65            5000
```
