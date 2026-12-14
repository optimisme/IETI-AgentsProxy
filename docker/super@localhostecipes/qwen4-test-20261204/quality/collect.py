#!/usr/bin/env python3
"""Collect answers from an OpenAI-compatible chat server for the quality cases.

usage: collect.py --url URL --out FILE.json [--samples N] [--workers 4]
                  [--max-tokens 6000] [--only coding|tools|format]

Server defaults are used on purpose: no temperature, no top_p, no chat_template_kwargs.
"""
import argparse
import json
import os
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT = 900


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def http_json(method, url, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def request_once(url, payload):
    """POST once; retry one time on a network error. Returns (json, error_text)."""
    last = None
    for attempt in (1, 2):
        try:
            return http_json("POST", url, payload), None
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:2000]
            except Exception:
                pass
            return None, "HTTP %s: %s" % (e.code, body)
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as e:
            last = "network error: %r" % (e,)
        except ValueError as e:
            return None, "bad JSON in response: %r" % (e,)
    return None, last


def run_case(base, model, max_tokens, kind, case, sample):
    if kind == "coding":
        messages = [{"role": "user", "content": case["prompt"]}]
    elif kind == "format":
        messages = [{"role": "user", "content": case["prompt"]}]
    else:
        messages = case["messages"]
    payload = {"model": model, "messages": messages, "max_tokens": max_tokens, "stream": False}
    if kind == "tools":
        payload["tools"] = case["tools"]
    rec = {"kind": kind, "case_id": case["id"], "sample": sample, "content": None,
           "reasoning_len": 0, "tool_calls": None, "finish_reason": None,
           "usage": None, "elapsed": None, "error": None}
    t0 = time.time()
    resp, err = request_once(base + "/v1/chat/completions", payload)
    rec["elapsed"] = round(time.time() - t0, 2)
    if err:
        rec["error"] = err
        return rec
    try:
        choice = resp["choices"][0]
        msg = choice.get("message") or {}
        rec["content"] = msg.get("content")
        rec["reasoning_len"] = len(msg.get("reasoning_content") or msg.get("reasoning") or "")
        rec["tool_calls"] = msg.get("tool_calls")
        rec["finish_reason"] = choice.get("finish_reason")
        rec["usage"] = resp.get("usage")
    except (KeyError, IndexError, TypeError, AttributeError) as e:
        rec["error"] = "unexpected response shape: %r: %s" % (e, json.dumps(resp)[:500])
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-tokens", type=int, default=6000)
    ap.add_argument("--only", choices=["coding", "tools", "format"])
    a = ap.parse_args()
    base = a.url.rstrip("/")

    models = http_json("GET", base + "/v1/models")
    model = models["data"][0]["id"]
    print("model: %s" % model, flush=True)

    jobs = []
    sections = [("coding", "problems.json"), ("tools", "tools.json"), ("format", "format.json")]
    for kind, fname in sections:
        if a.only and a.only != kind:
            continue
        for case in load(fname):
            for s in range(a.samples):
                jobs.append((kind, case, s))

    results = []
    lock = threading.Lock()
    started = time.time()
    with ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
        futs = {ex.submit(run_case, base, model, a.max_tokens, k, c, s): (k, c["id"], s) for k, c, s in jobs}
        for n, fut in enumerate(as_completed(futs), 1):
            try:
                rec = fut.result()
            except Exception as e:  # never lose the whole run for one case
                k, cid, s = futs[fut]
                rec = {"kind": k, "case_id": cid, "sample": s, "content": None, "reasoning_len": 0,
                       "tool_calls": None, "finish_reason": None, "usage": None, "elapsed": None,
                       "error": "internal error: %r" % (e,)}
            with lock:
                results.append(rec)
            ct = (rec.get("usage") or {}).get("completion_tokens")
            print("[%d/%d] %s %s#%d %ss finish=%s completion_tokens=%s%s" % (
                n, len(jobs), rec["kind"], rec["case_id"], rec["sample"], rec["elapsed"],
                rec["finish_reason"], ct, (" ERROR " + rec["error"][:120]) if rec["error"] else ""), flush=True)

    results.sort(key=lambda r: (r["kind"], r["case_id"], r["sample"]))
    out = {"url": base, "model": model, "max_tokens": a.max_tokens, "samples": a.samples,
           "wall_seconds": round(time.time() - started, 1), "results": results}
    tmp = a.out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    os.replace(tmp, a.out)
    errs = sum(1 for r in results if r["error"])
    print("wrote %s (%d results, %d with errors)" % (a.out, len(results), errs))


if __name__ == "__main__":
    sys.exit(main())
