"""Deterministic collection: policy gates, rate limits, bounded retries, caching, validation, provenance."""

import os
import time
import urllib.robotparser
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from . import parsers
from .net import RateLimiter, TransportError, USER_AGENT, HttpTransport
from .store import utc_now

FAILURE_OUTCOMES_PREFIX = ("http-", "network-error", "invalid-payload", "too-large", "blocked-", "robots-denied")


def parse_time(value):
    return datetime.fromisoformat(value) if value else None


def is_failure(outcome):
    return outcome.startswith(FAILURE_OUTCOMES_PREFIX)


def with_credential(source, url, headers, environ):
    access = source["access"]
    env = access.get("credentialEnv")
    if not env:
        return url, headers
    value = environ.get(env)
    if not value:
        return None, headers
    if access.get("credentialParam"):
        parsed = urlparse(url)
        query = parse_qsl(parsed.query, keep_blank_values=True) + [(access["credentialParam"], value)]
        url = urlunparse(parsed._replace(query=urlencode(query)))
    else:
        headers = {**headers, access["credentialHeader"]: value}
    return url, headers


class Collector:
    def __init__(self, registry, store, transport=None, limiter=None, clock=None, sleep=time.sleep,
                 environ=None, robots_fetch=None, allow_bulk=False):
        self.registry, self.store = registry, store
        self.transport = transport or HttpTransport()
        self.limiter = limiter or RateLimiter()
        self.now = clock or (lambda: datetime.now(timezone.utc))
        self.sleep = sleep
        self.environ = os.environ if environ is None else environ
        self.robots_fetch = robots_fetch
        self.allow_bulk = allow_bulk
        self._robots = {}

    def _record(self, source, url, outcome, attempts, **extra):
        rights = source["rights"]
        return self.store.add_retrieval(
            source_id=source["id"], url=url, requested_at=self.now().isoformat(timespec="seconds"),
            outcome=outcome, attempts=attempts, rights_status=rights["status"], license_id=rights.get("licenseId"),
            terms_checked_on=rights.get("termsCheckedOn"), registry_sha256=self.registry["_sha256"], **extra)

    def _gate(self, source, state, force):
        """Return an outcome label when the source must not be fetched, else None."""
        if not source["enabled"]:
            return "skipped-disabled"
        if source["kind"] == "bulk-download" and not self.allow_bulk:
            return "skipped-bulk-not-authorised"
        until = parse_time(state.get("circuit_open_until"))
        if until and self.now() < until:
            return "skipped-circuit-open"
        if not force and state.get("last_success_at"):
            age = self.now() - parse_time(state["last_success_at"])
            if age < timedelta(hours=source["refresh"]["intervalHours"]):
                return "skipped-cache-fresh"
        return None

    def _robots_allows(self, source):
        if source["access"]["robots"] != "respect":
            return True
        parsed = urlparse(source["access"]["url"])
        origin = "{}://{}".format(parsed.scheme, parsed.netloc)
        if origin not in self._robots:
            parser = urllib.robotparser.RobotFileParser()
            try:
                text = self.robots_fetch(origin + "/robots.txt") if self.robots_fetch else self._fetch_robots(source, origin)
                parser.parse(text.splitlines())
            except Exception:
                parser.disallow_all = True  # fail closed when robots.txt cannot be read
            self._robots[origin] = parser
        return self._robots[origin].can_fetch(USER_AGENT, source["access"]["url"])

    def _fetch_robots(self, source, origin):
        self.limiter.wait(source["id"], source["limits"]["minIntervalSeconds"])
        response = self.transport.get(origin + "/robots.txt", {}, source["limits"]["timeoutSeconds"], 512 * 1024,
                                      source["access"]["allowedHosts"])
        return response.body.read().decode("utf-8", "replace")

    def collect(self, source_id, force=False):
        source = next((s for s in self.registry["sources"] if s["id"] == source_id), None)
        if source is None:
            raise KeyError(source_id)
        state = self.store.state(source_id)
        url = source["access"]["url"]
        skipped = self._gate(source, state, force)
        if skipped:
            return {"id": source_id, "outcome": skipped}
        if not self._robots_allows(source):
            return self._fail(source, url, "robots-denied", 0, "robots.txt disallows this URL for the collector", state)
        request_url, headers = with_credential(source, url, {"Accept": source["access"].get("accept", "*/*")}, self.environ)
        if request_url is None:
            self._record(source, url, "skipped-credential-missing", 0)
            self.store.db.commit()
            return {"id": source_id, "outcome": "skipped-credential-missing"}
        if state.get("etag"):
            headers["If-None-Match"] = state["etag"]
        if state.get("last_modified"):
            headers["If-Modified-Since"] = state["last_modified"]

        limits = source["limits"]
        response, error, attempts = None, None, 0
        budget = min(limits["maxAttempts"], limits["maxRequestsPerRun"])
        while attempts < budget:
            attempts += 1
            self.limiter.wait(source_id, limits["minIntervalSeconds"])
            try:
                response = self.transport.get(request_url, headers, limits["timeoutSeconds"], limits["maxBytes"],
                                              source["access"]["allowedHosts"])
                error = None
                break
            except TransportError as exc:
                error = exc
                if not exc.retryable or attempts >= budget:
                    break
                delay = exc.retry_after if exc.retry_after is not None else limits.get("backoffSeconds", 1) * 2 ** (attempts - 1)
                self.sleep(min(delay, 300))
        if error is not None:
            return self._fail(source, url, error.outcome, attempts, str(error), state, error.http_status)
        return self._ingest(source, url, response, attempts, state)

    def _fail(self, source, url, outcome, attempts, message, state, http_status=None):
        now = self.now()
        failures = state.get("consecutive_failures", 0) + 1
        updates = {"last_attempt_at": now.isoformat(timespec="seconds"), "last_outcome": outcome, "consecutive_failures": failures}
        limits = source["limits"]
        if failures >= limits.get("circuitBreakerFailures", 3):
            updates["circuit_open_until"] = (now + timedelta(hours=limits.get("circuitCooldownHours", 24))).isoformat(timespec="seconds")
        self._record(source, url, outcome, attempts, http_status=http_status, error=message[:500])
        self.store.update_state(source["id"], **updates)
        self.store.db.commit()
        return {"id": source["id"], "outcome": outcome, "error": message, "consecutiveFailures": failures}

    def _ingest(self, source, url, response, attempts, state):
        now = self.now().isoformat(timespec="seconds")
        sid = source["id"]
        etag = response.headers.get("ETag") if response.headers else None
        modified = response.headers.get("Last-Modified") if response.headers else None
        base = {"last_attempt_at": now, "consecutive_failures": 0, "circuit_open_until": None}
        if response.status == 304:
            self._record(source, url, "not-modified", attempts, http_status=304, sha256=state.get("last_sha256"))
            self.store.update_state(sid, last_success_at=now, last_outcome="not-modified", **base)
            self.store.db.commit()
            return {"id": sid, "outcome": "not-modified"}
        try:
            records, columns = parsers.parse_payload(source, response.body)
            parsers.validate_payload(source, records, columns)
            normalized = [parsers.normalize_record(source, record) for record in records]
        except parsers.PayloadError as exc:
            return self._fail(source, url, "invalid-payload", attempts, str(exc), state, response.status)

        stored = False
        if source["rights"]["storagePermitted"]:
            stored = self.store.save_object(response.sha256, response.body) or self.store.object_path(response.sha256).exists()
        unchanged_payload = state.get("last_sha256") == response.sha256
        rid = self._record(source, url, "unchanged" if unchanged_payload else "updated", attempts,
                           http_status=response.status, sha256=response.sha256, bytes=response.size, stored=int(stored),
                           etag=etag, last_modified=modified, record_count=len(normalized))
        counts = {"new": 0, "changed": 0, "unchanged": 0}
        for item in normalized:
            counts[self.store.upsert_record(sid, item, parsers.content_hash(item), rid, now)] += 1
        self.store.update_state(sid, last_success_at=now, last_outcome="unchanged" if unchanged_payload else "updated",
                                etag=etag, last_modified=modified, last_sha256=response.sha256, **base)
        self.store.db.commit()
        return {"id": sid, "outcome": "unchanged" if unchanged_payload else "updated", "retrievalId": rid,
                "sha256": response.sha256, "stored": stored, "records": len(normalized), **counts}

    def collect_all(self, only=None, force=False):
        results = []
        for source in self.registry["sources"]:
            if only and source["id"] not in only:
                continue
            results.append(self.collect(source["id"], force=force))
        return results
