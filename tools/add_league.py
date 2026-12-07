"""Adds an FPL Draft league to config.json from an "Add a league" GitHub issue.

Run by .github/workflows/add-league.yml. Reads the issue from environment variables,
checks the league exists on the Draft API, appends it to config.json and writes
the outcome to $GITHUB_OUTPUT for the workflow to comment on the issue.

Usage outside Actions (for testing):
    ISSUE_BODY="### Draft league ID\n\n12345" python tools/add_league.py
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

CONFIG_F = os.path.join(ROOT, "config.json")


def parse_league_id(text):
    """A league ID from what someone typed: a bare number or a Draft site URL."""
    text = text or ""
    m = re.search(r"league/(\d{2,9})", text)          # .../league/12345/...
    if m:
        return int(m.group(1))
    # Issue forms put the answer under its heading; take the first standalone number.
    m = re.search(r"(?m)^\s*(\d{2,9})\s*$", text)
    if m:
        return int(m.group(1))
    m = re.search(r"\b(\d{2,9})\b", text)
    return int(m.group(1)) if m else None


def output(**kw):
    path = os.environ.get("GITHUB_OUTPUT")
    lines = [f"{k}={str(v).replace(chr(10), ' ')}" for k, v in kw.items()]
    if path:
        with open(path, "a") as f:
            f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    league_id = parse_league_id(os.environ.get("ISSUE_BODY", "")) or parse_league_id(
        os.environ.get("ISSUE_TITLE", ""))
    if not league_id:
        output(status="invalid", message="I couldn't find a league ID in this request. "
               "Paste the number from your league's address on draft.premierleague.com.")
        return

    with open(CONFIG_F) as f:
        config = json.load(f)
    if any(lg["league_id"] == league_id for lg in config["leagues"]):
        output(status="exists", league_id=league_id,
               message=f"League {league_id} is already on the site.")
        return

    import fpl_api  # imported late so parsing can be tested without network access
    try:
        details = fpl_api.league_details(league_id)
    except Exception as e:  # 404 for an unknown league, or the API is down
        output(status="not_found", league_id=league_id,
               message=f"FPL Draft has no league {league_id}, or it didn't answer ({type(e).__name__}). "
                       "Check the number and try again.")
        return

    league = details.get("league") or {}
    name = (league.get("name") or f"League {league_id}").strip()
    teams = len(details.get("league_entries") or [])
    config["leagues"].append({"league_id": league_id, "my_entry_id": None, "label": name})
    with open(CONFIG_F, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")
    output(status="added", league_id=league_id, league_name=name, teams=teams,
           message=f"Added **{name}** ({teams} teams). Its data builds on the next update, "
                   "usually within 10 minutes.")


if __name__ == "__main__":
    main()
