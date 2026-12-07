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
        entry = {"league_id": lg["league_id"], "label": label}
        try:
            with open(os.path.join(ROOT, "state", f"dashboard_state_{lg['league_id']}.json")) as f:
                st = json.load(f)
            managers = st.get("managers") or []
            entry.update({
                "label": st.get("league_name") or label,
                "teams": len(managers),
                "gameweek": st.get("gameweek"),
                "live": bool(st.get("gameweek_live")),
                # Team names only (no manager names), so the menu can show "You: <team>".
                "team_names": {str(m["entry_id"]): m.get("name") for m in managers if m.get("entry_id")},
            })
        except (OSError, ValueError):
            pass
        menu.append(entry)
    with open(out_path, "w") as f:
        json.dump(menu, f)
    print(json.dumps(menu))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "leagues.json")
