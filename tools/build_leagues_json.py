"""Writes leagues.json (the site's league menu) from config.json.

Each league shows its real FPL Draft name once the monitor has polled it
(state/dashboard_state_<id>.json); until then, its label from config.json.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(out_path):
    with open(os.path.join(ROOT, "config.json")) as f:
        leagues = json.load(f)["leagues"]
    menu = []
    for lg in leagues:
        label = lg.get("label") or f"League {lg['league_id']}"
        try:
            with open(os.path.join(ROOT, "state", f"dashboard_state_{lg['league_id']}.json")) as f:
                label = json.load(f).get("league_name") or label
        except (OSError, ValueError):
            pass
        menu.append({"league_id": lg["league_id"], "label": label})
    with open(out_path, "w") as f:
        json.dump(menu, f)
    print(json.dumps(menu))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "leagues.json")
