#!/usr/bin/env python3
"""Fetch only registered public source pages and write immutable HTML snapshots.

This script intentionally avoids search-engine crawling, login pages, and binary
course/question-bank downloads. It is a research helper, not a general scraper.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
import urllib.robotparser

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCES = ROOT / "data" / "sources.json"
DEFAULT_OUTPUT = ROOT / "data" / "snapshots"
USER_AGENT = "sydw-agent-source-crawler/0.1 (+local research; contact project maintainer)"
MAX_BYTES = 2_000_000


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_sources(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload.get("sources", [])


def allowed_by_robots(url: str, user_agent: str, timeout: float) -> tuple[bool, str, str]:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    parser = urllib.robotparser.RobotFileParser()
    parser.set_url(robots_url)
    try:
        with urlopen(Request(robots_url, headers={"User-Agent": user_agent}), timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
        parser.parse(body.splitlines())
        return parser.can_fetch(user_agent, url), robots_url, "checked"
    except HTTPError as exc:
        if exc.code in (401, 403):
            return False, robots_url, f"http_{exc.code}"
        if exc.code == 404:
            return True, robots_url, "not_found"
        return False, robots_url, f"http_{exc.code}"
    except (URLError, TimeoutError, OSError):
        return False, robots_url, "unavailable"


def fetch(url: str, user_agent: str, timeout: float) -> tuple[int, str, bytes]:
    request = Request(url, headers={"User-Agent": user_agent, "Accept": "text/html,text/plain;q=0.9,*/*;q=0.1"})
    with urlopen(request, timeout=timeout) as response:
        content_type = response.headers.get("Content-Type", "")
        status = getattr(response, "status", 200)
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise RuntimeError(f"response exceeds {MAX_BYTES} bytes")
    return status, content_type, body


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    sources = [s for s in load_sources(args.sources) if s.get("crawl_allowed")]
    if args.limit:
        sources = sources[: args.limit]
    if args.dry_run:
        for source in sources:
            source_id = source["id"]
            url = source.get("snapshot_url") or source["url"]
            print(f"DRY-RUN {source_id} {url}")
        return 0

    args.output.mkdir(parents=True, exist_ok=True)
    index_path = args.output / "index.json"
    errors_path = args.output / "errors.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {"snapshots": []}
    errors: list[dict] = []
    records = index.setdefault("snapshots", [])

    for number, source in enumerate(sources):
        source_id = source["id"]
        url = source.get("snapshot_url") or source["url"]
        allowed, robots_url, robots_status = allowed_by_robots(url, USER_AGENT, args.timeout)
        if not allowed:
            errors.append({"source_id": source_id, "url": url, "error": "robots_unavailable_or_disallow", "robots_url": robots_url, "robots_status": robots_status, "checked_at": now_iso()})
            continue
        try:
            status, content_type, body = fetch(url, USER_AGENT, args.timeout)
            if status < 200 or status >= 300:
                raise RuntimeError(f"HTTP status {status}")
            if "application/pdf" in content_type.lower() or url.lower().endswith(".pdf"):
                errors.append({"source_id": source_id, "url": url, "error": "binary_pdf_not_snapshotted", "checked_at": now_iso()})
                continue
            if not any(kind in content_type.lower() for kind in ("text/html", "text/plain", "application/xhtml")):
                errors.append({"source_id": source_id, "url": url, "error": f"unsupported_content_type: {content_type}", "checked_at": now_iso()})
                continue
            digest = hashlib.sha256(body).hexdigest()
            suffix = ".html" if "html" in content_type.lower() else ".txt"
            target = args.output / f"{source_id}-{digest[:16]}{suffix}"
            if not target.exists():
                target.write_bytes(body)
            record = {
                "source_id": source_id,
                "url": url,
                "fetched_at": now_iso(),
                "status": status,
                "content_type": content_type,
                "sha256": digest,
                "path": str(target.relative_to(ROOT)),
            }
            records[:] = [item for item in records if item.get("source_id") != source_id]
            records.append(record)
            print(f"SAVED {source_id} {target.relative_to(ROOT)}")
        except (HTTPError, URLError, TimeoutError, OSError, RuntimeError) as exc:
            errors.append({"source_id": source_id, "url": url, "error": f"{type(exc).__name__}: {exc}", "checked_at": now_iso()})
            print(f"ERROR {source_id}: {exc}")
        if number + 1 < len(sources):
            time.sleep(max(0.0, args.delay))

    index["updated_at"] = now_iso()
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    errors_path.write_text(json.dumps({"updated_at": now_iso(), "errors": errors}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
