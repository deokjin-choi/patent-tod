"""1차 분석에 없는 CPC 특허를 500건씩 카드 → 사실 → 방법 C로 돈다.

결과는 05_data/agri/w1-w3-cpc/expand/ 에만 쓴다.
파일럿·W2 보완 결과와 W2 메커니즘 문서는 갱신하지 않는다.
모델·프롬프트·온도는 run_pilot_c_pipeline.py 와 같다.

대기열:
  conda run -n scenario-space python -u 04_src/weeding_card/run_expand_batches.py --build

500건씩 끝까지 (끊기면 같은 명령을 다시 실행):
  conda run -n scenario-space python -u 04_src/weeding_card/run_expand_batches.py

미국 특허만:
  conda run -n scenario-space python -u 04_src/weeding_card/run_expand_batches.py --jurisdiction US
"""

from __future__ import annotations

import argparse
import atexit
import csv
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

import run_pilot_c_pipeline as pipe

CPC_CSV = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc.csv")
BASE = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc")
PILOT_CARDS = BASE / "pilot_sample" / "card_v5" / "gemma4_31b-it-q4_K_M"
ENRICH_CARDS = BASE / "w2_enrichment" / "card_v5" / "gemma4_31b-it-q4_K_M"
EXPAND = BASE / "expand"
QUEUE = EXPAND / "queue.csv"
ATTEMPTS = EXPAND / "attempt_counts.json"
HELD = EXPAND / "held.csv"
BATCH_LOG = EXPAND / "batch_log.txt"
MAP_CSV = EXPAND / "expand_c_map.csv"
SUMMARY = EXPAND / "expand_c_summary.txt"
LOCK = EXPAND / "runner.lock"
PIPELINE = Path(__file__).resolve().parent / "run_pilot_c_pipeline.py"
KST = timezone(timedelta(hours=9))
BATCH_SIZE = 500
MAX_ATTEMPTS = 2
TERMINAL_CARD = ("not_found", "no_text")
MAP_FIELDS = [
    "google_id",
    "stratum",
    "jurisdiction",
    "reuse_pipeline",
    "W1_relation",
    "W1_object",
    "W1_action",
    "W1_outcome",
    "W1_claim",
    "W2_relation",
    "W2_object",
    "W2_action",
    "W2_outcome",
    "W2_claim",
    "W3_relation",
    "W3_object",
    "W3_action",
    "W3_outcome",
    "W3_claim",
]


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    EXPAND.mkdir(parents=True, exist_ok=True)
    with BATCH_LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def google_id(display_key: str) -> str:
    return "".join(str(display_key).split()).replace("/", "")


def card_ids(folder: Path) -> set[str]:
    if not folder.exists():
        return set()
    return {p.stem for p in folder.glob("*.json")}


def build_queue(rebuild: bool) -> None:
    if QUEUE.exists() and not rebuild:
        stamp(f"대기열 유지 {QUEUE}")
        return
    excluded = card_ids(PILOT_CARDS) | card_ids(ENRICH_CARDS)
    df = pd.read_csv(
        CPC_CSV,
        usecols=["Display Key", "Lens ID", "Jurisdiction"],
        low_memory=False,
    )
    df["google_id"] = df["Display Key"].map(google_id)
    before = len(df)
    df = df.drop_duplicates("google_id")
    df = df[~df["google_id"].isin(excluded)].copy()
    df = df.sort_values("google_id").reset_index(drop=True)
    df.insert(0, "queue_ord", df.index)
    df["stratum"] = "expand"
    df["reuse_card"] = False
    df["reuse_facts"] = False
    df["reuse_method_c"] = False
    df["reuse_pipeline"] = False
    EXPAND.mkdir(parents=True, exist_ok=True)
    cols = [
        "queue_ord",
        "google_id",
        "Display Key",
        "Lens ID",
        "Jurisdiction",
        "stratum",
        "reuse_card",
        "reuse_facts",
        "reuse_method_c",
        "reuse_pipeline",
    ]
    df[cols].to_csv(QUEUE, index=False)
    meta = {
        "built": now().isoformat(timespec="seconds"),
        "corpus_rows": before,
        "excluded_already_carded": len(excluded),
        "queue": int(len(df)),
        "batch_size": BATCH_SIZE,
        "root": str(EXPAND),
        "model": pipe.MODEL,
        "note": "1차 파일럿·W2 보완 결과와 논문 표에는 합치지 않는다.",
    }
    (EXPAND / "queue_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    stamp(
        f"대기열 {len(df)}건 제외 {len(excluded)}건 "
        f"(코퍼스 {before}행, 중복 제거 후) → {QUEUE}"
    )


def load_attempts() -> dict[str, int]:
    if not ATTEMPTS.exists():
        return {}
    data = json.loads(ATTEMPTS.read_text(encoding="utf-8"))
    return {str(k): int(v) for k, v in data.items()}


def save_attempts(attempts: dict[str, int]) -> None:
    ATTEMPTS.write_text(json.dumps(attempts, ensure_ascii=False, indent=1), encoding="utf-8")


def read_status(path: Path) -> str | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("status")
    except json.JSONDecodeError:
        return "bad_json"


def card_terminal(gid: str) -> bool:
    return read_status(pipe_cards() / f"{gid}.json") in TERMINAL_CARD


def pipe_cards() -> Path:
    return EXPAND / "card_v5" / "gemma4_31b-it-q4_K_M"


def pipe_facts() -> Path:
    return EXPAND / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"


def pipe_c() -> Path:
    return EXPAND / "fulfillment_c" / "gemma4_31b-it-q4_K_M"


def c_ok(gid: str) -> bool:
    return pipe.c_done(pipe_c() / f"{gid}.json")


def load_settled_ids(attempts: dict[str, int]) -> set[str]:
    done: set[str] = set()
    c_dir = pipe_c()
    if c_dir.exists():
        for path in c_dir.glob("*.json"):
            if pipe.c_done(path):
                done.add(path.stem)
    card_dir = pipe_cards()
    if card_dir.exists():
        for path in card_dir.glob("*.json"):
            if path.stem in done:
                continue
            if read_status(path) in TERMINAL_CARD:
                done.add(path.stem)
    for gid, n in attempts.items():
        if n >= MAX_ATTEMPTS:
            done.add(gid)
    return done


def ollama_ready() -> bool:
    try:
        r = requests.get(pipe.OLLAMA_URL.replace("/api/chat", "/api/tags"), timeout=15)
        r.raise_for_status()
        names = [m.get("name", "") for m in r.json().get("models", [])]
    except requests.RequestException as exc:
        stamp(f"ollama 확인 실패 {exc}")
        return False
    ready = any(n == pipe.MODEL or n.startswith(pipe.MODEL) for n in names)
    if not ready:
        stamp(f"ollama에 모델 없음 {pipe.MODEL} 있는 모델 {names}")
    return ready


def wait_ollama(tries: int, pause_s: int) -> bool:
    for i in range(1, tries + 1):
        if ollama_ready():
            return True
        if i < tries:
            stamp(f"ollama 대기 {i}/{tries}")
            time.sleep(pause_s)
    return False


def acquire_lock() -> None:
    EXPAND.mkdir(parents=True, exist_ok=True)
    if LOCK.exists():
        raw = LOCK.read_text(encoding="utf-8").strip()
        try:
            pid = int(raw)
        except ValueError:
            pid = None
        if pid and pid_alive(pid):
            raise SystemExit(f"이미 실행 중 pid={pid} ({LOCK})")
    LOCK.write_text(str(os.getpid()), encoding="utf-8")

    def release() -> None:
        if LOCK.exists() and LOCK.read_text(encoding="utf-8").strip() == str(os.getpid()):
            LOCK.unlink()

    atexit.register(release)


def pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def take_batch(
    queue: pd.DataFrame, done: set[str], size: int, jurisdiction: str | None = None
) -> pd.DataFrame:
    pending = queue.loc[~queue["google_id"].isin(done)]
    if jurisdiction:
        pending = pending.loc[pending["Jurisdiction"] == jurisdiction]
    chosen = pending["google_id"].head(size)
    return queue[queue["google_id"].isin(set(chosen))].sort_values("queue_ord")


def append_held(rows: list[dict]) -> None:
    if not rows:
        return
    new = not HELD.exists()
    with HELD.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["google_id", "attempts", "card_status", "facts_status", "c_status"]
        )
        if new:
            writer.writeheader()
        writer.writerows(rows)


def mapped_ids() -> set[str]:
    if not MAP_CSV.exists():
        return set()
    with MAP_CSV.open(encoding="utf-8", newline="") as f:
        return {row["google_id"] for row in csv.DictReader(f)}


def append_map(gids: list[str], queue: pd.DataFrame) -> int:
    by_id = queue.set_index("google_id")
    have = mapped_ids()
    rows = []
    for gid in gids:
        if gid in have or not c_ok(gid):
            continue
        doc = json.loads((pipe_c() / f"{gid}.json").read_text(encoding="utf-8"))
        meta = by_id.loc[gid]
        flat = {
            "google_id": gid,
            "stratum": meta["stratum"],
            "jurisdiction": meta["Jurisdiction"],
            "reuse_pipeline": False,
        }
        for task in ("W1", "W2", "W3"):
            rel = doc["relations"][task]
            flat[f"{task}_relation"] = rel["relation"]
            flat[f"{task}_object"] = rel.get("object_match")
            flat[f"{task}_action"] = rel.get("action_match")
            flat[f"{task}_outcome"] = rel.get("outcome_match")
            flat[f"{task}_claim"] = rel.get("claim_match")
        rows.append(flat)
    if not rows:
        return 0
    new = not MAP_CSV.exists()
    with MAP_CSV.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=MAP_FIELDS)
        if new:
            writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def write_summary(queue_n: int, pending: int, attempts: dict[str, int]) -> None:
    counts = {task: {name: 0 for name in pipe.RELATIONS} for task in pipe.TASKS}
    ok_n = 0
    if MAP_CSV.exists():
        with MAP_CSV.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                ok_n += 1
                for task in pipe.TASKS:
                    rel = row.get(f"{task}_relation") or ""
                    if rel in counts[task]:
                        counts[task][rel] += 1
    lines = [
        f"expand_c_ok={ok_n}",
        f"queue={queue_n}",
        f"pending={pending}",
        f"held_attempts={sum(1 for v in attempts.values() if v >= MAX_ATTEMPTS)}",
        "이 집계는 expand/ 전용이다. 1차 3,797건 표에 합치지 않는다.",
    ]
    for task in pipe.TASKS:
        bits = [f"{name} {counts[task][name]}" for name in pipe.RELATIONS]
        lines.append(f"{task}: " + " | ".join(bits))
    SUMMARY.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_one(batch: pd.DataFrame, batch_csv: Path) -> int:
    batch.to_csv(batch_csv, index=False)
    cmd = [
        sys.executable,
        "-u",
        str(PIPELINE),
        "--stage",
        "all",
        "--sample-csv",
        str(batch_csv),
        "--root",
        str(EXPAND),
    ]
    proc = subprocess.run(cmd, check=False)
    return proc.returncode


def run_forever(batch_size: int, jurisdiction: str | None = None) -> int:
    acquire_lock()
    if not wait_ollama(tries=3, pause_s=10):
        stamp("EXPAND stop ollama_down")
        return 2
    queue = pd.read_csv(
        QUEUE,
        dtype={"google_id": str, "Display Key": str, "Lens ID": str, "Jurisdiction": str},
        low_memory=False,
    )
    attempts = load_attempts()
    done = load_settled_ids(attempts)
    backfilled = append_map([gid for gid in done if c_ok(gid)], queue)
    if backfilled:
        stamp(f"지도에 빠져 있던 방법 C {backfilled}건을 보강")
    n_queue = len(queue)
    if jurisdiction:
        n_scope = int((queue["Jurisdiction"] == jurisdiction).sum())
        stamp(f"EXPAND jurisdiction={jurisdiction} queue_in_scope={n_scope}")
    else:
        n_scope = n_queue
    while True:
        batch = take_batch(queue, done, batch_size, jurisdiction)
        if batch.empty:
            stamp(f"EXPAND done queue={n_queue} jurisdiction={jurisdiction or 'ALL'}")
            write_summary(n_queue, 0, attempts)
            return 0
        gids = [str(g) for g in batch["google_id"]]
        pending_mask = ~queue["google_id"].isin(done)
        if jurisdiction:
            pending_mask = pending_mask & (queue["Jurisdiction"] == jurisdiction)
        pending_before = int(pending_mask.sum())
        stamp(
            f"EXPAND batch start n={len(gids)} pending={pending_before} "
            f"first={gids[0]} last={gids[-1]}"
        )
        code = run_one(batch, EXPAND / "current_batch.csv")
        newly = [gid for gid in gids if c_ok(gid) or card_terminal(gid)]
        if code != 0 or len(newly) < len(gids) * 0.5:
            stamp(
                f"EXPAND stop yield={len(newly)}/{len(gids)} exit={code} "
                "시도 횟수는 올리지 않음. 같은 명령으로 다시 시작한다."
            )
            return 3
        held_rows = []
        for gid in gids:
            if gid in newly:
                done.add(gid)
                continue
            attempts[gid] = attempts.get(gid, 0) + 1
            if attempts[gid] >= MAX_ATTEMPTS:
                done.add(gid)
                held_rows.append(
                    {
                        "google_id": gid,
                        "attempts": attempts[gid],
                        "card_status": read_status(pipe_cards() / f"{gid}.json"),
                        "facts_status": read_status(pipe_facts() / f"{gid}.json"),
                        "c_status": read_status(pipe_c() / f"{gid}.json"),
                    }
                )
        save_attempts(attempts)
        append_held(held_rows)
        added = append_map(gids, queue)
        pending_mask = ~queue["google_id"].isin(done)
        if jurisdiction:
            pending_mask = pending_mask & (queue["Jurisdiction"] == jurisdiction)
        pending_after = int(pending_mask.sum())
        write_summary(n_queue, pending_after, attempts)
        stamp(
            f"EXPAND batch done c_new={added} settled={len(newly)} "
            f"held_new={len(held_rows)} pending={pending_after}"
        )
        if not wait_ollama(tries=5, pause_s=60):
            stamp("EXPAND stop ollama_down")
            return 2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true", help="대기열만 만들고 끝낸다")
    parser.add_argument("--rebuild", action="store_true", help="대기열을 다시 만든다")
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    parser.add_argument(
        "--jurisdiction",
        default=None,
        help="이 관할만 추론한다. 예: US. 없으면 대기열 순서대로 전부.",
    )
    args = parser.parse_args()
    if args.build or args.rebuild:
        build_queue(rebuild=args.rebuild)
        return
    if not QUEUE.exists():
        build_queue(rebuild=False)
    jurisdiction = args.jurisdiction.upper() if args.jurisdiction else None
    raise SystemExit(run_forever(args.batch_size, jurisdiction))


if __name__ == "__main__":
    main()
