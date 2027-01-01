"""Draw every chart in images/ from results/. python tools/charts.py (needs matplotlib; Korean text needs Malgun Gothic or Noto Sans KR)"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
rows = lambda name: [json.loads(line) for line in open(ROOT / "results" / f"{name}.jsonl", encoding="utf-8")]
mean = lambda values: sum(values) / len(values)
# Dark purple like index.html. Pink is always the setup or line to look at; the four colors were checked for color blindness.
BG, INK, SOFT = "#0f0716", "#ffffff", "#c3b2d4"
GREY, VIOLET, AMBER, PINK, TEAL = "#8b7f9c", "#6f5fe0", "#c98500", "#e84f9a", "#008f6a"
plt.rcParams.update({"font.family": ["Segoe UI", "Malgun Gothic", "Noto Sans KR", "DejaVu Sans"], "font.size": 12, "axes.unicode_minus": False,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2.6, "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "text.color": INK, "axes.labelcolor": SOFT,
                     "axes.titlecolor": INK, "axes.titleweight": "bold", "axes.titlepad": 14, "axes.edgecolor": "#4a3560", "xtick.color": SOFT, "ytick.color": SOFT, "grid.color": "#6b5584", "lines.markersize": 9})
files, hard = rows("model_files_speed"), [r for r in rows("spreadsheet_and_database") if r["task"] == "spreadsheet"]
coding, base, turbo, plain = rows("coding"), rows("speed_llamacpp"), rows("speed_turbowin"), rows("effort_and_power_no_draft")


def value(source, name, test, key):
    found = [r[key] for r in source if r.get("name") == name and r.get("test") == test and key in r]
    return mean(found) if found else None


def line(axis, xs, ys, color, label, fmt="{:.0f}", up=True):
    points = [(x, y) for x, y in zip(xs, ys) if y is not None]
    axis.plot(*zip(*points), marker="o", color=color, label=label)
    for x, y in points:
        axis.annotate(fmt.format(y), (x, y), xytext=(0, 10 if up else -20), textcoords="offset points", ha="center", color=color, fontweight="bold")


def save(figure, name, language):
    figure.tight_layout()
    figure.savefig(ROOT / "images" / (name + ("" if language == "en" else ".ko") + ".png"), dpi=125)
    plt.close(figure)


for lang in ("en", "ko"):
    t = lambda en, ko: en if lang == "en" else ko
    f, a = plt.subplots(figsize=(10, 6))
    for cfg, name, color in (("Turbo-Q5-192k-q8", "turbo-win, Q5, 192K", PINK), ("Q5-128k", "llama.cpp, Q5, 128K", VIOLET),
                             ("Q5-256k-q8", "llama.cpp, Q5, 256K", TEAL), ("Q4-256k", "llama.cpp, Q4, 256K", AMBER)):
        z = [r for r in coding if r["cfg"] == cfg]
        first = [r for r in z if r["round"] == 0]
        x, y = sum(r["sec"] for r in z) / 60, 100 * sum(r["passed"] for r in first) / sum(r["total"] for r in first)
        a.scatter(x, y, s=320, color=color, edgecolor=BG, linewidth=2, zorder=3)
        a.annotate(f"{name}\n{x:.0f} {t('min', '분')}, {y:.0f}%", (x, y), xytext=(14, -26 if y > 90 else 12), textcoords="offset points", color=color, fontweight="bold")
    a.set(xlim=(12, 56), ylim=(68, 104), title=t("Speed and accuracy: top left is best", "속도와 정확도: 왼쪽 위가 가장 좋음"),
          xlabel=t("Minutes to finish 6 hard coding tasks (lower is better)", "어려운 코딩 6개를 끝낸 시간, 분 (짧을수록 좋음)"),
          ylabel=t("Checks passed on the first try, % (higher is better)", "첫 시도에 통과한 비율, % (높을수록 좋음)"))
    a.grid(alpha=.25)
    save(f, "speed-and-accuracy", lang)

    steps = ((t("No draft model\n(llama.cpp)", "초안 모델 없음\n(llama.cpp)"), base, "Q5 256k"), ("DFlash-2\n(llama.cpp)", turbo, "L5 llama.cpp Q5 192k q8"),
             ("DFlash-2\n(turbo-win)", turbo, "T5 turbo Q5 192k q8"))
    f, a = plt.subplots(1, 2, figsize=(13, 5))
    for test, name, color in (("grid", t("Reasoning", "추론"), PINK), ("code", t("Writing code", "코드 쓰기"), VIOLET), ("long", t("Writing after a long text", "긴 글 뒤에 쓰기"), AMBER)):
        ys = [value(s, n, test, "gen_tps") for _, s, n in steps]
        a[0].plot(range(3), ys, marker="o", color=color, label=name)
        a[0].annotate(f"{ys[2]:.0f}", (2, ys[2]), xytext=(10, -4), textcoords="offset points", color=color, fontweight="bold")
    a[0].set(ylim=(0, 190), xlim=(-.2, 2.35), title=t("Writing speed, tok/s (higher is better)", "쓰기 속도, tok/s (높을수록 좋음)"))
    a[0].legend(frameon=False)
    line(a[1], range(3), [value(s, n, "long", "read_tps") for _, s, n in steps], TEAL, "", "{:,.0f}")
    a[1].set(ylim=(0, 1300), title=t("Reading a long text, tok/s (higher is better)", "긴 글 읽기 속도, tok/s (높을수록 좋음)"))
    for q in a:
        q.set_xticks(range(3), [s[0] for s in steps])
        q.grid(alpha=.25)
    save(f, "speed-steps", lang)

    f, a = plt.subplots(1, 3, figsize=(17, 5))
    for names, color, label, up in ((("Q5+DFlash 128k", "Q5+DFlash 192k", None), AMBER, t("Not compressed (f16)", "압축 안 함 (f16)"), False),
                                    ((None, "Q5+DFlash 192k q8", "Q5+DFlash 256k q8"), PINK, t("Compressed (q8)", "압축 (q8)"), True)):
        for q, test, key, fmt in ((a[0], "long", "read_tps", "{:,.0f}"), (a[1], "code", "gen_tps", "{:.0f}"), (a[2], "long", "free", "{:,.0f}")):
            line(q, (128, 192, 256), [value(base, n, test, key) if n else None for n in names], color, label, fmt, up)
    for q, top, title in ((a[0], 1250, t("Reading a long text, tok/s (higher is better)", "긴 글 읽기, tok/s (높을수록 좋음)")),
                          (a[1], 120, t("Writing code, tok/s (higher is better)", "코드 쓰기, tok/s (높을수록 좋음)")),
                          (a[2], 1250, t("Free graphics memory, MiB (higher is safer)", "남은 그래픽 메모리, MiB (높을수록 안전)"))):
        q.set(ylim=(-60 if q is a[2] else 0, top), title=title, xlabel=t("Context", "컨텍스트"))
        q.set_xticks((128, 192, 256), ("128K", "192K", "256K"))
        q.legend(frameon=False)
        q.grid(alpha=.25)
    save(f, "context-and-memory", lang)

    efforts = ("low", "medium", "high", "xhigh")
    e = {r["effort"]: r for r in plain if r.get("part") == "effort"}
    f, a = plt.subplots(1, 2, figsize=(13, 5))
    line(a[0], range(4), [e[k]["sec"] for k in efforts], VIOLET, "")
    a[0].set(ylim=(0, 460), title=t("Seconds for one reasoning task (lower is better)", "추론 문제 하나를 푸는 시간, 초 (낮을수록 좋음)"))
    line(a[1], range(4), [e[k]["gen_tps"] for k in efforts], PINK, "")
    a[1].set(ylim=(0, 40), title=t("Writing speed, tok/s: the same at every level", "쓰기 속도, tok/s: 강도와 상관없이 같음"))
    for q in a:
        q.set_xticks(range(4), efforts)
        q.set_xlabel(t("Thinking effort (Q5, no draft model)", "생각 강도 (Q5, 초안 모델 없음)"))
        q.grid(alpha=.25)
    save(f, "thinking-effort", lang)
    f, a = plt.subplots(1, 2, figsize=(14, 5.4))
    names, tests = (("INT4-Q4_K", PINK), ("Q4_K_M", VIOLET), ("IQ3_S", AMBER)), ("think and code", "think and code after 25.6k tokens")
    for k, (name, color) in enumerate(names):
        ys = [mean([r["write_tok_s"] for r in files if r["file"] == name and r["slots"] == 1 and r["test"] == test]) for test in tests]
        bars = a[0].bar([x + (k - 1) * .27 for x in range(2)], ys, .25, color=color, label=name)
        a[0].bar_label(bars, fmt="%.0f", padding=3, color=color, fontweight="bold")
    a[0].set_xticks(range(2), (t("New conversation", "새 대화"), t("After 25,600 tokens", "25,600토큰 뒤")))
    a[0].set(ylim=(0, 185), title=t("Thinking and writing code, tok/s (higher is better)", "생각하고 코드 쓰기, tok/s (높을수록 좋음)"))
    a[0].legend(frameon=False, ncols=3, loc="upper center")
    groups = (("INT4-Q4_K", "low", GREY), ("INT4-Q4_K", "medium", PINK), ("INT4-Q4_K", "xhigh", TEAL), ("Q4_K_M", "xhigh", VIOLET), ("IQ3_S", "xhigh", AMBER))
    for name, level, color in groups:
        z = [r for r in hard if r["file"] == name and r["mode"] == "solo" and r["thinking"]["solo"] == level]
        a[1].scatter([r["ms"] / 60000 for r in z], [r["passed"] for r in z], s=170, color=color, edgecolor=BG, linewidth=1.5, zorder=3, label=f"{name}, {level}")
    z = [r for r in hard if r["file"] == "INT4-Q4_K" and r["mode"] == "team"]
    a[1].scatter([r["ms"] / 60000 for r in z], [r["passed"] for r in z], s=170, color=INK, marker="D", edgecolor=BG, linewidth=1.5, zorder=3, label=t("INT4-Q4_K, lead and worker", "INT4-Q4_K, 리드와 워커"))
    a[1].set(xlim=(0, 19.5), ylim=(69, 77.6), title=t("One hard program, every run: top left is best", "어려운 프로그램 하나, 실행마다: 왼쪽 위가 가장 좋음"),
             xlabel=t("Minutes", "걸린 시간, 분"), ylabel=t("Checks passed of 77", "77개 중 통과한 검사"))
    a[1].legend(frameon=False, loc="lower right")
    for q in a:
        q.grid(alpha=.25, axis="y" if q is a[0] else "both")
        q.set_axisbelow(True)
    save(f, "model-files", lang)
print("done")
