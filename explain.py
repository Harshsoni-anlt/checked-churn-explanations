"""The local explainer (PROTOCOL.md §6-7, §9-11): Ollama on 127.0.0.1, one JSON line appended per call.

  pilot  MODEL [N]                      pipeline check on the pilot set (never the explained set), true tables
  run    MODEL CONDITION --until WHEN   CONDITION: true | flip | regen | stability. WHEN: HH:MM (the next such time)
                                        or YYYY-MM-DDTHH:MM. Needs AC. Resumes: calls already in the file are skipped.
"""
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))   # run with -I: own folder only, not the cwd
import check  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
PB = json.loads((HERE / "playbook.json").read_text())
CHECK_SHA = hashlib.sha256((HERE / "check.py").read_bytes()).hexdigest()[:12]
OLLAMA = "http://127.0.0.1:11434"
SCORER = "lgbm"
OPTIONS = {"num_ctx": 4096, "num_predict": 1024}       # the pilot's longest output was 547 tokens
TIMEOUT_S = 180
CONDITIONS = ("true", "flip", "regen", "stability")

SCHEMA = {
    "type": "object",
    "properties": {
        "risk_band": {"type": "string", "enum": ["high", "medium", "low"]},
        "drivers": {"type": "array", "minItems": 1, "maxItems": 3, "items": {
            "type": "object", "properties": {"feature": {"type": "string"}, "value": {"type": "number"},
                                             "effect": {"type": "string", "enum": list(check.EFFECTS)}},
            "required": ["feature", "value", "effect"]}},
        "if_changed": {"type": "array", "maxItems": 2, "items": {
            "type": "object", "properties": {"feature": {"type": "string"},
                                             "change": {"type": "string", "enum": list(check.CHANGES)}},
            "required": ["feature", "change"]}},
        "action": {"type": "string"},
        "explanation": {"type": "string"},
    },
    "required": ["risk_band", "drivers", "if_changed", "action", "explanation"],
}

SYSTEM = """You explain a churn model's prediction for one telecom customer to a retention agent.
Use only the facts in the table. Reply with JSON only.
- risk_band: the band given in the table.
- drivers: the table's features, rank 1 first. Copy each feature name, value and effect exactly.
- if_changed: up to 2 changes to the table's features that would lower this customer's risk ("higher" or "lower").
- action: one action id from the playbook: the action for the highest-ranked feature that raises risk, or "no_action" if none raises risk.
- explanation: 2 to 4 plain sentences for the agent about the drivers. Write feature names exactly as in the table.
  Use only numbers that appear in the table. No what-if sentences here: those go in if_changed."""


def user_message(tab):
    """The table, and the playbook for the table's own features only (no other feature name reaches the model)."""
    lines = [f"Predicted churn risk: {100 * tab['p']:.1f}% (band: {tab['band']})", "Top features by importance:"]
    lines += [f"{r['rank']}. {r['feature']} = {check.fmt(r['value'])}: {r['effect']} risk" for r in tab["top"]]
    acts = {r["feature"]: PB["by_feature"].get(r["feature"], PB["default"]) for r in tab["top"]}
    lines.append("Playbook for these features (feature: action id):")
    lines += [f"- {f}: {a}" for f, a in acts.items()]
    lines.append("- if none of them raises risk: no_action")
    lines.append("Action ids: " + "; ".join(f"{a} = {PB['actions'][a]}" for a in dict.fromkeys([*acts.values(), "no_action"])))
    return "\n".join(lines)


def _post(path, body=None, timeout=TIMEOUT_S):
    req = urllib.request.Request(OLLAMA + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def model_info(model):
    try:
        tags = _post("/api/tags")["models"]
    except Exception:                                      # Ollama restarting between conditions: one retry
        time.sleep(30)
        tags = _post("/api/tags")["models"]
    digest = next((m["digest"] for m in tags if m["name"] == model), None)
    if digest is None:
        raise SystemExit(f"{model} is not in `ollama list`; no pull here")
    return {"model": model, "digest": digest, "ollama": _post("/api/version")["version"]}


def call(model, tab, seed, temperature):
    """(raw text, wall seconds, tokens, error). One retry after 30 s; then the error is returned, not raised."""
    body = {"model": model, "stream": False, "think": False, "format": SCHEMA,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user_message(tab)}],
            "options": {"temperature": temperature, "seed": seed, **OPTIONS}}
    err = None
    for attempt in range(2):
        t0 = time.time()
        try:
            r = _post("/api/chat", body)
            return r["message"]["content"], round(time.time() - t0, 2), r.get("eval_count"), r.get("done_reason")
        except Exception as e:                             # URLError, timeout, HTTP error, bad JSON
            err = f"error {type(e).__name__}: {e}"[:300]
            if attempt == 0:
                time.sleep(30)
    return None, None, None, err


def on_ac():
    return "AC Power" in subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout


def other_job_running():
    """Any process matching the pgrep pattern in $PAUSE_IF_RUNNING (unset: never). The as-run version matched one
    other job's script name on the author's machine; see DIFFERENCES.md."""
    pat = os.environ.get("PAUSE_IF_RUNNING")
    return bool(pat) and subprocess.run(["pgrep", "-f", pat], capture_output=True).returncode == 0


def deadline(when):
    """An absolute stop: YYYY-MM-DDTHH:MM, or HH:MM meaning the next such time (so a window may cross midnight).
    run_all.sh always passes the full date, so a condition that starts late stops instead of rolling over."""
    now = datetime.now()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", when or ""):
        t = datetime.strptime(when, "%Y-%m-%dT%H:%M")
    elif re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", when or ""):
        t = datetime.combine(now.date(), datetime.strptime(when, "%H:%M").time())
        t += timedelta(days=1) if t <= now else timedelta(0)
    else:
        raise SystemExit("--until HH:MM or YYYY-MM-DDTHH:MM is required")
    if t <= now:
        raise SystemExit("the deadline has passed")
    print(f"deadline {t:%Y-%m-%d %H:%M}", flush=True)
    return t.timestamp()


def jobs(condition, rows):
    """(customer position, table shown, seed, temperature) for each call of a condition."""
    if condition in ("true", "pilot"):
        return [(i, tab, 0, 0.0) for i, _, tab in rows]
    if condition == "flip":
        return [(i, check.flipped(tab), 0, 0.0) for i, _, tab in rows]
    if condition == "regen":                               # the product's two regenerations, for every customer
        return [(i, tab, s, 0.7) for i, _, tab in rows for s in (101, 102)]
    if condition == "stability":                           # 10 churners and 10 non-churners (explained() order)
        return [(i, tab, s, 0.7) for i, _, tab in rows[:10] + rows[50:60] for s in range(1, 21)]
    raise SystemExit(f"unknown condition {condition}")


def record(info, condition, i, tab, x, ctx, seed, temp, raw, wall, n_tok, status):
    """status: Ollama's done_reason ("stop", or "length" when num_predict cut it) or "error ..." when the call failed.
    The stored verdict is for logging only: report.py re-checks every raw output with the committed checker."""
    err = status if raw is None else None
    try:
        fails = check.check(raw, tab, ctx, x, PB) if raw is not None else ["call_error"]
    except Exception as e:
        fails = [f"checker_error: {type(e).__name__}"]
    try:
        out = json.loads(raw) if raw is not None else None
    except ValueError:
        out = None
    return {**info, "scorer": SCORER, "condition": condition, "customer": i, "seed": seed, "temperature": temp,
            **OPTIONS, "think": False, "check_sha": CHECK_SHA, "wall_s": wall, "eval_count": n_tok, "error": err,
            "done_reason": None if raw is None else status,
            "at": datetime.now().isoformat(timespec="seconds"), "table_shown": tab, "raw": raw, "parsed": out,
            "fails": fails, "unsupported": bool(check.unsupported(fails))}


def done_keys(path):
    """Keys of successful calls already in the file; a partial last line is closed with a newline first."""
    if not path.exists() or path.stat().st_size == 0:
        return set()
    with path.open("rb+") as f:
        f.seek(-1, 2)
        if f.read(1) != b"\n":
            f.write(b"\n")
    keys = set()
    for line in path.open():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("raw") is not None:
            keys.add((r["digest"], r["customer"], r["seed"]))
    return keys


def main(argv):
    if len(argv) < 2 or argv[0] not in ("pilot", "run"):
        raise SystemExit(__doc__)
    mode, model = argv[0], argv[1]
    subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])   # keep the Mac awake while this process lives
    if mode == "pilot":
        condition, n = "pilot", int(argv[2]) if len(argv) > 2 else 25
        ctx, rows = check.customers(SCORER, pick=lambda y: check.pilot_set(y, n))
        stop, path = time.time() + 3600, HERE / "results" / "pilot_calls.jsonl"
    else:
        condition = argv[2] if len(argv) > 2 else None
        if condition not in CONDITIONS:
            raise SystemExit(f"CONDITION must be one of {CONDITIONS}")
        i = argv.index("--until") if "--until" in argv else -1
        stop = deadline(argv[i + 1] if 0 <= i < len(argv) - 1 else None)
        if not on_ac():
            raise SystemExit("not on AC power")
        ctx, rows = check.customers(SCORER)
        path = HERE / "results" / "calls" / f"{model.replace(':', '_').replace('/', '_')}__{condition}.jsonl"
    if other_job_running():
        raise SystemExit("a process matching $PAUSE_IF_RUNNING is running")
    info = model_info(model)
    path.parent.mkdir(parents=True, exist_ok=True)
    skip = done_keys(path)
    xs = {i: x for i, x, _ in rows}
    todo = [j for j in jobs(condition, rows) if (info["digest"], j[0], j[2]) not in skip]
    print(f"{model} {condition}: {len(todo)} calls to make, {len(skip)} already done", flush=True)
    done = errors = 0
    with path.open("a") as f:
        for i, tab, seed, temp in todo:
            if time.time() > stop or other_job_running() or (mode == "run" and not on_ac()):
                raise SystemExit(f"stopped after {done} calls (deadline, other job or AC)")
            raw, wall, n_tok, status = call(model, tab, seed, temp)
            f.write(json.dumps(record(info, condition, i, tab, xs[i], ctx, seed, temp, raw, wall, n_tok, status)) + "\n")
            f.flush()
            done += 1
            errors = errors + 1 if raw is None else 0
            if errors >= 5:
                raise SystemExit(f"stopped: 5 call errors in a row, last: {status}")
    print(f"{model} {condition}: {done} calls -> {path.relative_to(HERE)}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
