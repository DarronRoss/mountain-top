"""Separated evidence lanes and the promotion rules between them.

raw_candidate -> verified_research -> creative_review -> independent_approval -> deployment

The collector only ever writes raw_candidate. Promotion is an explicit, recorded act by a named actor.
This module records decisions; it never publishes, merges or deploys anything.
"""

import json

from .store import utc_now

STAGES = ["raw_candidate", "verified_research", "creative_review", "independent_approval", "deployment"]
ACTOR_KINDS = {"human", "ai", "script"}
# Who may perform the transition INTO each stage.
ALLOWED_KINDS = {
    "verified_research": {"human", "ai"},
    "creative_review": {"human", "ai"},
    "independent_approval": {"human"},
    "deployment": {"human"},
}
HELD_WORK_KEYS = {"25:1850"}


class PromotionError(ValueError):
    pass


def promote(store, record_key, to_stage, actor, actor_kind, receipt, ai_assisted=False, human_approval_ref=None):
    if to_stage not in STAGES[1:]:
        raise PromotionError("Unknown or non-promotable stage: " + str(to_stage))
    if actor_kind not in ACTOR_KINDS or not actor or not actor.strip():
        raise PromotionError("An actor and actor kind (human|ai|script) are required")
    if not receipt or not receipt.strip():
        raise PromotionError("A receipt reference (handoff file, review link or note) is required")
    row = store.db.execute("SELECT * FROM records WHERE record_key=?", (record_key,)).fetchone()
    if row is None:
        raise PromotionError("Unknown record: " + record_key)
    current = row["stage"]
    if STAGES.index(to_stage) != STAGES.index(current) + 1:
        raise PromotionError("Stages cannot be skipped or repeated: {} -> {}".format(current, to_stage))
    if actor_kind not in ALLOWED_KINDS[to_stage]:
        raise PromotionError("{} must be performed by: {}".format(to_stage, ", ".join(sorted(ALLOWED_KINDS[to_stage]))))
    if row["work_key"] in HELD_WORK_KEYS:
        raise PromotionError("Work key {} is held and cannot be promoted".format(row["work_key"]))
    normalized = json.loads(row["normalized_json"])
    rights = normalized.get("itemRights", {})
    if to_stage == "verified_research" and not row["work_key"]:
        raise PromotionError("Verified research needs a CC:YYYY work key; none is mapped for this record")
    if to_stage == "deployment":
        if not human_approval_ref:
            raise PromotionError("Deployment needs a human approval reference")
        if rights.get("status") in ("restricted", "blocked"):
            raise PromotionError("Item rights block deployment")
    if to_stage == "independent_approval":
        prior = {r["actor"] for r in store.db.execute(
            "SELECT actor FROM stage_ledger WHERE record_key=? AND content_hash=? AND to_stage IN "
            "('verified_research','creative_review')", (record_key, row["content_hash"]))}
        if actor in prior:
            raise PromotionError("Independent approval must come from someone who did not do the research or creative review")
    if (ai_assisted or actor_kind == "ai") and to_stage in ("independent_approval", "deployment"):
        raise PromotionError("AI cannot grant independent approval or deployment")
    note = receipt if not human_approval_ref else "{} | human approval: {}".format(receipt, human_approval_ref)
    with store.db:
        store.ledger(record_key, row["content_hash"], current, to_stage, actor.strip(), actor_kind, ai_assisted or actor_kind == "ai", note)
        store.db.execute("UPDATE records SET stage=? WHERE record_key=?", (to_stage, record_key))
    return {"recordKey": record_key, "from": current, "to": to_stage}


def stage_counts(store):
    counts = {stage: 0 for stage in STAGES}
    for row in store.db.execute("SELECT stage, count(*) AS n FROM records GROUP BY stage"):
        counts[row["stage"]] = row["n"]
    return counts
