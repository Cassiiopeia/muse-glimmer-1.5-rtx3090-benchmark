"""Build index.html, the interactive page, from results/. python tools/explorer.py"""
import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
rows = lambda n: [json.loads(x) for x in open(ROOT / "results" / f"{n}.jsonl", encoding="utf-8")]
load = lambda n: json.load(open(ROOT / "results" / f"{n}.json", encoding="utf-8"))
avg = lambda v: round(sum(v) / len(v), 1)
LL, TU, PL, CO, SC = rows("speed_llamacpp"), rows("speed_turbowin"), rows("effort_and_power_no_draft"), rows("coding"), rows("screens")
SET = {"Turbo-Q5-192k-q8": "turbo-win, Q5, 192K", "Q5-128k": "llama.cpp, Q5, 128K", "Q5-256k-q8": "llama.cpp, Q5, 256K q8", "Q4-256k": "llama.cpp, Q4, 256K"}
SPEED = [(TU, "T4 turbo Q4 256k q8", "turbo-win, Q4, 256K q8"), (TU, "T5 turbo Q5 192k q8", "turbo-win, Q5, 192K q8"), (TU, "T5b turbo Q5 192k q4_1", "turbo-win, Q5, 192K q4_1"), (TU, "A llama.cpp f16", "llama.cpp, Q4, 256K f16"),
         (TU, "L5 llama.cpp Q5 192k q8", "llama.cpp, Q5, 192K q8"), (LL, "Q5+DFlash 256k q8", "llama.cpp, Q5, 256K q8"), (LL, "Q5+DFlash 128k", "llama.cpp, Q5, 128K f16"), (LL, "Q5+DFlash 192k", "llama.cpp, Q5, 192K f16"),
         (LL, "Q4 256k", "llama.cpp, Q4, no draft model"), (LL, "Q5 256k", "llama.cpp, Q5, no draft model")]


def pick(source, name, test, key):
    found = [r[key] for r in source if r.get("name") == name and r.get("test") == test and key in r]
    return avg(found) if found else None


def speed(source, name):
    return {"code": pick(source, name, "code", "gen_tps"), "grid": pick(source, name, "grid", "gen_tps"), "long": pick(source, name, "long", "gen_tps"), "read": pick(source, name, "long", "read_tps"),
            "free": min(r["free"] for r in source if r.get("name") == name and "free" in r)}


night = [r for r in csv.DictReader(open(ROOT / "results" / "hardware_every_5s.csv", encoding="utf-8")) if r["temp"]][::12]
coding = []
for cfg, name in SET.items():
    z = [r for r in CO if r["cfg"] == cfg]
    coding.append({"name": name, "first": sum(r["passed"] for r in z if r["round"] == 0), "min": round(sum(r["sec"] for r in z) / 60)})
heat = []
for cfg, name in SET.items():
    for label, source, tasks in (("coding", CO, None), ("screens", SC, None)):
        z = [r for r in source if r.get("cfg") == cfg and "temp_avg" in r]
        if z:
            heat.append([name, label, len(z), avg([r["temp_avg"] for r in z]), max(r["temp_max"] for r in z), avg([r["fan_avg"] for r in z]), max(r["fan_max"] for r in z), avg([r["watt"] for r in z])])
for source, name, label in SPEED:
    z = [r for r in source if r.get("name") == name and r.get("test") == "long" and "temp_max" in r]
    if z:
        heat.append([label, "85K text", len(z), avg([r["temp_avg"] for r in z]), max(r["temp_max"] for r in z), avg([r["fan_avg"] for r in z]), max(r["fan_max"] for r in z), avg([r["watt"] for r in z])])
new = lambda test, key: avg([r[key] for r in rows("model_files_speed") if r["file"] == "INT4-Q4_K" and r["test"] == test])
hard = [r for r in rows("spreadsheet_and_database") if r["file"] == "INT4-Q4_K" and r["task"] == "spreadsheet" and r["mode"] == "solo" and r["thinking"]["solo"] == "medium"]
data = {
    "int4": {"code": new("think and code", "write_tok_s"), "read": new("read 25.6k tokens", "read_tok_s"), "passed": ", ".join(str(r["passed"]) for r in hard)},
    "steps": [speed(LL, "Q5 256k"), speed(TU, "L5 llama.cpp Q5 192k q8"), speed(TU, "T5 turbo Q5 192k q8")],
    "speeds": sorted(({"name": label, **speed(s, n)} for s, n, label in SPEED), key=lambda x: -x["code"]), "coding": coding, "heat": heat,
    "runs": [[r["task"], SET[r["cfg"]], r.get("rep", 1), "first" if r["round"] == 0 else f"fix {r['round']}", f"{r['passed']}/{r['total']}", r["sec"], r["gen_tps"], r["temp_max"], r["fan_avg"]] for r in CO + SC if r.get("cfg") in SET],
    "bugs": load("real_bugs"), "power": load("power_heat_noise"), "k512": load("context_512k")["setup"], "tiny": load("pi_and_omp_short_tasks")["tasks"],
    "ctxheat": [{"ctx": f"{r['ctx'] // 1024}K", "cap": r["cap"], "read": r["read_tps"], "write": r["gen_tps"], "sec": r["sec"], "temp": r["temp_max"], "fan": f"{r['fan_avg']} / {r['fan_max']:.0f}%"} for r in PL if r.get("part") == "context"],
    "context": {"f16": [speed(LL, "Q5+DFlash 128k"), speed(LL, "Q5+DFlash 192k"), None], "q8": [None, speed(LL, "Q5+DFlash 192k q8"), speed(LL, "Q5+DFlash 256k q8")]},
    "effort": [{"effort": r["effort"], "ok": r["correct"], "sec": r["sec"], "gen": r["gen"], "tps": r["gen_tps"], "tavg": r["temp_avg"], "temp": r["temp_max"], "fan": f"{r['fan_avg']} / {r['fan_max']:.0f}%"} for r in PL if r.get("part") == "effort"],
    "night": {"t": [r["time"][11:16] for r in night], "temp": [float(r["temp"]) for r in night], "fan": [float(r["fan"] or 0) for r in night], "watt": [float(r["watt"]) for r in night]}}
page = (ROOT / "tools" / "explorer.html").read_text(encoding="utf-8").replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
(ROOT / "index.html").write_text(page, encoding="utf-8", newline="\n")
print(len(page), "bytes")
