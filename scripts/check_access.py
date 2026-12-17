"""Check a sanitized JSON summary on stdin. No credentials or network required."""
import json
import sys


def check(row):
    keys = {"route", "task", "granted", "asset", "tool"}
    if type(row) is not dict or set(row) != keys:
        raise ValueError
    if row["route"] not in ("mcp", "api") or row["task"] not in ("read", "manage"):
        raise ValueError
    scopes = row["granted"]
    if scopes is not None and (type(scopes) is not list or
                               any(type(s) is not str for s in scopes)):
        raise ValueError
    gaps = []
    if scopes is None:
        gaps.append("grants_unknown")
    else:
        if row["route"] == "mcp" and "ads_mcp_management" not in scopes:
            gaps.append("ads_mcp_management")
        if "ads_management" not in scopes:
            if row["task"] == "manage":
                gaps.append("ads_management")
            elif "ads_read" not in scopes:
                gaps.append("ads_read")
    for key in ("asset", "tool"):
        if row[key] is None:
            gaps.append(key + "_unknown")
        elif type(row[key]) is not bool:
            raise ValueError
        elif not row[key]:
            gaps.append(key + "_missing")
    return {"gaps": gaps, "live_access": "not_tested"}


if __name__ == "__main__":
    try:
        print(json.dumps(check(json.load(sys.stdin))))
    except (ValueError, TypeError):
        sys.exit("Invalid input. See references/setup.md")
