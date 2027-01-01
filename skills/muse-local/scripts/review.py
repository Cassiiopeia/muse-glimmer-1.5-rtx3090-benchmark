"""빈 기억의 Muse에게 고친 코드를 검토시킨다. python review.py --said "사용자 말" [--issue 글이나 파일] [--commit 해시] [--tool pi|omp]
검토자는 읽기만 한다. 명령을 주면 빌드만 하다 시간을 다 쓰고 프로세스까지 껐다(2027-01-02). 결과는 화면과 <임시 폴더>/muse-duo/<시각>.md 에 남는다."""
import argparse, os, pathlib, subprocess, sys, tempfile, time

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
LIMIT = 420  # 초. 넘으면 그때까지 나온 것만 쓴다
MODULES = pathlib.Path(os.path.expandvars(r"%APPDATA%\npm\node_modules"))
TOOLS = {"pi": ["node", str(MODULES / "@earendil-works/pi-coding-agent/dist/bundle/cli.js"), "--approve", "--tools", "read,grep,find,ls", "--no-mcp"],
         "omp": [str(MODULES / "bun/bin/bun.exe"), str(MODULES / "@oh-my-pi/pi-coding-agent/dist/cli.js"), "--tools", "read,grep,find"]}
RULES = """너는 검토자다. 이 코드를 쓴 사람이 아니다. "됐다"는 말을 믿지 말고 코드를 읽어서 본다. 빌드와 실행은 쓴 사람이 한다.
- diff 의 덩어리마다 하나씩 차례로 본다. 덩어리마다 바뀐 함수, 상수, 공용 객체의 이름을 grep 으로 찾아 쓰는 곳을 모두 읽는다.
- 이 순서로 본다:
  1. 사용자가 한 말이 실제로 되는가. 안 되는 경우를 하나라도 찾는다
  2. 프로그램이 도중에 강제로 꺼지면? 두 개가 같이 켜지면? 끝나는 코드까지 정말 가는가
  3. 같이 쓰는 함수나 설정을 바꿔서 다른 곳이 망가지는가
  4. 줄을 옮겨서 조건의 뜻이 바뀌었는가
  5. 진짜 오류가 다른 말로 덮이는가
  6. 기다리는 시간이 늘었는가
- 코드에서 확인한 것만 적는다. 짐작이면 "추정"이라고 쓴다. 모양, 이름, 취향은 적지 않는다.
마지막 답은 이 모양으로만 쓴다:
- [ ] 파일:줄 | 무엇이 틀렸나 | 그래서 사용자에게 생기는 일 | 고치는 법
틀린 것이 없으면 "틀린 것 없음" 과 덩어리마다 무엇을 읽었는지 한 줄씩."""


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, encoding="utf-8", errors="replace").stdout


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--said", required=True)
    p.add_argument("--issue", default="")
    p.add_argument("--commit")
    p.add_argument("--tool", choices=TOOLS, default="pi")
    p.add_argument("--provider", default="local-muse", help="pi 나 omp 에 적어 둔 provider 이름")
    p.add_argument("--model", default="Muse-Glimmer-1.5", help="그 provider 의 모델 이름")
    o = p.parse_args()
    new = "" if o.commit else "".join(f"\n새 파일: {f}" for f in git("ls-files", "--others", "--exclude-standard").splitlines()[:30])
    diff = git("show", "--format=", o.commit) if o.commit else git("diff", "HEAD")
    if not diff.strip() and not new:
        sys.exit("바뀐 것이 없다. 커밋했으면 --commit <해시> 를 붙인다")
    issue = pathlib.Path(o.issue).read_text(encoding="utf-8") if o.issue and len(o.issue) < 250 and pathlib.Path(o.issue).is_file() else o.issue
    out = pathlib.Path(tempfile.gettempdir()) / "muse-duo"
    out.mkdir(exist_ok=True)
    name = time.strftime("%Y%m%d-%H%M%S")
    ask = out / f"{name}-ask.md"
    ask.write_text(f"# 사용자가 한 말\n{o.said}\n\n# 이슈\n{issue or '없음'}\n\n# 바뀐 코드{new}\n```diff\n{diff}\n```\n", encoding="utf-8")
    began = time.time()
    run = subprocess.Popen([*TOOLS[o.tool], "-p", "--provider", o.provider, "--model", o.model, "--thinking", "medium", "--session-dir", str(out / "sessions"),
                            "--append-system-prompt", RULES, f"{ask} 를 읽고 이 폴더의 코드를 검토해라."], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    try:
        text, _ = run.communicate(timeout=LIMIT)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/PID", str(run.pid), "/T", "/F"], capture_output=True)
        text = (run.communicate()[0] or "") + "\n시간이 다 되어 끝까지 못 봤다."
    report = out / f"{name}.md"
    report.write_text(text, encoding="utf-8")
    print(text.strip())
    print(f"\n검토 {int((time.time() - began) * 1000):,}ms, 기록 {report}")


main()
