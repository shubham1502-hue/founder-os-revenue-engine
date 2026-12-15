"""Fictional leadership update, not actual investor reporting."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from revenue_leak import ACTIONS, analyze_revenue_leak, load_revenue_data, money, percent

if __name__ == "__main__":
    metrics = analyze_revenue_leak(load_revenue_data())
    print("Synthetic leadership update (illustrative only)")
    print(f"Observed cohort revenue: {money(metrics['total_revenue'])}")
    for stage in metrics["scenarios"]:
        print(f"{stage['stage']}: {percent(stage['observed'])} vs {percent(stage['target'])} illustrative target")
    priority = metrics["priority"]
    if priority:
        owner, action = ACTIONS[priority]
        print(f"Investigation: {priority}; {owner}. {action}")
    else:
        print("No identifiable positive target-gap scenario.")
    print("No causal conclusion or forecast; validate intervention economics and cohort maturity.")
