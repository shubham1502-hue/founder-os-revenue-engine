"""Synthetic funnel diagnosis and independent stage scenarios."""
import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_COLUMNS = {"lead_id", "source", "created_at", "demo_booked",
                    "demo_attended", "converted", "revenue", "sales_rep"}
STAGES = ("booking", "attendance", "conversion")
DEFAULT_TARGETS = (0.60, 0.50, 0.20)
ACTIONS = {
    "booking": ("Growth owner", "Test booking friction and lead follow-up."),
    "attendance": ("RevOps owner", "Test reminders and time to demo."),
    "conversion": ("Sales owner", "Test demo quality, objection handling and follow-up."),
}


def validate_csv_schema(df, input_path="data/raw_data.csv"):
    missing = sorted(REQUIRED_COLUMNS - set(df.columns))
    if missing:
        raise ValueError(f"{input_path} is missing required columns: {', '.join(missing)}. "
                         f"Expected columns: {', '.join(sorted(REQUIRED_COLUMNS))}")


def load_revenue_data(input_path=ROOT / "data/raw_data.csv"):
    df = pd.read_csv(input_path)
    validate_csv_schema(df, input_path)
    return df


def analyze_revenue_leak(df, targets=DEFAULT_TARGETS):
    validate_csv_schema(df)
    if df.empty or df["lead_id"].isna().any() or df["lead_id"].duplicated().any():
        raise ValueError("Expected a non-empty dataset with unique lead IDs.")
    flags = df[["demo_booked", "demo_attended", "converted"]]
    if not flags.isin([0, 1]).all().all():
        raise ValueError("Stage flags must be binary and non-null.")
    if (df["demo_attended"] > df["demo_booked"]).any() or (df["converted"] > df["demo_attended"]).any():
        raise ValueError("Stage flags must be nested.")
    revenue = pd.to_numeric(df["revenue"], errors="coerce")
    if revenue.isna().any() or not revenue.map(lambda x: float("-inf") < x < float("inf")).all() or (revenue < 0).any():
        raise ValueError("Revenue must be finite and non-negative.")
    if (revenue[df["converted"] == 0] != 0).any():
        raise ValueError("Non-converted leads cannot carry revenue in this model.")
    if len(targets) != 3 or not all(0 <= t <= 1 for t in targets):
        raise ValueError("Provide three targets between zero and one.")
    n = len(df)
    b, a, c = (int(flags[col].sum()) for col in flags.columns)
    rates = (b / n, a / b if b else None, c / a if a else None)
    total = float(revenue.sum())
    avg = total / c if c else None
    # Without observed downstream rates and revenue per conversion, the
    # counterfactual is unidentified, not zero.
    scenarios = []
    for i, name in enumerate(STAGES):
        rate = rates[i]
        identified = avg is not None and all(x is not None for x in rates)
        def uplift(goal):
            if not identified:
                return None
            adjusted = list(rates)
            adjusted[i] = min(1.0, max(rate, goal))
            return max(0.0, n * adjusted[0] * adjusted[1] * adjusted[2] * avg - total)
        scenarios.append({
            "stage": name, "observed": rate, "target": targets[i],
            "target_uplift": uplift(targets[i]),
            "uplift_1pp": uplift(rate + .01) if rate is not None else None,
            "uplift_5pp": uplift(rate + .05) if rate is not None else None,
            "uplift_10pp": uplift(rate + .10) if rate is not None else None,
        })
    ranked = sorted((s for s in scenarios if s["target_uplift"] is not None and s["target_uplift"] > 1e-8),
                    key=lambda s: s["target_uplift"], reverse=True)
    return {"total_leads": n, "demo_booked": b, "demo_attended": a, "converted": c,
            "booking_rate": rates[0], "attendance_rate": rates[1], "conversion_rate": rates[2],
            "total_revenue": total, "avg_revenue_per_conversion": avg,
            "scenarios": scenarios, "priority": ranked[0]["stage"] if ranked else None}


def money(value):
    return "N/A" if value is None else f"INR {value:,.0f}"


def percent(value):
    return "N/A" if value is None else f"{value:.2%}"


def build_founder_action_memo(metrics):
    lines = ["# Funnel Decision Memo", "", "Synthetic cohort; illustrative targets, not observed market benchmarks.",
             "", f"Leads: {metrics['total_leads']:,}; booked: {metrics['demo_booked']:,}; "
             f"attended: {metrics['demo_attended']:,}; converted: {metrics['converted']:,}.",
             f"Observed cohort revenue: {money(metrics['total_revenue'])}.", "",
             "| Stage | Observed | Target | Incremental revenue to target | +1 pp | +5 pp | +10 pp |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for s in metrics["scenarios"]:
        lines.append(f"| {s['stage']} | {percent(s['observed'])} | {percent(s['target'])} | "
                     f"{money(s['target_uplift'])} | {money(s['uplift_1pp'])} | "
                     f"{money(s['uplift_5pp'])} | {money(s['uplift_10pp'])} |")
    lines.extend(["", "## Decision"])
    stage = metrics["priority"]
    if stage:
        owner, action = ACTIONS[stage]
        lines.extend([f"First investigation under the configured target gaps: {stage}.",
                      f"Owner: {owner}. {action}"])
    else:
        lines.append("No positive, identifiable target-gap scenario. Review targets or collect more data.")
    lines.extend(["", "## Limits",
                  "Each scenario changes only one conditional rate, holds the other rates and revenue per "
                  "conversion constant, and caps conversion at 100%. Scenarios are not additive. "
                  "The result is modeled incremental gross revenue, not profit or guaranteed recovery. "
                  "Root causes, feasibility, incremental costs, contribution margin, and cohort maturity "
                  "require separate evidence. Test a narrow intervention before scaling.", ""])
    return "\n".join(lines)


def write_founder_action_memo(metrics, output_path=ROOT / "outputs/founder_action_memo.md"):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_founder_action_memo(metrics), encoding="utf-8")
    return str(path)


def print_revenue_report(metrics):
    print(build_founder_action_memo(metrics))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/raw_data.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/founder_action_memo.md")
    parser.add_argument("--targets", nargs=3, type=float, default=DEFAULT_TARGETS,
                        metavar=("BOOKING", "ATTENDANCE", "CONVERSION"))
    args = parser.parse_args()
    try:
        metrics = analyze_revenue_leak(load_revenue_data(args.input), args.targets)
    except ValueError as exc:
        parser.error(str(exc))
    print_revenue_report(metrics)
    write_founder_action_memo(metrics, args.output)


if __name__ == "__main__":
    main()
