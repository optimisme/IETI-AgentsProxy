"""Memory growth under conversations of varying length (TensorFold issue 8984). Standard library only.
usage: growth.py URL CONTAINER OUT.json [REQUESTS] [WORKERS]
Conversations grow by random steps up to about 68k tokens and then start again, with varying max_tokens. The request
sequence depends only on the seed. If free memory drops under FLOOR_GIB the container is stopped, so the host survives."""
import json, os, random, subprocess, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

url, container, out = sys.argv[1:4]
total = int(sys.argv[4]) if len(sys.argv) > 4 else 320
workers = int(sys.argv[5]) if len(sys.argv) > 5 else 6
floor = float(os.environ.get("FLOOR_GIB", "8"))
words = "river stone copper lantern meadow signal harbor winter orbit canvas timber valley engine pocket silver garden".split()
samples, rows, tripped, start, lock = [], [], threading.Event(), time.time(), threading.Lock()


def free_gib():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable"):
            return int(line.split()[1]) / 1048576


def active_gib():
    try:
        return json.load(urllib.request.urlopen(url + "/health", timeout=5))["memory"]["active"] / 2**30
    except Exception:
        return None


def watch():
    last = 0
    while not done.is_set():
        f = free_gib()
        if f < floor and not tripped.is_set():
            tripped.set()
            print(f"FLOOR: {f:.1f} GiB free, stopping {container}", flush=True)
            subprocess.run(["docker", "kill", container])
        if time.time() - last >= 5:
            last = time.time()
            samples.append([round(last - start, 1), round(f, 2), active_gib(), len(rows)])
        done.wait(0.5)


def conversation(w):
    rng = random.Random(1000 + w)
    for n in range(total // workers):
        if n == 0 or size > 68000:
            messages, size = [{"role": "system", "content": f"Archive {w}-{n}-{rng.random()}."}], 0
        step = int(2 ** rng.uniform(8, 13.6))
        step = min(step, 70000 - size) if size < 70000 else 256
        text = " ".join(rng.choice(words) for _ in range(step))
        most = rng.choice([64, 256, 1024, 4096])
        messages.append({"role": "user", "content": text + "\nReply with the single word OK."})
        body = {"model": "", "messages": messages, "max_tokens": most, "temperature": 0, "chat_template_kwargs": {"enable_thinking": False}}
        t = time.time()
        try:
            req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(req, timeout=900))
            reply, size, err = d["choices"][0]["message"].get("content") or "", d["usage"]["total_tokens"], None
        except Exception as e:
            reply, err = "", repr(e)[:200]
        messages.append({"role": "assistant", "content": reply})
        with lock:
            rows.append({"w": w, "n": n, "tokens": size, "max": most, "s": round(time.time() - t, 2), "error": err})
        if tripped.is_set():
            return


done = threading.Event()
before = free_gib()
watcher = threading.Thread(target=watch)
watcher.start()
with ThreadPoolExecutor(workers) as ex:
    list(ex.map(conversation, range(workers)))
time.sleep(10)
done.set()
watcher.join()
json.dump({"before_gib": before, "samples": samples, "rows": rows, "tripped": tripped.is_set()}, open(out, "w"))
free = [s[1] for s in samples]
tenths = [round(min(free[i * len(free) // 10:(i + 1) * len(free) // 10] or [0]), 1) for i in range(10)]
print("growth:", len(rows), "requests, errors", sum(bool(r["error"]) for r in rows), "wall", round(time.time() - start, 1), "s, longest",
      max(r["tokens"] for r in rows), "tokens; free GiB before", round(before, 1), "lowest", min(free), "end", free[-1],
      "lowest per tenth", tenths, "engine GiB first/last", samples[0][2], samples[-1][2], "tripped", tripped.is_set(), flush=True)
