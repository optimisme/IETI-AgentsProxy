#!/usr/bin/env python3
"""Grade an answers file written by collect.py.

usage: grade.py ANSWERS.json [--out GRADED.json]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FENCE = re.compile(r"```[ \t]*([A-Za-z0-9_+.-]*)[ \t]*\r?\n(.*?)```", re.S)


def load_cases(base=HERE):
    def rd(n):
        with open(os.path.join(base, n), encoding="utf-8") as f:
            return {c["id"]: c for c in json.load(f)}
    return {"coding": rd("problems.json"), "tools": rd("tools.json"), "format": rd("format.json")}


def extract_code(content):
    """Last fenced block (preferring python/bare fences); whole content if none."""
    content = content or ""
    blocks = FENCE.findall(content)
    if not blocks:
        return content
    py = [b for lang, b in blocks if lang.lower() in ("", "python", "py", "python3")]
    return (py or [b for _, b in blocks])[-1]


def grade_coding(rec, case):
    code = extract_code(rec.get("content"))
    if not code.strip():
        return False, "empty answer"
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "solution_test.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code + "\n\n\n# ---- tests ----\n" + case["tests"])
        try:
            p = subprocess.run([sys.executable, "-I", path], cwd=d, capture_output=True,
                               text=True, timeout=10)
        except subprocess.TimeoutExpired:
            return False, "timeout (10 s)"
        if p.returncode == 0:
            return True, "ok"
        tail = (p.stderr or "").strip().splitlines()[-3:]
        return False, "exit %d: %s" % (p.returncode, " | ".join(tail))[:300]


def _arg_ok(actual, exp):
    if isinstance(exp, dict) and "contains" in exp:
        return isinstance(actual, str) and exp["contains"].lower() in actual.lower()
    return actual == exp


def grade_tools(rec, case):
    exp = case["expect"]
    calls = rec.get("tool_calls") or []
    if exp["name"] is None:
        if calls:
            return False, "called %s but should answer directly" % (calls[0].get("function") or {}).get("name")
        if not (rec.get("content") or "").strip():
            return False, "empty content"
        return True, "ok"
    if not calls:
        return False, "no tool call"
    f = calls[0].get("function") or {}
    if f.get("name") != exp["name"]:
        return False, "called %r, expected %r" % (f.get("name"), exp["name"])
    raw = f.get("arguments")
    try:
        args = json.loads(raw) if isinstance(raw, str) else (raw or {})
    except ValueError:
        return False, "arguments not JSON: %r" % (raw,)
    if not isinstance(args, dict):
        return False, "arguments not an object"
    for k, v in exp["args"].items():
        if k not in args:
            return False, "missing arg %s" % k
        if not _arg_ok(args[k], v):
            return False, "arg %s=%r does not match %r" % (k, args[k], v)
    return True, "ok"


def grade_format(rec, case):
    text = (rec.get("content") or "").strip()
    m = re.match(r"^```[ \t]*(?:json)?[ \t]*\r?\n(.*?)\r?\n?```$", text, re.S | re.I)
    if m:
        text = m.group(1).strip()
    try:
        val = json.loads(text)
    except ValueError as e:
        return False, "not valid JSON: %s" % e
    return (val == case["expect"], "ok" if val == case["expect"] else "got %s" % json.dumps(val)[:200])


GRADERS = {"coding": grade_coding, "tools": grade_tools, "format": grade_format}


def grade_answers(answers, base=HERE):
    cases = load_cases(base)
    out = []
    for rec in answers["results"]:
        kind = rec["kind"]
        case = cases[kind].get(rec["case_id"])
        if case is None:
            continue
        if rec.get("error"):
            ok, detail = False, "request error: %s" % rec["error"][:200]
        else:
            ok, detail = GRADERS[kind](rec, case)
        out.append({"kind": kind, "case_id": rec["case_id"], "sample": rec.get("sample", 0),
                    "level": case.get("level", "-"), "passed": bool(ok), "detail": detail,
                    "elapsed": rec.get("elapsed"), "finish_reason": rec.get("finish_reason"),
                    "completion_tokens": (rec.get("usage") or {}).get("completion_tokens")})
    return out


def _mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return sum(xs) / len(xs) if xs else None


def summarize(graded):
    rows = []
    groups = {}
    for g in graded:
        groups.setdefault((g["kind"], "all"), []).append(g)
        if g["kind"] == "coding":
            groups.setdefault((g["kind"], g["level"]), []).append(g)
    order = {"coding": 0, "tools": 1, "format": 2}
    lv = {"all": 0, "easy": 1, "medium": 2, "hard": 3}
    for (kind, level) in sorted(groups, key=lambda k: (order[k[0]], lv.get(k[1], 9))):
        gs = groups[(kind, level)]
        p = sum(1 for g in gs if g["passed"])
        rows.append({"section": kind, "level": level, "passed": p, "total": len(gs),
                     "pct": 100.0 * p / len(gs), "mean_elapsed": _mean(g["elapsed"] for g in gs),
                     "mean_completion_tokens": _mean(g["completion_tokens"] for g in gs)})
    return rows


def print_summary(rows, graded):
    def f(x, fmt):
        return "-" if x is None else fmt % x
    print("%-8s %-7s %9s %7s %10s %12s" % ("section", "level", "passed", "pct", "mean_s", "mean_tokens"))
    for r in rows:
        print("%-8s %-7s %4d/%-4d %6.1f%% %10s %12s" % (
            r["section"], r["level"], r["passed"], r["total"], r["pct"],
            f(r["mean_elapsed"], "%.1f"), f(r["mean_completion_tokens"], "%.0f")))
    failed = ["%s:%s#%s" % (g["kind"], g["case_id"], g["sample"]) for g in graded if not g["passed"]]
    print("failed (%d): %s" % (len(failed), ", ".join(failed) if failed else "none"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("answers")
    ap.add_argument("--out")
    a = ap.parse_args()
    with open(a.answers, encoding="utf-8") as fh:
        answers = json.load(fh)
    graded = grade_answers(answers)
    rows = summarize(graded)
    print_summary(rows, graded)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump({"model": answers.get("model"), "summary": rows, "cases": graded}, fh, indent=1)


if __name__ == "__main__":
    main()
