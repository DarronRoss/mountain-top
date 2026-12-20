"""Rate limiting, bounded retries and an allowlisted HTTPS transport."""

import hashlib
import tempfile
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

USER_AGENT = "MountainTop-evidence-collector/1.0 (read-only; educational; contact via github.com/DarronRoss/mountain-top)"
RETRYABLE = (408, 425, 429, 500, 502, 503, 504)
CHUNK = 64 * 1024
SPOOL = 8 * 1024 * 1024


class TransportError(Exception):
    """Failure with an outcome label used by health reporting."""

    def __init__(self, message, outcome="network-error", http_status=None, retry_after=None, retryable=False):
        super().__init__(message)
        self.outcome = outcome
        self.http_status = http_status
        self.retry_after = retry_after
        self.retryable = retryable


class Response:
    def __init__(self, status, headers, body, url, sha256, size):
        self.status, self.headers, self.body, self.url = status, headers, body, url
        self.sha256, self.size = sha256, size


class RateLimiter:
    """Per-source minimum interval between requests. Clock and sleep are injectable."""

    def __init__(self, clock=time.monotonic, sleep=time.sleep):
        self._clock, self._sleep, self._last = clock, sleep, {}

    def wait(self, source_id, min_interval):
        last = self._last.get(source_id)
        if last is not None:
            delay = last + min_interval - self._clock()
            if delay > 0:
                self._sleep(delay)
        self._last[source_id] = self._clock()


class _AllowlistRedirects(urllib.request.HTTPRedirectHandler):
    def __init__(self, hosts):
        self.hosts = set(hosts)

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname not in self.hosts:
            raise TransportError("Redirect leaves the source allowlist", outcome="blocked-redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class HttpTransport:
    """GET over HTTPS with allowlisted redirects, a hard byte cap and streamed hashing."""

    def get(self, url, headers, timeout, max_bytes, allowed_hosts):
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in allowed_hosts:
            raise TransportError("URL is outside the source allowlist", outcome="blocked-host")
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **headers}, method="GET")
        opener = urllib.request.build_opener(_AllowlistRedirects(allowed_hosts))
        try:
            with opener.open(request, timeout=timeout) as response:
                if urlparse(response.geturl()).hostname not in allowed_hosts:
                    raise TransportError("Final URL left the allowlist", outcome="blocked-redirect")
                return read_capped(response.status, response.headers, response, response.geturl(), max_bytes)
        except urllib.error.HTTPError as error:
            if error.code == 304:
                return Response(304, error.headers, None, url, None, 0)
            retry_after = _retry_after(error.headers.get("Retry-After") if error.headers else None)
            raise TransportError(
                "HTTP {}".format(error.code),
                outcome="http-{}".format(error.code),
                http_status=error.code,
                retry_after=retry_after,
                retryable=error.code in RETRYABLE,
            ) from error
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise TransportError(str(error), outcome="network-error", retryable=True) from error


def _retry_after(value):
    try:
        return max(0.0, min(float(value), 3600.0))
    except (TypeError, ValueError):
        return None


def read_capped(status, headers, stream, url, max_bytes):
    """Stream into a spooled file, hashing as we go; abort beyond max_bytes."""
    spool = tempfile.SpooledTemporaryFile(max_size=SPOOL)
    digest = hashlib.sha256()
    size = 0
    while True:
        chunk = stream.read(CHUNK)
        if not chunk:
            break
        size += len(chunk)
        if size > max_bytes:
            spool.close()
            raise TransportError("Response exceeded {} byte cap".format(max_bytes), outcome="too-large")
        digest.update(chunk)
        spool.write(chunk)
    spool.seek(0)
    return Response(status, headers, spool, url, digest.hexdigest(), size)
