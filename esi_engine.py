#!/usr/bin/env python3
"""ESI Calculator — MY_apps #106.

Rules (verified 11 Nov 2026; see README for sources):
- Employee 0.75% + employer 3.25% of gross wages (total 4%),
  in force from 1 July 2019 (ESIC; esic.gov.in).
- Wage ceiling Rs 21,000/month (Rs 25,000/month for persons with
  disability). Above the ceiling the employee is not covered.
- Employees with average daily wage up to Rs 176 pay NO employee
  share; the employer still pays 3.25%.
- Contributions are due by the 15th of the following month.
- Coverage runs by contribution period (Apr–Sep, Oct–Mar): an
  employee covered at the start of a period stays covered until the
  period ends even if wages rise above the ceiling mid-period.
- Applicability: factories / notified establishments with 10+ employees
  (20 in some states / central sphere).
- Contributions are rounded to the nearest rupee (half up).

Inputs are the user's own figures only; output is an estimate,
not legal or payroll advice — verify on esic.gov.in.
"""
import math

EMPLOYEE_RATE = 0.0075
EMPLOYER_RATE = 0.0325
CEILING = 21000.0
CEILING_DISABLED = 25000.0
DAILY_WAGE_EXEMPTION = 176.0


def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n


def _int(value, field, minimum=None, maximum=None):
    n = _num(value, field, minimum=minimum, maximum=maximum)
    if n != int(n):
        raise ValueError("%s must be a whole number" % field)
    return int(n)


def _round_rupee(x):
    return int(math.floor(x + 0.5))


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    wages = _num(payload.get("gross_wages"), "gross_wages", minimum=0,
                 maximum=10000000)
    months = _int(payload.get("months", 12), "months", minimum=1,
                  maximum=600)
    disabled = payload.get("disabled", False)
    if not isinstance(disabled, bool):
        raise ValueError("disabled must be true or false")
    daily = payload.get("avg_daily_wage", None)
    if daily is None or daily == "":
        daily = None
    else:
        daily = _num(daily, "avg_daily_wage", minimum=0, maximum=100000)
    return {"gross_wages": wages, "months": months, "disabled": disabled,
            "avg_daily_wage": daily}


def build(inp):
    wages = inp["gross_wages"]
    months = inp["months"]
    ceiling = CEILING_DISABLED if inp["disabled"] else CEILING
    covered = wages <= ceiling
    exempt = (inp["avg_daily_wage"] is not None
              and inp["avg_daily_wage"] <= DAILY_WAGE_EXEMPTION)
    if covered:
        employee = 0 if exempt else _round_rupee(wages * EMPLOYEE_RATE)
        employer = _round_rupee(wages * EMPLOYER_RATE)
    else:
        employee = 0
        employer = 0
    total = employee + employer
    return {
        "title": "ESI break-up — Rs %s gross wages/month"
                 % _inr(wages),
        "inputs": {
            "gross_wages": wages,
            "months": months,
            "disabled": inp["disabled"],
            "avg_daily_wage": inp["avg_daily_wage"],
        },
        "wage_ceiling": ceiling,
        "covered": covered,
        "coverage_note": (
            "Covered: gross wages are within the Rs %s/month ceiling%s."
            % (_inr(ceiling),
               " (persons with disability)" if inp["disabled"] else "")
            if covered else
            "NOT covered: gross wages exceed the Rs %s/month ceiling%s. "
            "No ESI contribution is due for this employee — BUT if the "
            "employee was covered at the start of the current contribution "
            "period (Apr–Sep or Oct–Mar), contributions continue until "
            "that period ends." % (_inr(ceiling),
               " (persons with disability)" if inp["disabled"] else "")),
        "employee_exempt": exempt,
        "exemption_note": (
            "Average daily wage Rs %s is up to Rs 176, so the employee "
            "pays no employee share; the employer still pays 3.25%%."
            % _inr(inp["avg_daily_wage"])
            if exempt else
            ("Average daily wage above Rs 176, so the 0.75%% employee "
             "share applies." if inp["avg_daily_wage"] is not None else
             "No average daily wage given — 0.75%% employee share "
             "applied. Enter the average daily wage to check the "
             "Rs 176/day exemption.")),
        "monthly": {
            "employee_0_75pct": employee,
            "employer_3_25pct": employer,
            "total_4pct": total,
        },
        "annual": {
            "months": months,
            "employee": employee * months,
            "employer": employer * months,
            "total": total * months,
        },
        "breakdown": [
            "Employee share (0.75%% of Rs %s): Rs %s/month"
            % (_inr(wages), _inr(employee)),
            "Employer share (3.25%% of Rs %s): Rs %s/month"
            % (_inr(wages), _inr(employer)),
            "Total ESI contribution: Rs %s/month; %d-month total Rs %s"
            % (_inr(total), months, _inr(total * months)),
            "Due by the 15th of the following month (ESIC portal).",
        ],
        "footnotes": [
            "Rates 0.75%% employee + 3.25%% employer in force from "
            "1 July 2019; ceiling Rs 21,000/month (Rs 25,000 for persons "
            "with disability). Verify on esic.gov.in.",
            "Contributions are rounded to the nearest rupee.",
            "Coverage runs by contribution period (Apr–Sep, Oct–Mar): "
            "an employee covered at the start of a period stays covered "
            "until the period ends even if wages rise above the ceiling.",
            "ESI applies to factories / notified establishments with 10+ "
            "employees (20 in some states / central sphere).",
            "Estimate only — not legal or payroll advice.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    m = result["monthly"]
    a = result["annual"]
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Covered:** %s" % ("Yes" if result["covered"] else "No"))
        lines.append("**Wage ceiling:** Rs %s/month"
                     % _inr(result["wage_ceiling"]))
        lines.append("**Employee share (0.75%%):** Rs %s/month"
                     % _inr(m["employee_0_75pct"]))
        lines.append("**Employer share (3.25%%):** Rs %s/month"
                     % _inr(m["employer_3_25pct"]))
        lines.append("**Total:** Rs %s/month; %d-month total Rs %s"
                     % (_inr(m["total_4pct"]), a["months"], _inr(a["total"])))
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Covered: %s" % ("Yes" if result["covered"] else "No"))
        lines.append("Wage ceiling: Rs %s/month"
                     % _inr(result["wage_ceiling"]))
        lines.append("Employee share (0.75%%): Rs %s/month"
                     % _inr(m["employee_0_75pct"]))
        lines.append("Employer share (3.25%%): Rs %s/month"
                     % _inr(m["employer_3_25pct"]))
        lines.append("Total: Rs %s/month; %d-month total Rs %s"
                     % (_inr(m["total_4pct"]), a["months"], _inr(a["total"])))
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
