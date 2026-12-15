"""Print the same synthetic scenario decision; not an independent forecast."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from revenue_leak import analyze_revenue_leak, load_revenue_data, build_founder_action_memo

if __name__ == "__main__":
    print(build_founder_action_memo(analyze_revenue_leak(load_revenue_data())))
