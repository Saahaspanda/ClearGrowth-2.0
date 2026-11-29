# ClearGrowth 2.0 — Phase 4.1: PG&E electricity-rate research

Research checked: 24 November 2026
Service area: Dublin, California (PG&E territory)
Candidate tariff for baseline scenario: **A-6 Small General Time-of-Use Service**

## Why A-6 is being used as the provisional baseline
PG&E lists A-6 as its Small General Time-of-Use Service schedule and says it applies throughout PG&E's electric service territory. It is a reasonable *general-service reference scenario* for a small hypothetical greenhouse if the greenhouse is not confirmed eligible for an agricultural tariff. This is not a claim that an actual greenhouse would automatically qualify for A-6.

PG&E also lists agricultural schedules (AG, AG-1, AG-4, etc.). Whether a greenhouse qualifies depends on the actual customer/business and tariff eligibility rules. We should not assume an agricultural tariff applies simply because lettuce is being grown. For the model, keep A-6 as the baseline and treat an agricultural tariff as a separate scenario only after eligibility is confirmed.

## Current A-6 bundled energy rates
Effective 1 March 2026, PG&E's Advice Letter 7846-E lists these **total bundled energy rates**:

| Period | Rate |
|---|---:|
| Peak Summer | $0.48193/kWh |
| Part-Peak Summer | $0.44042/kWh |
| Off-Peak Summer | $0.38794/kWh |
| Part-Peak Winter | $0.37889/kWh |
| Off-Peak Winter | $0.37785/kWh |

Customer charges:
- Single-phase: $0.32854 per meter per day
- Poly-phase: $0.82136 per meter per day

Summer/winter labels and exact time windows must be mapped using the selected tariff's current time-period sheet. PG&E's business TOU overview currently describes commercial peak hours as 4–9 p.m. daily, and notes that summer commercial rates are in effect June–September. Do not automatically apply a residential schedule to this business tariff.

## Important limitations
1. These are PG&E **bundled** rates. A customer receiving generation through a Community Choice Aggregator (CCA) or Direct Access may have a different generation charge and billing structure.
2. A-6 is a provisional modeling tariff, not a confirmed rate for a real greenhouse. Confirm eligibility and meter/service characteristics before presenting the model as an actual customer bill.
3. PG&E tariffs can change. Preserve the effective date and re-check the official tariff before final submission.
4. The kWh rates are energy charges; customer charges and any applicable demand charges/other bill items should be handled separately if required by the chosen service.
5. Do not use these import rates as solar export-credit rates. Exports under a solar compensation program are valued under separate rules.
6. For the model, hourly energy savings should be calculated by matching PV generation and greenhouse load at the same time interval, then applying the rate for that interval.

## Suggested model approach
- Use the five A-6 bundled rates as the initial time-of-use price inputs.
- Include the appropriate customer charge separately only if modeling the full monthly bill.
- Before final bill calculations, verify A-6 time-period hours and seasonal boundaries from the current A-6 tariff sheet. PG&E's general business TOU page is an overview, not a substitute for the exact tariff.
- Add a second agricultural-rate scenario only if eligibility can be established from PG&E's tariff applicability rules.

## Sources
1. PG&E Advice Letter 7846-E, effective March 1, 2026; A-6 tariff sheet 4 contains the total bundled rates and customer charges:
https://www.pge.com/tariffs/assets/pdf/adviceletter/ELEC_7846-E.pdf
2. PG&E current and historical electric rates:
https://www.pge.com/tariffs/en/rate-information/electric-rates.html
3. PG&E tariff schedule list (A-6 and agricultural schedules):
https://www.pge.com/tariffs/en.html
4. PG&E Time-of-Use rate plans, business section (commercial peak period overview):
https://www.pge.com/en/account/rate-plans/time-of-use-rate-plans.html

Citation note: the official A-6 bundled rates above are from Advice Letter 7846-E, submitted February 27, 2026 and effective March 1, 2026. The source rate sheet is the controlling source for the tariff's actual period labels and prices.
