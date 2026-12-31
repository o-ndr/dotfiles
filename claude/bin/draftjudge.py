#!/usr/bin/env python3
"""Semantic slop check for a draft, run after draftcheck.py.

Sends the draft, the Communication rules of ~/.claude/CLAUDE.md and the
callouts in ~/.claude/bin/slop-callouts.md to Claude through the `claude`
command, and prints each sentence that fails, with the reason.

    python3 ~/.claude/bin/draftjudge.py FILE

Exit code 1 when there are hits, 0 when the model finds none."""
import json, os, re, shutil, subprocess, sys

HOME = os.path.expanduser("~")
CLAUDE_MD = os.path.join(HOME, ".claude", "CLAUDE.md")
CALLOUTS = os.path.join(HOME, ".claude", "bin", "slop-callouts.md")


def rules_section():
    text = open(CLAUDE_MD, encoding="utf-8").read()
    m = re.search(r"^## Communication rules\n(.*?)(?=^## (?!Communication))", text, re.S | re.M)
    return m.group(1) if m else text


def main():
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    draft = open(sys.argv[1], encoding="utf-8").read()
    callouts = open(CALLOUTS, encoding="utf-8").read() if os.path.exists(CALLOUTS) else ""
    prompt = (
        "You review a draft that Oleksandr will post under their own name. Oleksandr has a strong sense for "
        "text that reads as AI-generated, and calls such sentences slop. Your job is to find the "
        "sentences Oleksandr would flag, before Oleksandr sees the draft.\n\n"
        "Read each sentence and ask the questions Oleksandr asks:\n"
        "1. What does the reader learn or do because of this sentence? If nothing, it is slop.\n"
        "2. Could this sentence move unchanged into another post, page, project or company? If yes, it is slop.\n"
        "3. Does it talk about the document itself instead of the subject? Slop.\n"
        "4. Does it compress a mechanism into a phrase that only a reader who already knows the system "
        "can follow (shorthand, a project-internal term used before it is explained, a verb like goes, "
        "comes, lands, moves that hides who does what)? Slop.\n"
        "5. Does it bring in a fact from another topic that the reader did not ask for? Slop.\n"
        "6. Does it present work not yet done as done? Slop.\n"
        "7. Does it break any rule in the RULES section below?\n\n"
        "Regex checks for banned words, em dashes and contrast pairs already ran, so do not report those. "
        "Do not flag wordings listed under 'Wordings to leave alone' in the callouts, headings, "
        "table cells, checklist items, or a line of bare links or references. Report the sentences "
        "Oleksandr would flag, at most eight, worst first.\n\n"
        "Report only sentences you are confident Oleksandr would flag. Quote each sentence exactly as written. "
        "Output JSON only, no prose around it, in this shape:\n"
        '{"hits": [{"sentence": "...", "reason": "one plain sentence"}]}\n'
        'With no hits, output {"hits": []}.\n\n'
        "=== RULES ===\n" + rules_section() +
        "\n=== PAST CALLOUTS (examples of what Oleksandr flags) ===\n" + callouts +
        "\n=== DRAFT ===\n" + draft + "\n=== END ===\n"
    )
    env = dict(os.environ)
    for k in list(env):
        if k.startswith("CLAUDE_CODE_") or k == "CLAUDECODE":
            env.pop(k)
    claude = shutil.which("claude")
    if not claude:
        print("draftjudge: the claude command is not on PATH; install Claude Code and log in once"); sys.exit(2)
    try:
        out = subprocess.run([claude, "-p", "--output-format", "text", "--no-session-persistence"],
                             input=prompt, capture_output=True, text=True, env=env, timeout=240)
    except subprocess.TimeoutExpired:
        print("draftjudge: claude timed out"); sys.exit(2)
    raw = out.stdout.strip()
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        print("draftjudge: no JSON in the answer:\n" + raw[:800] + ("\n" + out.stderr[-400:] if out.stderr else ""))
        sys.exit(2)
    try:
        hits = json.loads(m.group(0)).get("hits", [])
    except json.JSONDecodeError as e:
        print("draftjudge: bad JSON: %s\n%s" % (e, raw[:800])); sys.exit(2)
    for h in hits:
        print("- %s\n  reason: %s" % (h.get("sentence", "").strip(), h.get("reason", "").strip()))
    print("%d hit%s" % (len(hits), "" if len(hits) == 1 else "s"))
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
