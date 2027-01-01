"""Let a fresh conversation of the same model review the changed code. python review.py --said "what the user asked" [--issue text or file] [--commit hash] [--tool pi|omp]
The reviewer only reads: with a shell it spent its time on builds and even stopped processes (2027-01-02). The result is printed and saved in <temp folder>/muse-duo/<time>.md"""
import argparse, os, pathlib, subprocess, sys, tempfile, time

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
LIMIT = 420  # seconds; after that, what it has so far is used
MODULES = pathlib.Path(os.path.expandvars(r"%APPDATA%\npm\node_modules"))
TOOLS = {"pi": ["node", str(MODULES / "@earendil-works/pi-coding-agent/dist/bundle/cli.js"), "--approve", "--tools", "read,grep,find,ls", "--no-mcp"],
         "omp": [str(MODULES / "bun/bin/bun.exe"), str(MODULES / "@oh-my-pi/pi-coding-agent/dist/cli.js"), "--tools", "read,grep,find"]}
RULES = """You are a reviewer. You did not write this code. Do not believe "it works": read the code. Building and running are done by the author.
- Go through the diff hunk by hunk. For each hunk, grep the names of the changed functions, constants and shared objects and read every place that uses them.
- Look in this order:
  1. Does what the user asked really happen? Find at least one case where it does not
  2. What if the program is killed halfway? If two run at once? Is the clean-up code really reached?
  3. Does a changed shared function or setting break another place?
  4. Did moving lines change what a condition means?
  5. Is the real error hidden behind another message?
  6. Did any waiting time grow?
- Write only what you confirmed in the code. Mark a guess as "guess". Nothing about looks, names or taste.
Your last answer has only this form:
- [ ] file:line | what is wrong | what happens to the user because of it | how to fix it
If nothing is wrong: "nothing wrong", and one line per hunk saying what you read."""


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, encoding="utf-8", errors="replace").stdout


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--said", required=True)
    p.add_argument("--issue", default="")
    p.add_argument("--commit")
    p.add_argument("--tool", choices=TOOLS, default="pi")
    p.add_argument("--provider", default="local-muse", help="provider name as set up in pi or omp")
    p.add_argument("--model", default="Muse-Glimmer-1.5", help="model name of that provider")
    o = p.parse_args()
    new = "" if o.commit else "".join(f"\nNew file: {f}" for f in git("ls-files", "--others", "--exclude-standard").splitlines()[:30])
    diff = git("show", "--format=", o.commit) if o.commit else git("diff", "HEAD")
    if not diff.strip() and not new:
        sys.exit("Nothing changed. Already committed? Add --commit <hash>")
    issue = pathlib.Path(o.issue).read_text(encoding="utf-8") if o.issue and len(o.issue) < 250 and pathlib.Path(o.issue).is_file() else o.issue
    out = pathlib.Path(tempfile.gettempdir()) / "muse-duo"
    out.mkdir(exist_ok=True)
    name = time.strftime("%Y%m%d-%H%M%S")
    ask = out / f"{name}-ask.md"
    ask.write_text(f"# What the user asked\n{o.said}\n\n# Issue\n{issue or 'none'}\n\n# Changed code{new}\n```diff\n{diff}\n```\n", encoding="utf-8")
    began = time.time()
    run = subprocess.Popen([*TOOLS[o.tool], "-p", "--provider", o.provider, "--model", o.model, "--thinking", "medium", "--session-dir", str(out / "sessions"),
                            "--append-system-prompt", RULES, f"Read {ask} and review the code in this folder."], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    try:
        text, _ = run.communicate(timeout=LIMIT)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/PID", str(run.pid), "/T", "/F"], capture_output=True)
        text = (run.communicate()[0] or "") + "\nOut of time: it did not see everything."
    report = out / f"{name}.md"
    report.write_text(text, encoding="utf-8")
    print(text.strip())
    print(f"\nReviewed in {int((time.time() - began) * 1000):,}ms, saved in {report}")


main()
