"""Local cache of public, parsed GitHub blobs keyed by revision and parser."""
import hashlib
import json
import time
from dataclasses import asdict
from pathlib import Path

from .intake import Intake, reject
from .secrets import contains_private_secret, has_embedded_api_key_query


class DiscoveryCache:
    def __init__(self, root, plan):
        self.path = root / ".ovital-cache"
        self.plan = plan
        digest = hashlib.sha256()
        for file in sorted(Path(__file__).parent.glob("*.py")):
            digest.update(file.read_bytes())
        self.schema = digest.hexdigest()

    def parse(self, origin, revision, fetch, parse):
        from .discoverer import MapSource, is_safe_public_host

        def safe(s):
            return (not s.requires_key and is_safe_public_host(s.host)
                    and not contains_private_secret(json.dumps(asdict(s)))
                    and not has_embedded_api_key_query(s.full_ovital_url))

        start = time.perf_counter()
        with self.plan.lock:
            self.plan.counts["file_lookups"] += 1
        key = hashlib.sha256((self.schema + origin).encode()).hexdigest()
        path = self.path / (key + ".json")
        if revision and path.is_file():
            try:
                record = json.loads(path.read_text(encoding="utf8"))
                if record["revision"] == revision:
                    rows = [MapSource(**item) for item in record["sources"]]
                    if all(s.origin == origin and safe(s) for s in rows):
                        for reason, n in record["errors"].items():
                            for _ in range(n):
                                reject(reason)
                        with self.plan.lock:
                            self.plan.counts["file_hits"] += 1
                            baseline = record.get("cost_ms")
                            if isinstance(baseline, int) and baseline >= 0:
                                self.plan.counts["file_timed_hits"] += 1
                                self.plan.counts["file_saved_ms"] += max(
                                    0, baseline - round((time.perf_counter()-start)*1000))
                        return rows
            except (ValueError, TypeError, KeyError, OSError, AttributeError):
                pass
        with self.plan.lock:
            self.plan.counts["file_fetches"] += 1
        start = time.perf_counter()
        blob = fetch()
        audit = Intake()
        rows = audit.run(origin, parse, blob, propagate=True)
        for reason, count in audit.errors[origin].items():
            for _ in range(count):
                reject(reason)
        # The branch may have moved after fetching its tree.
        git_blob = b"blob %d\0" % len(blob) + blob
        if (revision and hashlib.sha1(git_blob, usedforsecurity=False).hexdigest() == revision
                and all(safe(s) for s in rows)):
            record = dict(revision=revision, sources=[asdict(s) for s in rows],
                          cost_ms=round((time.perf_counter()-start)*1000),
                          errors=audit.errors[origin])
            try:
                self.path.mkdir(exist_ok=True)
                tmp = path.with_suffix(".tmp")
                tmp.write_text(json.dumps(record), encoding="utf8")
                tmp.replace(path)
            except OSError:
                pass
        return rows
