#!/usr/bin/env python3
"""Project a single case from JSON on stdin. All shares are fractions."""
import argparse
import json
import math
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, required, optional=""):
    require(isinstance(obj, dict), "expected an object")
    missing = set(required.split()) - obj.keys()
    extra = obj.keys() - set((required + " " + optional).split())
    require(not missing, f"missing fields: {sorted(missing)}")
    require(not extra, f"unknown fields: {sorted(extra)}")


def number(x, field, limit=math.inf):
    require(type(x) in (float, int) and math.isfinite(x) and 0 <= x <= limit,
            f"invalid {field}: expected a finite nonnegative number up to {limit}")
    return x


def series(value, months, field, limit=math.inf):
    values = value if isinstance(value, list) else [value] * months
    require(len(values) == months, f"{field} needs one value per month")
    return [number(x, field, limit) for x in values]


def named_rows(items):
    require(isinstance(items, list) and items, "expected a nonempty array")
    names = set()
    for item in items:
        name = item.get("name") if isinstance(item, dict) else None
        require(isinstance(name, str) and name.strip(), "each row needs a name")
        key = name.strip().casefold()
        require(key not in names, f"duplicate row: {name}")
        names.add(key)
        yield item


def effort(packages, currency, quote=None):
    low = likely = high = cost = 0
    expected = {}
    for item in named_rows(packages):
        fields(item, "name days", "day_rate")
        days = item["days"]
        require(isinstance(days, list) and len(days) == 3, "days needs three estimates")
        o, m, p = [number(d, "days") for d in days]
        require(o <= m <= p, "expected optimistic <= likely <= pessimistic")
        low += o
        likely += m
        high += p
        mean = (o + 4 * m + p) / 6
        expected[item["name"]] = mean
        if "day_rate" in item:
            require(currency, "day_rate needs currency")
            cost += mean * number(item["day_rate"], "day_rate")
    priced = all("day_rate" in item for item in packages)
    days = sum(expected.values())
    result = dict(optimistic_days=low, likely_days=likely, pessimistic_days=high,
                  expected_days=days, by_package=expected, expected_cost=cost if priced else None)
    if quote is not None:
        fields(quote, "day_rate reserve", "increment_days")
        require(currency, "quote needs currency")
        increment = number(quote.get("increment_days", 0), "increment_days")
        billed = round_up(days / increment) * increment if increment else days
        base = billed * number(quote["day_rate"], "day_rate")
        reserve = base * number(quote["reserve"], "reserve", 1)
        result["quote"] = dict(billed_days=billed, base=base, reserve=reserve, total=base + reserve)
    return result


def meets(actual, goal):
    return actual >= goal or math.isclose(actual, goal, rel_tol=1e-12)


def round_up(x):
    return round(x) if math.isclose(x, round(x), rel_tol=1e-12) else math.ceil(x)


def success_threshold(successes, attempts, unit_gain, net, active_months):
    """Solve for successful attempts with the other activities held fixed."""
    if attempts <= 0 or unit_gain <= 0:
        return None
    # Avoid rounding a cancellation residue up to a whole success per day.
    margin = net / unit_gain
    needed = 0 if meets(margin, successes) else successes - margin
    minimum = round_up(needed)
    result = dict(min_successes=minimum, min_rate=needed / attempts,
                  reachable=meets(attempts, minimum))
    if active_months:
        days = sum(days for days, _ in active_months)
        result["per_day"] = round_up(needed / days)
        result["daily_rate"] = result["per_day"] * days / attempts
        result["daily_reachable"] = all(meets(volume, result["per_day"] * days)
                                        for days, volume in active_months)
    return result


def target_amount(target, baseline):
    require(("amount" in target) != ("fraction" in target), "use amount or fraction")
    if "fraction" in target:
        require(baseline > 0, "relative target requires a positive baseline")
        goal = baseline * number(target["fraction"], "fraction", 1)
    else:
        goal = number(target["amount"], "amount")
    require(goal > 0, "target must be positive")
    return goal


def baseline(data):
    """One current period. Cases count distinct outcomes, volume counts task executions."""
    fields(data, "cases activities target", "currency")
    cases = number(data["cases"], "cases")
    require(cases > 0, "positive case count required")
    target = data["target"]
    fields(target, "unit", "amount fraction")
    unit = target["unit"]
    require(unit in ("hours", "cash"), "unit must be hours or cash")
    cash = unit == "cash"
    if cash:
        require(isinstance(data.get("currency"), str) and data["currency"].strip(), "currency required")
    current = ceiling = 0
    for task in named_rows(data["activities"]):
        fields(task, "name volume minutes" + (" hourly_cost before_fee" if cash else ""), "eligible")
        volume = number(task["volume"], "volume")
        workload = volume * number(task["minutes"], "minutes") / 60
        if cash:
            workload = (workload * number(task["hourly_cost"], "hourly_cost")
                        + volume * number(task["before_fee"], "before_fee"))
        current += workload
        ceiling += workload * number(task.get("eligible", 1), "eligible", 1)
    goal = target_amount(target, current)
    scale = (1 if cash else 60) / cases
    return dict(unit=unit, baseline=current, required_savings=goal, remaining_budget=current - goal,
                upper_bound=ceiling, exceeds_bound=not meets(ceiling, goal),
                per_case_unit=data["currency"] if cash else "minutes",
                required_per_case=goal * scale, remaining_per_case=(current - goal) * scale)


def check_target(target, period, adoption):
    fields(target, "period unit", "amount fraction")
    unit = target["unit"]
    require(unit in ("hours", "cash"), "unit must be hours or cash")
    require(unit != "cash" or "net_cash" in period, "cash target requires financial inputs")
    goal = target_amount(target, period["baseline_" + unit])
    if unit == "hours":
        actual, slope, fixed = period["saved_hours"], period["hours_at_full_adoption"], 0
    else:
        actual, slope, fixed = period["net_cash"], period["variable_cash_at_full_adoption"], period["fixed_cash"]
    # Hold the rollout schedule, volumes, exception rates and costs fixed.
    best = max(0, slope) - fixed
    return dict(unit=unit, period=target["period"], goal=goal, forecast=actual,
                shortfall=goal - actual, met=meets(actual, goal), maximum=best,
                reachable=meets(best, goal), adoption=adoption,
                required_adoption=(goal + fixed) / slope if slope > 0 else None)


def cash_summary(rows, total, one_off):
    """Keep upfront investment separate from recurring monthly savings."""
    total["fixed_cash"] += one_off
    total["net_cash"] -= one_off
    investment = total["fixed_cash"] + total["added_variable_cost"]
    total["incremental_cost"] = investment
    total["gross_cash_avoided"] = total["net_cash"] + investment
    total["roi"] = total["net_cash"] / investment if investment else None
    slope = total["variable_cash_at_full_adoption"]
    total["break_even_adoption"] = total["fixed_cash"] / slope if slope > 0 else None
    total["break_even_reachable"] = slope > 0 and meets(slope, total["fixed_cash"])
    monthly_net = rows[-1]["net_cash"]
    total["payback_months_at_final_rate"] = one_off / monthly_net if monthly_net > 0 and one_off else None
    # First month-end with costs recovered through the end of the horizon.
    balance = -one_off
    incurred = one_off
    recovered = None
    for i, row in enumerate(rows, 1):
        balance += row["net_cash"]
        row["cumulative_cash"] = balance
        incurred += row["fixed_cash"] + row["added_variable_cost"]
        if balance < -1e-9:
            recovered = None
        elif recovered is None and incurred > 0:
            recovered = i
    total["payback_month"] = recovered


def project(data, monthly=False):
    fields(data, "months activities adoption ramp", "currency finance fte_hours work quote target operating_days")
    count = data["months"]
    require(type(count) is int and count > 0, "months must be a positive integer")
    adoption = number(data["adoption"], "adoption", 1)
    ramp = series(data["ramp"], count, "ramp", 1)
    cash = "finance" in data
    currency = data.get("currency")
    if "currency" in data:
        require(isinstance(currency, str) and currency.strip(), "currency must be a nonempty string")
    if cash:
        require(currency, "finance needs currency")
        fields(data["finance"], "one_off monthly")
        one_off = number(data["finance"]["one_off"], "one_off")
        recurring = series(data["finance"]["monthly"], count, "monthly")

    rows = [dict(baseline_hours=0, hours_at_full_adoption=0) for _ in ramp]
    if cash:
        for i, row in enumerate(rows):
            row.update(baseline_cash=0, variable_cash_at_full_adoption=0,
                       fixed_cash=recurring[i], added_variable_cost=0)

    activities = {}
    thresholds = {}
    days = None
    if "operating_days" in data:
        days = series(data["operating_days"], count, "operating_days")
        require(sum(days) > 0, "positive operating days required")
    for task in named_rows(data["activities"]):
        required = "name volume minutes eligible success_minutes exception_rate"
        if cash:
            required += " hourly_cost cash_share before_fee after_fee"
        fields(task, required, "exception_minutes" + ("" if cash else " hourly_cost"))
        volumes = series(task["volume"], count, "volume")
        minutes = number(task["minutes"], "minutes")
        eligible = number(task["eligible"], "eligible", 1)
        success = number(task["success_minutes"], "success_minutes")
        failure = number(task["exception_rate"], "exception_rate", 1)
        require(not failure or "exception_minutes" in task, "provide total exception_minutes")
        fallback = number(task.get("exception_minutes", 0), "exception_minutes")
        retained = success * (1 - failure) + fallback * failure
        if "hourly_cost" in task:
            require(currency, "hourly_cost needs currency")
            rate = number(task["hourly_cost"], "hourly_cost")
        if cash:
            share = number(task["cash_share"], "cash_share", 1)
            before = number(task["before_fee"], "before_fee")
            after = number(task["after_fee"], "after_fee")
        saved = attempts = 0
        active_months = []
        for i, row in enumerate(rows):
            attempted = volumes[i] * eligible * ramp[i]
            attempts += attempted * adoption
            if days and attempted * adoption > 0:
                require(days[i] > 0, "attempts require operating days")
                active_months.append((days[i], attempted * adoption))
            hours = attempted * (minutes - retained) / 60
            saved += hours * adoption
            row["baseline_hours"] += volumes[i] * minutes / 60
            row["hours_at_full_adoption"] += hours
            if cash:
                labor = hours * rate * share
                fees = attempted * (before - after)
                row["baseline_cash"] += volumes[i] * (minutes * rate / 60 + before)
                row["variable_cash_at_full_adoption"] += labor + fees
                row["added_variable_cost"] += adoption * (max(0, -fees) + max(0, -labor))
        volume = sum(volumes)
        successes = attempts * (1 - failure)
        current = volume * minutes / 60
        result = dict(volume=volume, eligible=volume * eligible, attempted=attempts,
                      successful=successes, effective_rate=successes / volume if volume else None,
                      baseline_hours=current, saved_hours=saved, remaining_hours=current - saved)
        if "hourly_cost" in task:
            result["time_value"] = saved * rate
        if cash and "exception_minutes" in task:
            thresholds[task["name"]] = ((fallback - success) * rate * share / 60, active_months)
        activities[task["name"]] = result

    for row in rows:
        row["saved_hours"] = row["hours_at_full_adoption"] * adoption
        row["remaining_hours"] = row["baseline_hours"] - row["saved_hours"]
        if cash:
            row["net_cash"] = row["variable_cash_at_full_adoption"] * adoption - row["fixed_cash"]
    total = {field: sum(row[field] for row in rows) for field in rows[0]}
    if all("time_value" in a for a in activities.values()):
        total["time_value"] = sum(a["time_value"] for a in activities.values())
    if "fte_hours" in data:
        fte = number(data["fte_hours"], "fte_hours")
        require(fte > 0, "positive productive hours per FTE per month required")
        total["average_fte_freed"] = total["saved_hours"] / (count * fte)

    if cash:
        cash_summary(rows, total, one_off)
        for name, (gain, active_months) in thresholds.items():
            item = activities[name]
            item["break_even"] = success_threshold(item["successful"], item["attempted"],
                                                   gain, total["net_cash"], active_months)

    result = dict(months=count, activities=activities, total=total, last_month=rows[-1])
    if currency:
        result["currency"] = currency
    if "quote" in data:
        require("work" in data and isinstance(data["quote"], dict), "quote needs a work breakdown and pricing")
    if "work" in data:
        result["work"] = effort(data["work"], currency, data.get("quote"))
    if "target" in data:
        target = data["target"]
        require(isinstance(target, dict) and target.get("period") in ("total", "last_month"),
                "target period must be total or last_month")
        result["target"] = check_target(target, result[target["period"]], adoption)
    if monthly:
        result["monthly"] = rows
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--monthly", action="store_true", help="include each month's projection")
    mode.add_argument("--baseline", action="store_true", help="size a target from current data only")
    mode.add_argument("--effort", action="store_true", help="estimate work independently of adoption")
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin)
        if args.effort:
            fields(data, "work", "quote currency")
            result = effort(data["work"], data.get("currency"), data.get("quote"))
        elif args.baseline:
            result = baseline(data)
        else:
            result = project(data, args.monthly)
        print(json.dumps(result, allow_nan=False))
    except (ValueError, OverflowError) as error:
        parser.error(str(error))
