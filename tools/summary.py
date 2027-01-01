"""Write results/summary.json from the measurements. python tools/summary.py"""
import json
import pathlib

RESULTS = pathlib.Path(__file__).resolve().parents[1] / "results"
rows = lambda name: [json.loads(line) for line in open(RESULTS / f"{name}.jsonl", encoding="utf-8")]
LLAMA, TURBO, CODING = rows("speed_llamacpp"), rows("speed_turbowin"), rows("coding")
LLAMA_CPP, TURBO_WIN = "llama.cpp build 13569", "glimmer-turbo-win 0.7.4"


def speed(source, name):
    mean = lambda test, key: round(sum(v) / len(v), 1) if (v := [r[key] for r in source if r.get("name") == name and r.get("test") == test and key in r]) else None
    return {"code_tok_s": mean("code", "gen_tps"), "reasoning_tok_s": mean("grid", "gen_tps"), "write_after_85k_tok_s": mean("long", "gen_tps"),
            "read_85k_tok_s": mean("long", "read_tps"), "free_vram_mib_lowest": min(r["free"] for r in source if r.get("name") == name and "free" in r)}


def coding(cfg):
    runs = [r for r in CODING if r["cfg"] == cfg]
    first = [r for r in runs if r["round"] == 0]
    return {"checks_first_try": sum(r["passed"] for r in first), "checks_total": sum(r["total"] for r in first),
            "fix_rounds": len(runs) - len(first), "seconds_total": sum(r["sec"] for r in runs)} if runs else None


def config(name, program, model_file, context, kv_cache, source, row, cfg=None, draft="DFlash-2"):
    return {"id": name, "program": program, "model_file": model_file, "context": context, "kv_cache": kv_cache, "draft": draft,
            "speed": speed(source, row), "coding": coding(cfg)}


def model_file(name):
    speeds = [r for r in rows("model_files_speed") if r["file"] == name and r["slots"] == 1]
    mean = lambda test, key: round(sum(v) / len(v), 1) if (v := [r[key] for r in speeds if r["test"] == test]) else None
    return {"file": name, "think_and_code_tok_s": mean("think and code", "write_tok_s"), "after_25k_tokens_tok_s": mean("think and code after 25.6k tokens", "write_tok_s"),
            "edit_a_file_tok_s": mean("edit a file", "write_tok_s"), "read_25k_tokens_ms": mean("read 25.6k tokens", "ms"),
            "spreadsheet_77_checks": [{"mode": r["mode"], "thinking": r["thinking"], "passed": r["passed"], "ms": r["ms"]} for r in rows("spreadsheet_and_database") if r["file"] == name and r["task"] == "spreadsheet"]}


SUMMARY = {
    "about": "Summary of the measurements in this folder. One conversation at a time. Made by tools/summary.py",
    "measured": "2026-12-26 to 2026-12-27, model_files on 2027-01-01",
    "model": "Muse Glimmer 1.5 30B Uncensored (GGUF)",
    "hardware": {"gpu": "NVIDIA RTX 3090 24GB", "power_limit_w": 280, "cpu": "AMD Ryzen 7 5800X3D", "ram_gb": 24, "os": "Windows 11"},
    "recommended": {
        "RTX 3090": {"use": "every day", "program": TURBO_WIN, "model_file": "INT4-Q4_K (Unbound variant)", "context": 262144, "kv_cache": "q8_0", "draft": "DFlash-2 INT4-Q4_K", "thinking_effort": "medium",
                     "power_limit_w": 250, "image_max_tokens": 1024, "basis": "model_files below: two speed runs and one hard program three times; not run through the six coding tasks"},
        "RTX 3090, Uncensored model": {"program": TURBO_WIN, "model_file": "Q4_K_M", "context": 262144, "kv_cache": "q8_0", "draft": "DFlash-2 INT4-Q4_K", "thinking_effort": "xhigh",
                     "power_limit_w": 250, "image_max_tokens": 1024, "basis": "speed tests and daily use, see daily_use.json; the coding tasks were not run with Q4 in turbo-win"},
        "RTX 3090, best test score": {"program": TURBO_WIN, "model_file": "Q5_K_M", "context": 196608, "kv_cache": "q8_0", "draft": "DFlash-2 INT4-Q4_K", "thinking_effort": "xhigh",
                                      "note": "only about 0.3GB of graphics memory left; use 131072 context while you work on the PC"},
        "any other card": {"program": "llama.cpp", "note": "not tested in depth here"}},
    "model_files": {"setup": "turbo-win, 256K context, q8_0, DFlash-2, 1 slot, 250W", "files": [model_file(n) for n in ("INT4-Q4_K", "Q4_K_M", "IQ3_S")]},
    "configs": [
        config("turbo-win-q4-256k", TURBO_WIN, "Q4_K_M", 262144, "q8_0", TURBO, "T4 turbo Q4 256k q8"),
        config("turbo-win-q5-192k", TURBO_WIN, "Q5_K_M", 196608, "q8_0", TURBO, "T5 turbo Q5 192k q8", "Turbo-Q5-192k-q8"),
        config("llamacpp-q5-192k", LLAMA_CPP, "Q5_K_M", 196608, "q8_0", TURBO, "L5 llama.cpp Q5 192k q8"),
        config("llamacpp-q5-256k", LLAMA_CPP, "Q5_K_M", 262144, "q8_0", LLAMA, "Q5+DFlash 256k q8", "Q5-256k-q8"),
        config("llamacpp-q5-128k", LLAMA_CPP, "Q5_K_M", 131072, "f16", LLAMA, "Q5+DFlash 128k", "Q5-128k"),
        config("llamacpp-q4-256k", LLAMA_CPP, "Q4_K_M", 262144, "f16", LLAMA, "Q4+DFlash 256k", "Q4-256k"),
        config("llamacpp-q5-256k-no-draft", LLAMA_CPP, "Q5_K_M", 262144, "f16", LLAMA, "Q5 256k", draft=None)]}

if __name__ == "__main__":
    (RESULTS / "summary.json").write_text(json.dumps(SUMMARY, indent=2) + "\n", encoding="utf-8", newline="\n")
