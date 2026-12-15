"""w1-w3-cpc.csv의 특허 원문을 Google Patents 영어 페이지에서 받는다.

기존 수집과 같은 방식이다. 요청은 한 번에 하나, 간격은 1초 이상이다.
429·5xx는 30초부터 배로 기다렸다가 다시 시도한다.
이미 받은 JSON과, 제초 상세 집합에서 받아 둔 같은 공개번호는 건너뛴다.
중간에 멈춰도 다시 실행하면 이어서 받는다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/fetch_w1w3_cpc_fulltext.py
"""

from __future__ import annotations

import csv
import json
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fv_harvest_mapping"))

from config import BACKOFF_BASE_SEC, MAX_RETRIES, REQUEST_INTERVAL_SEC, REQUEST_TIMEOUT_SEC, USER_AGENT
from gp_parse import parse_patent_html

CSV = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc.csv")
OUT = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc")
FULLTEXT = OUT / "fulltext"
LOG = OUT / "fetch_log.csv"
PROGRESS = OUT / "progress.txt"
OLD_FULLTEXT = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily/fulltext")
URL = "https://patents.google.com/patent/{gid}/en"
KST = timezone(timedelta(hours=9))
LOG_FIELDS = ["google_id", "lens_id", "status", "http_code", "n_claims", "n_paras", "source", "fetched_at"]


def google_id(display_key: str) -> str:
    return "".join(str(display_key).split()).replace("/", "")


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with PROGRESS.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


class Throttle:
    def __init__(self, interval: float) -> None:
        self.interval = interval
        self.last = 0.0

    def wait(self) -> None:
        gap = time.monotonic() - self.last
        if gap < self.interval:
            time.sleep(self.interval - gap)
        self.last = time.monotonic()


def fetch_one(session: requests.Session, throttle: Throttle, gid: str) -> tuple[str, int, str]:
    for attempt in range(MAX_RETRIES + 1):
        throttle.wait()
        try:
            r = session.get(URL.format(gid=gid), timeout=REQUEST_TIMEOUT_SEC)
            code, html = r.status_code, r.content.decode("utf-8", errors="replace")
        except requests.RequestException as exc:
            code, html = -1, str(exc)
        if code == 200 and "itemprop" in html:
            return "ok", code, html
        if code == 404:
            return "not_found", code, ""
        if attempt < MAX_RETRIES:
            wait = BACKOFF_BASE_SEC * (2 ** attempt)
            stamp(f"{gid} HTTP {code}, {wait:.0f}초 뒤 다시 시도 ({attempt + 1}/{MAX_RETRIES})")
            time.sleep(wait)
    return "failed", code, ""


def append_log(row: dict) -> None:
    new = not LOG.exists()
    with LOG.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def save_doc(gid: str, row: dict, doc: dict, source: str) -> tuple[int, int]:
    doc.update({
        "google_id": gid,
        "display_key": row["Display Key"],
        "lens_id": row["Lens ID"],
        "url": URL.format(gid=gid),
        "fetched_at": now().isoformat(timespec="seconds"),
        "source": source,
    })
    n_claims = len(doc.get("claims") or [])
    n_paras = sum(b.get("type") == "para" for b in doc.get("description") or [])
    (FULLTEXT / f"{gid}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    return n_claims, n_paras


def main() -> None:
    FULLTEXT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV, usecols=["Display Key", "Lens ID", "Jurisdiction", "Title"], low_memory=False)
    rows = df.to_dict("records")
    n = len(rows)
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})
    throttle = Throttle(REQUEST_INTERVAL_SEC)

    stamp(f"시작 {n}건 영어 원문 Google Patents /en 간격 {REQUEST_INTERVAL_SEC:.0f}초")
    done = skipped = reused = failed = 0
    t0 = time.time()

    for i, row in enumerate(rows, 1):
        gid = google_id(row["Display Key"])
        out = FULLTEXT / f"{gid}.json"
        if out.exists():
            skipped += 1
            if i % 500 == 0:
                stamp(f"[{i}/{n}] 이미 있음 {skipped} 재사용 {reused} 받음 {done} 실패 {failed}")
            continue

        old = OLD_FULLTEXT / f"{gid}.json"
        if old.exists():
            shutil.copy2(old, out)
            reused += 1
            append_log({
                "google_id": gid, "lens_id": row["Lens ID"], "status": "reused",
                "http_code": "", "n_claims": "", "n_paras": "", "source": "detail_fulltext",
                "fetched_at": now().isoformat(timespec="seconds"),
            })
            continue

        status, code, html = fetch_one(session, throttle, gid)
        n_claims = n_paras = 0
        if status == "ok":
            try:
                doc = parse_patent_html(html)
            except Exception as exc:
                status = "parse_error"
                stamp(f"{gid} 파싱 실패 {exc!r}")
            else:
                n_claims, n_paras = save_doc(gid, row, doc, "google_patents_en")
                if n_claims == 0 or n_paras == 0:
                    status = "ok_partial"
                done += 1
        if status != "ok" and status != "ok_partial":
            failed += 1
            (FULLTEXT / f"{gid}.json").write_text(json.dumps({
                "google_id": gid,
                "display_key": row["Display Key"],
                "lens_id": row["Lens ID"],
                "status": status,
                "http_code": code,
                "url": URL.format(gid=gid),
                "fetched_at": now().isoformat(timespec="seconds"),
            }, ensure_ascii=False, indent=1), encoding="utf-8")

        append_log({
            "google_id": gid, "lens_id": row["Lens ID"], "status": status,
            "http_code": code, "n_claims": n_claims, "n_paras": n_paras,
            "source": "google_patents_en", "fetched_at": now().isoformat(timespec="seconds"),
        })
        if i % 50 == 0 or status != "ok":
            elapsed = time.time() - t0
            rate = (done + failed) / max(elapsed, 1)
            remain = n - i
            eta = now() + timedelta(seconds=remain / rate) if rate else now()
            stamp(
                f"[{i}/{n}] {gid} {status} 청구항 {n_claims} 문단 {n_paras} | "
                f"받음 {done} 재사용 {reused} 건너뜀 {skipped} 실패 {failed} | "
                f"예상 종료 {eta.strftime('%m-%d %H:%M')}"
            )

    stamp(f"끝 받음 {done} 재사용 {reused} 건너뜀 {skipped} 실패 {failed}")


if __name__ == "__main__":
    main()
