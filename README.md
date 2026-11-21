# ESI Calculator

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Employee 0.75% + employer 3.25% of gross wages (total 4%), wage ceiling Rs 21,000/month (Rs 25,000 for persons with disability), with the Rs 176/day employee-share exemption. **Estimate only — verify on esic.gov.in.**

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded. Results are estimates — verify on esic.gov.in / with a labour consultant.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules (verified 11 Nov 2026)

- Employee 0.75% + employer 3.25% of gross wages, in force from 1 July 2019.
- Wage ceiling Rs 21,000/month; Rs 25,000/month for persons with disability. Above the ceiling the employee is not covered.
- Employees with average daily wage up to Rs 176 pay NO employee share; the employer still pays 3.25%.
- Contributions are due by the 15th of the following month (ESIC portal).
- Coverage runs by contribution period (Apr–Sep, Oct–Mar): an employee covered at the start of a period stays covered until the period ends even if wages rise above the ceiling mid-period.
- Applicability: factories / notified establishments with 10+ employees (20 in some states / central sphere).
- Contributions are rounded to the nearest rupee.
- The ESI scheme now runs under the Code on Social Security, 2020 (in force 21 Nov 2025); rates and the wage ceiling did not change.

Sources (11 Nov 2026): ESIC coverage and contribution pages, esic.gov.in (rates w.e.f. 1 July 2019, ceiling Rs 21,000 / Rs 25,000 disabled, Rs 176 exemption — corroborated across ESIC guidance summaries); ESI Act 1948 / Code on Social Security 2020 Ch. IV.