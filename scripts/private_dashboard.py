"""Render the owner-private checkpoint dashboard to a local, offline HTML file."""

import argparse
import json
from pathlib import Path

from checkpoint_dashboard import build_dashboard


METRICS = (
    "sourceAvailability",
    "imagery",
    "historicalValidation",
    "implementation",
    "testing",
    "deployment",
)


def build_view_model(report):
    checkpoints = report["checkpoints"]
    keys = [row["key"] for row in checkpoints]
    if len(checkpoints) != 1725 or len(set(keys)) != 1725:
        raise ValueError("Private dashboard requires 1,725 unique checkpoint rows")
    rows_by_place = {}
    for row in checkpoints:
        rows_by_place.setdefault(row["placeId"], []).append(row)
    if len(rows_by_place) != 75:
        raise ValueError("Private dashboard requires all 25 city and 50 state routes")
    expected_years = [1475 + 25 * index for index in range(23)]
    for place_id, rows in rows_by_place.items():
        rows.sort(key=lambda row: row["year"])
        if [row["year"] for row in rows] != expected_years:
            raise ValueError(
                "Route {} must contain each of the 23 canonical checkpoints".format(
                    place_id
                )
            )
        if len({(row["place"], row["scope"]) for row in rows}) != 1:
            raise ValueError("Route {} has inconsistent registry metadata".format(place_id))
    places = []
    for place_id, rows in rows_by_place.items():
        scope = rows[0]["scope"]
        planned = len(rows)
        q_pass = sum(
            row["historicalValidation"]["status"] == "pass" for row in rows
        )
        deployment = sum(row["deployment"] == "viewable-private" for row in rows)
        places.append(
            {
                "placeId": place_id,
                "place": rows[0]["place"],
                "scope": scope,
                "planned": planned,
                "sourceListed": sum(
                    row["sourceAvailability"] == "listed" for row in rows
                ),
                "packagedImages": sum(
                    row["imagery"] == "packaged" for row in rows
                ),
                "independentQPass": q_pass,
                "implementationReceipts": sum(
                    row["implementation"]["status"] == "integration-receipt"
                    for row in rows
                ),
                "checkpointTestsTracked": sum(
                    row["testing"] != "not-tracked-per-checkpoint" for row in rows
                ),
                "privateDeployment": deployment,
                "rightsClearance": "not-tracked",
                "percentages": {
                    "sources": round(
                        100 * sum(row["sourceAvailability"] == "listed" for row in rows) / planned,
                        1,
                    ),
                    "imagery": round(
                        100 * sum(row["imagery"] == "packaged" for row in rows) / planned,
                        1,
                    ),
                    "historicalQ": round(100 * q_pass / planned, 1),
                    "implementation": round(
                        100
                        * sum(
                            row["implementation"]["status"] == "integration-receipt"
                            for row in rows
                        )
                        / planned,
                        1,
                    ),
                    "testingTracked": round(
                        100
                        * sum(
                            row["testing"] != "not-tracked-per-checkpoint"
                            for row in rows
                        )
                        / planned,
                        1,
                    ),
                    "privateDeployment": round(100 * deployment / planned, 1),
                },
                "checkpoints": rows,
            }
        )
    places.sort(key=lambda place: (place["scope"] != "city", place["placeId"]))
    scope_counts = {
        scope: {
            "places": sum(place["scope"] == scope for place in places),
            "checkpoints": sum(
                place["planned"] for place in places if place["scope"] == scope
            ),
        }
        for scope in ("city", "state")
    }
    scope_by_key = {
        row["key"]: row["scope"] for row in report["checkpoints"]
    }
    queues = dict(report["gapQueues"])
    queues["citySourceResearch"] = [
        key
        for key in report["gapQueues"]["sourceResearch"]
        if scope_by_key[key] == "city"
    ]
    queues["stateSourceResearch"] = [
        key
        for key in report["gapQueues"]["sourceResearch"]
        if scope_by_key[key] == "state"
    ]
    return {
        "schemaVersion": 1,
        "scopeCounts": scope_counts,
        "places": places,
        "summary": report["summary"],
        "deploymentLedger": report["deploymentLedger"],
        "gapQueues": queues,
        "statusDefinitions": report["statusDefinitions"],
    }


def _safe_json(value):
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def render_html(model):
    data = _safe_json(model)
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Mountain Top · Private Research Dashboard</title>
<style>
:root{color-scheme:light;--ink:#172b3a;--muted:#526574;--line:#cbd5dc;--paper:#f5f7f8;--blue:#174e68;--green:#cce9d5;--amber:#f8e6ae;--red:#f0c3bf;--gray:#e6eaed}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}main{max-width:1600px;margin:auto;padding:clamp(16px,3vw,40px)}h1,h2,h3{line-height:1.15}h1{font-size:clamp(1.7rem,3vw,2.6rem);margin:.2em 0}h2{margin-top:2rem}p{max-width:90ch}.eyebrow{color:var(--blue);font-weight:750;letter-spacing:.08em;text-transform:uppercase}.notice{border-left:5px solid #ad7412;background:#fff7df;padding:12px 16px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}.card{background:white;border:1px solid var(--line);border-radius:8px;padding:14px}.card strong{display:block;font-size:1.45rem;color:var(--blue)}.toolbar{display:flex;flex-wrap:wrap;gap:12px;align-items:end;margin:18px 0}.toolbar label{display:grid;gap:4px;font-weight:650}button,select,input{font:inherit;padding:8px 10px;border:1px solid #728494;border-radius:5px;background:white;color:var(--ink)}button{cursor:pointer}button[aria-pressed=true]{background:var(--blue);color:white}.scroll{overflow:auto;max-width:100%;background:white;border:1px solid var(--line);border-radius:7px}table{border-collapse:separate;border-spacing:0;min-width:100%;font-size:.84rem}th,td{padding:7px 9px;border-right:1px solid #dce2e6;border-bottom:1px solid #dce2e6;text-align:center;white-space:nowrap}thead th{position:sticky;top:0;background:#eaf0f3;z-index:2}th:first-child,td:first-child{position:sticky;left:0;text-align:left;background:white;z-index:1;min-width:190px}thead th:first-child{z-index:3;background:#eaf0f3}.heat{min-width:58px}.pass{background:var(--green)}.partial{background:var(--amber)}.gap{background:var(--red)}.unknown{background:var(--gray);color:#44535f}.blocked{background:#d98e87;color:#341412}.legend{display:flex;gap:12px;flex-wrap:wrap;font-size:.85rem}.legend span{display:inline-flex;align-items:center;gap:5px}.swatch{display:inline-block;width:15px;height:15px;border:1px solid #728494;border-radius:3px}.small{color:var(--muted);font-size:.88rem}.queues{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}.queues details{background:white;border:1px solid var(--line);border-radius:7px;padding:10px 12px}.queues summary{font-weight:700;cursor:pointer}.queues ul{max-height:300px;overflow:auto;padding-left:22px}.definition{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:8px}.definition div{background:white;border:1px solid var(--line);padding:10px;border-radius:6px}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}@media(max-width:640px){main{padding:14px}th:first-child,td:first-child{min-width:145px}.heat{min-width:48px}table{font-size:.76rem}}
</style>
</head>
<body>
<main>
<p class="eyebrow">Local only · no external assets or requests</p>
<h1>Research and checkpoint dashboard</h1>
<p>This generated file contains owner-private deployment status. Keep it on a trusted local device; do not commit, upload, publish, or serve it publicly.</p>
<p class="notice"><strong>Evidence boundaries:</strong> source listings are not verification; packaged imagery is not rights clearance; only exact independent Q receipts count as review; aggregate test passes do not test each checkpoint. State deployment, per-checkpoint test coverage, and item-level image rights are not tracked here.</p>
<section id="overview" class="cards" aria-label="Project totals"></section>
<h2>Route-level coverage by independent measure</h2>
<p class="small">Each percentage is its own numerator over 23 checkpoints; there is no blended completion score. Q PASS is an independent approval indicator only for the exact cited receipt scope.</p>
<div class="scroll"><table><thead><tr><th scope="col">City or state</th><th scope="col">Source listed</th><th scope="col">Packaged imagery</th><th scope="col">Independent Q PASS</th><th scope="col">I receipts</th><th scope="col">Tests tracked</th><th scope="col">Private drafts</th><th scope="col">Rights clearance</th></tr></thead><tbody id="route-summary"></tbody></table></div>
<h2>Historical timeline heatmap</h2>
<div class="toolbar">
<div role="group" aria-label="Geography scope">
<button type="button" class="scope" data-scope="city" aria-pressed="true">25 cities · 575 checkpoints</button>
<button type="button" class="scope" data-scope="state" aria-pressed="false">50 states · 1,150 checkpoints</button>
</div>
<label>Measure
<select id="measure">
<option value="sourceAvailability">Source listed</option><option value="imagery">Packaged imagery</option><option value="historicalValidation">Independent Q review</option><option value="implementation">I receipt</option><option value="testing">Per-checkpoint tests</option><option value="deployment">Private deployment</option>
</select></label>
<label>Filter place<input id="filter" type="search" placeholder="Type a city or state"></label>
</div>
<div class="legend" aria-label="Heatmap legend"><span><i class="swatch pass"></i>Present / passed</span><span><i class="swatch partial"></i>Listed only / unclassified</span><span><i class="swatch gap"></i>Missing / blocked</span><span><i class="swatch unknown"></i>Not tracked / not reviewed</span></div>
<p id="heatmap-status" class="small" aria-live="polite"></p>
<div class="scroll"><table id="heatmap"><thead id="heatmap-head"></thead><tbody id="heatmap-body"></tbody></table></div>
<h2>Research and delivery queues</h2>
<p class="small">Queue membership is a routing hint, not evidence acceptance. Candidate-backed work routes to review rather than duplicate discovery; held evidence stays outside assignment.</p>
<div id="queues" class="queues"></div>
<h2>Status definitions</h2><div id="definitions" class="definition"></div>
</main>
<script id="dashboard-data" type="application/json">""" + data + """</script>
<script>
(() => {
  const model = JSON.parse(document.getElementById('dashboard-data').textContent);
  const years = model.places[0].checkpoints.map(row => row.year);
  const percent = count => (100 * count / 23).toFixed(1) + '%';
  const summary = model.summary;
  const cards = [
    ['Cities', '25 routes · ' + summary.city.planned + ' checkpoints'],
    ['Global city drafts', summary.city.deployment.viewablePrivate + ' / 575 · ' + (100*summary.city.deployment.viewablePrivate/575).toFixed(1) + '% viewable privately'],
    ['State checkpoints', summary.state.planned + ' · 50 routes'],
    ['State sources listed', summary.state.sourceAvailability.listed + ' / 1,150'],
    ['Historical Q PASS', (summary.city.historicalValidation.pass||0) + ' cities · ' + (summary.state.historicalValidation.pass||0) + ' states'],
    ['Research without indexed candidates', summary.researchGapKeys],
    ['Candidate-backed keys awaiting review', summary.candidateKeysAwaitingReview],
    ['Held evidence excluded', summary.heldEvidenceKeys]
  ];
  document.getElementById('overview').innerHTML = cards.map(([label,value]) => '<div class="card"><span>'+label+'</span><strong>'+value+'</strong></div>').join('');

  const routeBody = document.getElementById('route-summary');
  for (const place of model.places) {
    const p = place.percentages;
    const deployed = place.scope === 'city' ? place.privateDeployment + '/23 (' + percent(place.privateDeployment) + ')' : 'Not tracked';
    const cells = [place.place + ' · ' + place.placeId, place.sourceListed+'/23 ('+p.sources+'%)', place.packagedImages+'/23 ('+p.imagery+'%)', place.independentQPass+'/23 ('+p.historicalQ+'%)', place.implementationReceipts+'/23 ('+p.implementation+'%)', place.checkpointTestsTracked+'/23 (tracked)', deployed, 'Not tracked'];
    const tr = document.createElement('tr');
    for (const value of cells) { const td=document.createElement('td'); td.textContent=value; tr.appendChild(td); }
    routeBody.appendChild(tr);
  }
  document.querySelectorAll('.scope').forEach(button => button.addEventListener('click', () => {
    document.querySelectorAll('.scope').forEach(other => other.setAttribute('aria-pressed', String(other===button)));
    drawHeatmap();
  }));
  document.getElementById('measure').addEventListener('change',drawHeatmap);
  document.getElementById('filter').addEventListener('input',drawHeatmap);
  function cellValue(row, metric) {
    if (metric === 'historicalValidation') return row.historicalValidation.status;
    if (metric === 'implementation') return row.implementation.status;
    if (metric === 'testing') return row.testing;
    return row[metric];
  }
  function cellClass(value, metric) {
    if (metric==='sourceAvailability') return value==='listed'?'pass':'gap';
    if (metric==='imagery') return value==='packaged'?'pass':value==='source-only'?'partial':'gap';
    if (metric==='historicalValidation') return value==='pass'?'pass':(['blocked','fail'].includes(value)?'blocked':value==='receipt-unclassified'?'partial':'unknown');
    if (metric==='implementation') return value==='integration-receipt'?'pass':'unknown';
    if (metric==='testing') return value==='tracked'?'pass':'unknown';
    if (metric==='deployment') return value==='viewable-private'?'pass':value==='not-viewable-private'?'gap':'unknown';
    return 'unknown';
  }
  function drawHeatmap() {
    const scope = document.querySelector('.scope[aria-pressed=true]').dataset.scope;
    const metric = document.getElementById('measure').value;
    const query = document.getElementById('filter').value.trim().toLocaleLowerCase();
    const places = model.places.filter(place => place.scope===scope && place.place.toLocaleLowerCase().includes(query));
    document.getElementById('heatmap-status').textContent = places.length+' routes × '+years.length+' checkpoints = '+places.length*years.length+' cells. Historical approval, rights, testing, and deployment remain separate.';
    const head = document.getElementById('heatmap-head');
    head.replaceChildren();
    const header = document.createElement('tr');
    for (const label of ['Place',...years]) { const th=document.createElement('th'); th.scope='col'; th.textContent=label; header.appendChild(th); }
    head.appendChild(header);
    const body = document.getElementById('heatmap-body');
    body.replaceChildren();
    for (const place of places) {
      const tr=document.createElement('tr'), name=document.createElement('th');
      name.scope='row'; name.textContent=place.place+' · '+place.placeId; tr.appendChild(name);
      for (const row of place.checkpoints) {
        const value=cellValue(row,metric), td=document.createElement('td');
        td.className='heat '+cellClass(value,metric);
        td.textContent=value==='not-reviewed'?'—':value==='not-tracked-per-checkpoint'?'N/T':value==='viewable-private'?'V':value==='not-viewable-private'?'—':value==='integration-receipt'?'I':value==='packaged'?'I':value==='source-only'?'S':value==='listed'?'S':value==='missing'?'·':value==='pass'?'Q✓':value;
        const qref=row.historicalValidation.receipt ? ' · '+row.historicalValidation.receipt : '';
        td.title=place.place+' '+row.year+' · '+metric+': '+value+qref;
        td.setAttribute('aria-label',td.title);
        tr.appendChild(td);
      }
      body.appendChild(tr);
    }
  }
  drawHeatmap();
  const queueNames = [
    ['citySourceResearch','City source-research queue'],
    ['stateSourceResearch','State source-research queue'],
    ['candidateReview','Candidate-backed review'],
    ['heldEvidence','Held evidence — do not assign'],
    ['imagery','Source-listed without packaged image'],
    ['historicalValidation','No passing Q receipt'],
    ['implementation','No I integration receipt'],
    ['checkpointTesting','No checkpoint-specific test registry'],
    ['cityDeployment','Not in private city deployment ledger']
  ];
  const queueRoot=document.getElementById('queues');
  for (const [key,label] of queueNames) {
    const values=model.gapQueues[key]||[];
    const details=document.createElement('details'), summary=document.createElement('summary'), list=document.createElement('ul');
    summary.textContent=label+' · '+values.length;
    for (const item of values) { const li=document.createElement('li'); li.textContent=item; list.appendChild(li); }
    details.append(summary,list); queueRoot.appendChild(details);
  }
  const definitions=document.getElementById('definitions');
  for (const [key,value] of Object.entries(model.statusDefinitions)) {
    const box=document.createElement('div'), label=document.createElement('strong'), text=document.createElement('p');
    label.textContent=key; text.textContent=value; box.append(label,text); definitions.appendChild(box);
  }
})();
</script>
</body></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/tmp/mountain-top-private-dashboard.html"),
    )
    args = parser.parse_args()
    report = build_dashboard(args.root.resolve())
    model = build_view_model(report)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_html(model), encoding="utf-8")
    print(
        "Wrote local-only dashboard: {} ({} cities / {} city checkpoints; {} states / {} state checkpoints).".format(
            args.output,
            model["scopeCounts"]["city"]["places"],
            model["scopeCounts"]["city"]["checkpoints"],
            model["scopeCounts"]["state"]["places"],
            model["scopeCounts"]["state"]["checkpoints"],
        )
    )


if __name__ == "__main__":
    main()
