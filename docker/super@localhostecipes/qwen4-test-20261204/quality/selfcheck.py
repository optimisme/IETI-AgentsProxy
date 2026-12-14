#!/usr/bin/env python3
"""Self-check: references and ideal answers must score 100%, wrong answers must score 0%."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grade  # noqa: E402


def rec(kind, cid, content=None, tool_calls=None):
    return {"kind": kind, "case_id": cid, "sample": 0, "content": content, "reasoning_len": 0,
            "tool_calls": tool_calls, "finish_reason": "stop",
            "usage": {"completion_tokens": 10}, "elapsed": 1.0, "error": None}


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def ideal_call(expect):
    args = {k: (v["contains"] if isinstance(v, dict) else v) for k, v in expect["args"].items()}
    return [{"id": "c1", "type": "function", "function": {"name": expect["name"], "arguments": json.dumps(args)}}]


def main():
    problems, tools, fmts = load("problems.json"), load("tools.json"), load("format.json")
    assert len(problems) == 40 and len(tools) == 10 and len(fmts) == 8
    lv = {}
    for p in problems:
        lv[p["level"]] = lv.get(p["level"], 0) + 1
        assert p["tests"].count("assert ") >= 6, p["id"]
    assert lv == {"easy": 10, "medium": 18, "hard": 12}, lv

    good = []
    for p in problems:
        good.append(rec("coding", p["id"], "Here you go:\n```python\n" + p["reference"] + "```\n"))
    for t in tools:
        if t["expect"]["name"] is None:
            good.append(rec("tools", t["id"], "A list is mutable, a tuple is not."))
        else:
            good.append(rec("tools", t["id"], None, ideal_call(t["expect"])))
    for i, f in enumerate(fmts):
        body = json.dumps(f["expect"])
        good.append(rec("format", f["id"], ("```json\n" + body + "\n```") if i % 2 else body))
    graded = grade.grade_answers({"results": good})
    print("== ideal answers ==")
    grade.print_summary(grade.summarize(graded), graded)
    bad = [g for g in graded if not g["passed"]]
    for g in bad:
        print("FAIL", g["kind"], g["case_id"], g["detail"])
    assert not bad, "ideal answers must all pass"

    wrong = []
    for p in problems:
        wrong.append(rec("coding", p["id"], "```python\ndef %s(*a, **k):\n    return None\n```" % p["entry"]))
    wrong.append(rec("coding", "e01", "no code here at all"))
    for t in tools:
        if t["expect"]["name"] is None:
            wrong.append(rec("tools", t["id"], "", ideal_call({"name": "read_file", "args": {"path": "x"}})))
        else:
            wrong.append(rec("tools", t["id"], None,
                             [{"id": "c1", "type": "function",
                               "function": {"name": "nonexistent_tool", "arguments": "{}"}}]))
    for f in fmts:
        wrong.append(rec("format", f["id"], "Sure! Here is the answer: {}"))
    graded = grade.grade_answers({"results": wrong})
    print("== wrong answers ==")
    grade.print_summary(grade.summarize(graded), graded)
    assert all(not g["passed"] for g in graded), "wrong answers must all fail"

    # a few finer checks of the graders
    t = {x["id"]: x for x in tools}
    r = rec("tools", "t05", None, [{"id": "c", "type": "function", "function": {"name": "search", "arguments": "{\"query\": \"sqlite wal mode\"}"}}])
    assert grade.grade_tools(r, t["t05"])[0], "contains is case-insensitive"
    r = rec("tools", "t08", None, [{"id": "c", "type": "function", "function": {"name": "get_weather", "arguments": "{\"city\": \"Paris\", \"unit\": \"fahrenheit\"}"}}])
    assert not grade.grade_tools(r, t["t08"])[0], "exact arg must match"
    assert grade.grade_format(rec("format", "f07", "```\n{\"year\": 2024, \"month\": 3, \"day\": 5}\n```"),
                              {x["id"]: x for x in fmts}["f07"])[0]
    print("selfcheck OK")


if __name__ == "__main__":
    main()
