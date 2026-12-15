"""Illustrative task queue ranked by independent target-gap opportunity, before costs."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from revenue_leak import ACTIONS, analyze_revenue_leak, load_revenue_data, money, percent

if __name__ == "__main__":
    metrics = analyze_revenue_leak(load_revenue_data())
    ranked = sorted((s for s in metrics["scenarios"] if s["target_uplift"] is not None and s["target_uplift"] > 1e-8), key=lambda s: s["target_uplift"], reverse=True)
    print("Synthetic investigation queue; not a resource allocation decision.")
    for i, scenario in enumerate(ranked, 1):
        owner, action = ACTIONS[scenario["stage"]]
        print(f"{i}. {scenario['stage']}: {money(scenario['target_uplift'])} modeled gross revenue; {owner}. {action}")
    if not ranked:
        print("No identifiable positive target-gap scenario.")
    print("Estimate intervention cost, feasibility and contribution margin before prioritizing delivery.")
