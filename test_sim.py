#!/usr/bin/env python3
"""Sim tests for esi-calculator (no server, no LLM).

Run: python3 test_sim.py
"""
import sys

import esi_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    # (a) Rs 21,000 — at ceiling: 0.75% = 157.50 -> 158; 3.25% = 682.50 -> 683
    r = esi_engine.build(esi_engine.parse_inputs(
        {"gross_wages": 21000, "months": 12}))
    check("a: covered", r["covered"] is True)
    check("a: employee 158", r["monthly"]["employee_0_75pct"] == 158,
          str(r["monthly"]))
    check("a: employer 683", r["monthly"]["employer_3_25pct"] == 683,
          str(r["monthly"]))
    check("a: total 841", r["monthly"]["total_4pct"] == 841, str(r))
    check("a: annual total 10092", r["annual"]["total"] == 10092, str(r))
    # (b) Rs 10,000: 75 + 325 = 400
    r = esi_engine.build(esi_engine.parse_inputs(
        {"gross_wages": 10000, "months": 12}))
    check("b: employee 75", r["monthly"]["employee_0_75pct"] == 75,
          str(r["monthly"]))
    check("b: employer 325", r["monthly"]["employer_3_25pct"] == 325,
          str(r["monthly"]))
    check("b: total 400", r["monthly"]["total_4pct"] == 400, str(r))
    # (c) Rs 176/day exemption: employee 0, employer still pays
    r = esi_engine.build(esi_engine.parse_inputs(
        {"gross_wages": 10000, "avg_daily_wage": 150}))
    check("c: exempt employee 0",
          r["monthly"]["employee_0_75pct"] == 0, str(r["monthly"]))
    check("c: employer still 325",
          r["monthly"]["employer_3_25pct"] == 325, str(r["monthly"]))
    check("c: exempt flag", r["employee_exempt"] is True)
    # (d) daily wage 177 -> not exempt
    r = esi_engine.build(esi_engine.parse_inputs(
        {"gross_wages": 10000, "avg_daily_wage": 177}))
    check("d: not exempt", r["employee_exempt"] is False
          and r["monthly"]["employee_0_75pct"] == 75, str(r))
    # (e) Rs 25,000 non-disabled -> not covered, zero contributions
    r = esi_engine.build(esi_engine.parse_inputs({"gross_wages": 25000}))
    check("e: not covered", r["covered"] is False)
    check("e: zero contributions",
          r["monthly"]["total_4pct"] == 0, str(r["monthly"]))
    check("e: period note", "contribution" in r["coverage_note"].lower())
    # (f) disabled, Rs 24,000 -> covered at 25,000 ceiling
    r = esi_engine.build(esi_engine.parse_inputs(
        {"gross_wages": 24000, "disabled": True}))
    check("f: disabled covered", r["covered"] is True)
    check("f: employee 180", r["monthly"]["employee_0_75pct"] == 180,
          str(r["monthly"]))
    check("f: employer 780", r["monthly"]["employer_3_25pct"] == 780,
          str(r["monthly"]))
    check("f: ceiling 25000", r["wage_ceiling"] == 25000)
    # (g) disabled Rs 26,000 -> not covered
    r = esi_engine.build(esi_engine.parse_inputs(
        {"gross_wages": 26000, "disabled": True}))
    check("g: disabled over ceiling not covered", r["covered"] is False)
    # validation
    for bad, why in [
            ({"gross_wages": -5}, "negative wages"),
            ({"gross_wages": 10000, "disabled": "yes"}, "bad disabled"),
            ({"gross_wages": 10000, "avg_daily_wage": -1}, "negative daily"),
            ({"gross_wages": 10000, "months": 0}, "months 0"),
            ("not a dict", "non-dict payload"),
    ]:
        try:
            esi_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders
    r = esi_engine.build(esi_engine.parse_inputs({"gross_wages": 21000}))
    md = esi_engine.export_text(r, "md")
    check("export md has 841.00", "841.00" in md, md[:300])
    txt = esi_engine.export_text(r, "txt")
    check("export txt has 158.00", "158.00" in txt)

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
