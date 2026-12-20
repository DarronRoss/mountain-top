"""Source health and coverage model, with a static accessible HTML dashboard."""

import html
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .pipeline import is_failure, parse_time
from .stages import STAGES, stage_counts

TERMS_REVIEW_DAYS = 365
FAILURE_WINDOW_DAYS = 30


def load_geography(repo_root):
    data = json.loads((Path(repo_root) / "data" / "wealth-validation-queue.json").read_text(encoding="utf-8"))
    return {"years": data["years"], "cities": data["cities"], "states": data["states"]}


def declared_places(coverage, geography):
    places = set()
    for item in coverage["places"]:
        if item == "all-cities":
            places |= set(geography["cities"])
        elif item == "all-states":
            places |= set(geography["states"])
        else:
            places.add(item)
    return places


def declared_years(coverage, geography):
    return set(geography["years"]) if coverage["years"] == "all" else {y for y in coverage["years"]}


def source_health(source, store, now):
    sid = source["id"]
    state = store.state(sid)
    since = (now - timedelta(days=FAILURE_WINDOW_DAYS)).isoformat(timespec="seconds")
    rows = store.db.execute("SELECT outcome, requested_at FROM retrievals WHERE source_id=? ORDER BY id", (sid,)).fetchall()
    failures = [r for r in rows if is_failure(r["outcome"])]
    recent_failures = [r for r in failures if r["requested_at"] >= since]
    last_success = parse_time(state.get("last_success_at"))
    stale_after = timedelta(hours=source["refresh"]["staleAfterHours"])
    circuit = parse_time(state.get("circuit_open_until"))
    rights = source["rights"]

    if not source["enabled"]:
        access = "disabled"
    elif circuit and now < circuit:
        access = "circuit-open"
    elif state.get("last_outcome") == "skipped-credential-missing" or (rows and rows[-1]["outcome"] == "skipped-credential-missing"):
        access = "credential-missing"
    elif last_success is None:
        access = "never-retrieved" if not failures else "failing"
    elif state.get("consecutive_failures", 0) > 0:
        access = "failing"
    else:
        access = "ok"

    stale_source = source["enabled"] and (last_success is None or now - last_success > stale_after)
    stale_records = 0
    cutoff = (now - stale_after).isoformat(timespec="seconds")
    if source["enabled"]:
        stale_records = store.db.execute(
            "SELECT count(*) FROM records WHERE source_id=? AND last_seen_at < ?", (sid, cutoff)).fetchone()[0]
    terms_age = None
    if rights.get("termsCheckedOn"):
        terms_age = (now.date() - datetime.fromisoformat(rights["termsCheckedOn"]).date()).days
    rights_flags = []
    if rights["status"] in ("unverified", "unknown"):
        rights_flags.append("rights unverified")
    if rights["status"] == "restricted":
        rights_flags.append("restricted")
    if not rights.get("termsCheckedOn"):
        rights_flags.append("terms never checked")
    elif terms_age is not None and terms_age > TERMS_REVIEW_DAYS:
        rights_flags.append("terms check older than {} days".format(TERMS_REVIEW_DAYS))
    if not rights["storagePermitted"]:
        rights_flags.append("raw storage not permitted")
    return {
        "id": sid, "title": source["title"], "publisher": source["publisher"], "kind": source["kind"], "format": source["format"],
        "enabled": source["enabled"], "accessibility": access, "lastAttemptAt": state.get("last_attempt_at"),
        "lastSuccessAt": state.get("last_success_at"), "lastOutcome": state.get("last_outcome"),
        "consecutiveFailures": state.get("consecutive_failures", 0),
        "failedConnections": {"total": len(failures), "last30Days": len(recent_failures)},
        "stale": {"source": bool(stale_source), "records": stale_records, "staleAfterHours": source["refresh"]["staleAfterHours"]},
        "records": store.db.execute("SELECT count(*) FROM records WHERE source_id=?", (sid,)).fetchone()[0],
        "rights": {"status": rights["status"], "licenseId": rights.get("licenseId"), "termsUrl": rights.get("termsUrl"),
                   "termsCheckedOn": rights.get("termsCheckedOn"), "storagePermitted": rights["storagePermitted"],
                   "displayMode": rights["displayMode"], "flags": rights_flags},
    }


def build_health(registry, store, geography, now=None):
    now = now or datetime.now(timezone.utc)
    sources = [source_health(s, store, now) for s in registry["sources"]]
    cells = {}
    for source in registry["sources"]:
        places, years = declared_places(source["coverage"], geography), declared_years(source["coverage"], geography)
        for place in places:
            for year in years:
                cell = cells.setdefault("{}:{}".format(place, year), {"declared": [], "planned": [], "records": 0})
                cell["declared" if source["enabled"] else "planned"].append(source["id"])
    for row in store.db.execute("SELECT work_key, count(*) AS n FROM records WHERE work_key IS NOT NULL GROUP BY work_key"):
        cells.setdefault(row["work_key"], {"declared": [], "planned": [], "records": 0})["records"] = row["n"]

    def matrix(scope):
        ids = geography[scope]
        rows = []
        for place_id, name in ids.items():
            line = []
            for year in geography["years"]:
                cell = cells.get("{}:{}".format(place_id, year), {"declared": [], "planned": [], "records": 0})
                line.append({"year": year, "declaredSources": len(cell["declared"]), "plannedSources": len(cell["planned"]), "records": cell["records"]})
            rows.append({"placeId": place_id, "place": name, "cells": line})
        return rows

    def totals(scope):
        flat = [c for row in matrix(scope) for c in row["cells"]]
        return {"checkpoints": len(flat), "withRecords": sum(c["records"] > 0 for c in flat),
                "declaredOnly": sum(c["records"] == 0 and c["declaredSources"] > 0 for c in flat),
                "registeredDisabledOnly": sum(c["records"] == 0 and c["declaredSources"] == 0 and c["plannedSources"] > 0 for c in flat),
                "uncovered": sum(c["records"] == 0 and c["declaredSources"] == 0 and c["plannedSources"] == 0 for c in flat)}

    by_access = {}
    for s in sources:
        by_access[s["accessibility"]] = by_access.get(s["accessibility"], 0) + 1
    return {
        "schemaVersion": 1, "generatedAt": now.isoformat(timespec="seconds"), "registrySha256": registry["_sha256"],
        "summary": {
            "sources": len(sources), "enabled": sum(s["enabled"] for s in sources), "byAccessibility": by_access,
            "staleSources": sum(s["stale"]["source"] for s in sources), "staleRecords": sum(s["stale"]["records"] for s in sources),
            "failedConnectionsLast30Days": sum(s["failedConnections"]["last30Days"] for s in sources),
            "rightsFlagged": sum(bool(s["rights"]["flags"]) for s in sources),
            "duplicateGroups": len(store.duplicate_groups()), "stages": stage_counts(store),
            "coverage": {"cities": totals("cities"), "states": totals("states")},
        },
        "sources": sources,
        "coverage": {"years": geography["years"], "cities": matrix("cities"), "states": matrix("states")},
        "notes": [
            "Coverage 'records' counts raw candidates mapped to a CC:YYYY key; it is not verification, rights clearance or acceptance.",
            "'Declared' counts only enabled sources whose registry coverage includes the checkpoint; 'planned' counts disabled registered sources.",
        ],
    }


def render_html(report):
    e = html.escape
    summary = report["summary"]
    parts = ["<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
             "<title>Mountain Top source health</title><style>"
             "body{font:14px/1.45 system-ui,sans-serif;margin:1.5rem;color:#1b1b1b;background:#fff}h1,h2{margin:.8rem 0 .4rem}"
             "table{border-collapse:collapse;margin:.5rem 0 1.5rem}th,td{border:1px solid #888;padding:.25rem .5rem;text-align:left;vertical-align:top}"
             "th{background:#eee}.matrix td,.matrix th{text-align:center;padding:.15rem .3rem;font-size:12px}.matrix th.row{text-align:left;white-space:nowrap}"
             ".c-rec{background:#cfe8cf}.c-dec{background:#fff3c4}.c-plan{background:#dde6f5}.c-none{background:#f3d0d0}.wrap{overflow-x:auto}"
             ".tiles span{display:inline-block;border:1px solid #888;padding:.3rem .6rem;margin:0 .4rem .4rem 0}</style></head><body>"]
    parts.append("<h1>Mountain Top open-evidence source health</h1><p>Generated {} from registry <code>{}</code>. "
                 "Raw candidates only; nothing here is verified, rights-cleared, approved or deployed.</p>".format(
                     e(report["generatedAt"]), e(report["registrySha256"][:12])))
    tiles = [("Sources", summary["sources"]), ("Enabled", summary["enabled"]), ("Stale sources", summary["staleSources"]),
             ("Stale records", summary["staleRecords"]), ("Failed connections (30d)", summary["failedConnectionsLast30Days"]),
             ("Rights flagged", summary["rightsFlagged"]), ("Duplicate groups", summary["duplicateGroups"])]
    parts.append("<div class=\"tiles\">" + "".join("<span><b>{}</b> {}</span>".format(v, e(k)) for k, v in tiles) + "</div>")
    parts.append("<h2>Evidence lanes</h2><table><tr>" + "".join("<th>{}</th>".format(e(s)) for s in STAGES) + "</tr><tr>"
                 + "".join("<td>{}</td>".format(summary["stages"][s]) for s in STAGES) + "</tr></table>")
    parts.append("<h2>Sources</h2><div class=\"wrap\"><table><tr><th>Source</th><th>Kind / format</th><th>Accessibility</th><th>Last success</th>"
                 "<th>Last attempt</th><th>Failed (total / 30d / consecutive)</th><th>Stale</th><th>Records</th><th>Rights</th></tr>")
    for s in report["sources"]:
        stale = ("source stale; " if s["stale"]["source"] else "") + "{} stale records".format(s["stale"]["records"])
        rights = "{} · {} · {}".format(s["rights"]["status"], s["rights"]["licenseId"] or "no license recorded", s["rights"]["displayMode"])
        if s["rights"]["flags"]:
            rights += " · " + "; ".join(s["rights"]["flags"])
        parts.append("<tr><td>{}<br><small>{}</small></td><td>{} / {}</td><td><b>{}</b></td><td>{}</td><td>{}</td><td>{} / {} / {}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            e(s["title"]), e(s["id"]), e(s["kind"]), e(s["format"]), e(s["accessibility"]), e(s["lastSuccessAt"] or "never"),
            e(s["lastAttemptAt"] or "never"), s["failedConnections"]["total"], s["failedConnections"]["last30Days"],
            s["consecutiveFailures"], e(stale), s["records"], e(rights)))
    parts.append("</table></div>")
    for scope, label in (("cities", "Cities"), ("states", "States")):
        t = summary["coverage"][scope]
        parts.append("<h2>{} coverage by historical period</h2><p>{} checkpoints: {} with raw records, {} declared by an enabled source only, {} registered by a disabled source only, {} uncovered. "
                     "Cell: records (R), enabled sources (D), disabled sources (P) or none (–).</p><div class=\"wrap\"><table class=\"matrix\"><tr><th>Place</th>".format(
                         label, t["checkpoints"], t["withRecords"], t["declaredOnly"], t["registeredDisabledOnly"], t["uncovered"]))
        parts.append("".join("<th scope=\"col\">{}</th>".format(y) for y in report["coverage"]["years"]) + "</tr>")
        for row in report["coverage"][scope]:
            parts.append("<tr><th class=\"row\" scope=\"row\">{} {}</th>".format(e(row["placeId"]), e(row["place"])))
            for c in row["cells"]:
                if c["records"]:
                    parts.append("<td class=\"c-rec\">{}R</td>".format(c["records"]))
                elif c["declaredSources"]:
                    parts.append("<td class=\"c-dec\">{}D</td>".format(c["declaredSources"]))
                elif c["plannedSources"]:
                    parts.append("<td class=\"c-plan\">{}P</td>".format(c["plannedSources"]))
                else:
                    parts.append("<td class=\"c-none\">–</td>")
            parts.append("</tr>")
        parts.append("</table></div>")
    parts.append("<h2>Notes</h2><ul>" + "".join("<li>{}</li>".format(e(n)) for n in report["notes"]) + "</ul></body></html>")
    return "".join(parts)
