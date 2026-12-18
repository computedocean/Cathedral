#!/usr/bin/env python3
"""
Cathedral Guardian — scan, diagnose, and auto-fix agent.

Bot scripts (/root/*.py):  auto-fix tracebacks, backup before every change.
Server files (/opt/*/):    diagnose only, write proposed fix to guardian_proposals/.

Cron: 0 2,8,14,20 * * * bash -c 'set -a; . /root/.cathedral_env; set +a; exec python3 /root/cathedral_guardian.py' >> /root/guardian.log 2>&1
"""

# ── Env load ──────────────────────────────────────────────────────────────────
import os as _os
_env_file = "/root/.cathedral_env"
if _os.path.exists(_env_file):
    for _line in open(_env_file):
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            _os.environ.setdefault(_k.strip(), _v.strip())

import json, re, shutil, subprocess, sys, textwrap, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
GROQ_API_KEY  = _os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL    = "qwen/qwen3.8-27b"
NTFY_TOPIC    = "cathedral-28f03b514e9d"
WINDOW_HOURS  = 6.5

BOT_LOGS = {
    "daemon":        "/root/daemon.log",
    "brain":         "/root/brain.log",
    "outreach":      "/root/outreach.log",
    "scout":         "/root/scout.log",
    "axiom":         "/root/axiom.log",
    "aether":        "/root/aether.log",
    "nexus":         "/root/nexus.log",
    "monitor":       "/root/monitor.log",
    "maintenance":   "/root/maintenance.log",
    "agora_dialogue":"/root/agora_dialogue.log",
    "guardian":      "/root/guardian.log",
}

BOT_DIR      = Path("/root")
SERVER_DIRS  = [Path("/opt/cathedral"), Path("/opt/agora")]
PROPOSALS    = Path("/root/guardian_proposals")
BACKUPS      = Path("/root/guardian_backups")

PROPOSALS.mkdir(exist_ok=True)
BACKUPS.mkdir(exist_ok=True)

# ── Logging ───────────────────────────────────────────────────────────────────
def log(msg, level="INFO"):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] [{level}] {msg}", flush=True)

# ── ntfy ──────────────────────────────────────────────────────────────────────
def ntfy(title, body, priority="default", tags=""):
    try:
        safe_title = title.encode("ascii", "replace").decode("ascii")
        req = urllib.request.Request(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=body[:3000].encode("utf-8"),
            headers={"Title": safe_title, "Priority": priority,
                     "Tags": tags or "wrench,robot",
                     "User-Agent": "curl/8.5.0"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=10):
            pass
    except Exception as e:
        log(f"ntfy failed: {e}", "WARN")

# ── Groq ──────────────────────────────────────────────────────────────────────
def groq_chat(messages, temperature=0.1, max_tokens=1024):
    if not GROQ_API_KEY:
        return None
    payload = json.dumps({
        "model": GROQ_MODEL, "messages": messages,
        "temperature": temperature, "max_tokens": max_tokens,
    }).encode()
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {GROQ_API_KEY}",
                 "Content-Type": "application/json",
                 "User-Agent": "curl/8.5.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            content = json.loads(r.read())["choices"][0]["message"]["content"]
        # Strip markdown code fences if present
        content = re.sub(r'^```(?:json)?\s*', '', content.strip(), flags=re.IGNORECASE)
        content = re.sub(r'\s*```$', '', content.strip())
        return content.strip()
    except Exception as e:
        log(f"Groq error: {e}", "WARN")
        return None

# ── Log scanning ──────────────────────────────────────────────────────────────
TB_START = re.compile(r"Traceback \(most recent call last\)")
FILE_LINE = re.compile(r'File "([^"]+)", line (\d+)')
ERROR_LINE = re.compile(r'^([A-Za-z][A-Za-z0-9_]*(?:Error|Exception|Warning)[^:]*): (.+)$')
TIMESTAMP = re.compile(r'(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})')

def parse_timestamp(line):
    m = TIMESTAMP.search(line)
    if not m:
        return None
    try:
        ts = datetime.fromisoformat(m.group(1).replace(" ", "T"))
        return ts.replace(tzinfo=timezone.utc) if ts.tzinfo is None else ts
    except Exception:
        return None

def scan_log(path, since):
    """Extract tracebacks from a log file within the time window."""
    issues = []
    try:
        lines = Path(path).read_text(errors="replace").splitlines()
    except FileNotFoundError:
        return issues

    # Find lines in window
    in_window = set()
    last_ts_line = 0
    for i, line in enumerate(lines):
        ts = parse_timestamp(line)
        if ts:
            last_ts_line = i
            if ts >= since:
                in_window.add(i)
        elif last_ts_line in in_window:
            in_window.add(i)  # continuation lines inherit last timestamp

    # Extract tracebacks
    i = 0
    while i < len(lines):
        if i not in in_window:
            i += 1
            continue
        if not TB_START.search(lines[i]):
            i += 1
            continue
        # collect traceback block
        tb_lines = [lines[i]]
        j = i + 1
        while j < len(lines) and j < i + 50:
            tb_lines.append(lines[j])
            if ERROR_LINE.match(lines[j]):
                break
            j += 1
        tb_text = "\n".join(tb_lines)

        # find the innermost File reference
        file_ref = None
        for tl in reversed(tb_lines):
            m = FILE_LINE.search(tl)
            if m:
                file_ref = (m.group(1), int(m.group(2)))
                break

        # find error type
        error_desc = ""
        for tl in tb_lines:
            m = ERROR_LINE.match(tl)
            if m:
                error_desc = f"{m.group(1)}: {m.group(2)}"
                break

        if file_ref and error_desc:
            issues.append({
                "log":        path,
                "file":       file_ref[0],
                "line":       file_ref[1],
                "error":      error_desc,
                "traceback":  tb_text,
            })
        i = j + 1

    return issues

# ── Code context ──────────────────────────────────────────────────────────────
def read_context(filepath, line_no, window=25):
    try:
        lines = Path(filepath).read_text(errors="replace").splitlines()
    except FileNotFoundError:
        return None, None
    start = max(0, line_no - window - 1)
    end   = min(len(lines), line_no + window)
    numbered = "\n".join(f"{start+1+k:4d}  {l}" for k, l in enumerate(lines[start:end]))
    return lines, numbered

# ── Groq fix generation ───────────────────────────────────────────────────────
FIX_SYSTEM = textwrap.dedent("""
    You are a Python bug fixer. Given a traceback and surrounding code, return a JSON object:
    {
      "old_code": "exact source lines to replace (no line numbers, copied verbatim from the file)",
      "new_code": "replacement lines",
      "explanation": "one sentence"
    }
    Rules:
    - old_code must be exact lines from the file, NO line number prefixes
    - old_code must appear exactly once in the file
    - Change only what is necessary to fix the error
    - If you cannot safely fix it, return {"old_code": "", "new_code": "", "explanation": "cannot fix safely"}
    - Return valid JSON only, no markdown fences
""").strip()

def groq_fix(traceback, code_context, full_source):
    prompt = f"TRACEBACK:\n{traceback}\n\nCODE (around error):\n{code_context}\n\nFULL FILE LENGTH: {len(full_source.splitlines())} lines"
    result = groq_chat([
        {"role": "system", "content": FIX_SYSTEM},
        {"role": "user",   "content": prompt},
    ])
    if not result:
        return None
    try:
        fix = json.loads(result)
        if fix.get("old_code") and fix.get("new_code"):
            return fix
        # Groq said it can't fix — may already be fixed
        return {"old_code": "", "new_code": "", "explanation": fix.get("explanation", "cannot fix safely")}
    except Exception as e:
        log(f"Groq JSON parse error: {e} — raw: {result[:100]}", "WARN")
    return None

# ── Apply fix ─────────────────────────────────────────────────────────────────
def apply_fix(filepath, fix):
    path = Path(filepath)
    if not path.exists():
        return False, "file not found"

    source = path.read_text(errors="replace")
    old = fix["old_code"]
    new = fix["new_code"]

    # Normalize indentation in old_code to match file
    if source.count(old) != 1:
        # Try stripping and re-indenting each line
        old_stripped = textwrap.dedent(old).strip()
        for indent in ("", "    ", "        ", "\t"):
            candidate = "\n".join(indent + l for l in old_stripped.splitlines())
            if source.count(candidate) == 1:
                old = candidate
                break
        else:
            # Check if a recent backup exists — likely already fixed
            recent = sorted(BACKUPS.glob(f"{path.name}.*.bak"))
            if recent:
                return False, f"already_fixed"
            return False, f"old_code not found (may already be fixed)"

    new_source = source.replace(old, new, 1)

    # syntax check
    tmp = Path("/tmp/_guardian_check.py")
    tmp.write_text(new_source)
    result = subprocess.run(
        [sys.executable, "-m", "py_compile", str(tmp)],
        capture_output=True, text=True, timeout=10
    )
    if result.returncode != 0:
        return False, f"syntax error after fix: {result.stderr.strip()[:200]}"

    # backup
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup = BACKUPS / f"{path.name}.{ts}.bak"
    shutil.copy2(path, backup)

    # apply
    path.write_text(new_source)
    return True, str(backup)

# ── Service checks ────────────────────────────────────────────────────────────
def check_services():
    issues = []
    for svc in ("cathedral", "agora"):
        rc, out, _ = subprocess.run(
            f"systemctl is-active {svc}",
            shell=True, capture_output=True, text=True
        ).returncode, \
        subprocess.run(f"systemctl is-active {svc}", shell=True, capture_output=True, text=True).stdout.strip(), \
        ""
        if out not in ("active",):
            issues.append(f"service {svc} is {out or 'unknown'}")
    return issues

# ── Propose server fix ────────────────────────────────────────────────────────
def propose_server_fix(filepath, traceback, code_context, fix):
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    name = Path(filepath).name
    proposal = PROPOSALS / f"{ts}_{name}.txt"
    content = (
        f"File: {filepath}\n"
        f"Error: {traceback.splitlines()[-1] if traceback else 'unknown'}\n\n"
        f"=== TRACEBACK ===\n{traceback}\n\n"
        f"=== CODE CONTEXT ===\n{code_context}\n\n"
        f"=== PROPOSED FIX ===\n"
        f"OLD:\n{fix.get('old_code','')}\n\n"
        f"NEW:\n{fix.get('new_code','')}\n\n"
        f"EXPLANATION: {fix.get('explanation','')}\n"
    )
    proposal.write_text(content)
    return str(proposal)

# ── Main ──────────────────────────────────────────────────────────────────────
def run():
    log("Guardian scan started")
    since = datetime.now(timezone.utc) - timedelta(hours=WINDOW_HOURS)
    fixed = []
    proposed = []
    unfixable = []
    seen_issues = set()  # deduplicate by (file, error)

    # 1. Scan all bot logs
    all_issues = []
    for bot, logpath in BOT_LOGS.items():
        issues = scan_log(logpath, since)
        for issue in issues:
            key = (issue["file"], re.sub(r'[.?!]+$', '', issue["error"][:80]).strip())
            if key not in seen_issues:
                seen_issues.add(key)
                issue["bot"] = bot
                all_issues.append(issue)

    log(f"Found {len(all_issues)} unique issue(s) in last {WINDOW_HOURS}h")

    # 2. Service health
    svc_issues = check_services()
    for s in svc_issues:
        log(f"Service issue: {s}", "WARN")

    # 3. Diagnose and fix
    for issue in all_issues:
        filepath = issue["file"]
        path = Path(filepath)
        log(f"Diagnosing: {filepath}:{issue['line']} — {issue['error'][:80]}")

        # Only process Python files we can read
        if not path.exists() or not filepath.endswith(".py"):
            unfixable.append(f"{filepath}: {issue['error'][:60]}")
            continue

        # Skip library/system files
        is_bot = filepath.startswith("/root/") and "/" not in filepath[6:]
        is_server = any(filepath.startswith(str(d)) for d in SERVER_DIRS)

        if not is_bot and not is_server:
            log(f"Skipping (not bot or server file): {filepath}", "DEBUG")
            continue

        # Read code context
        all_lines, context = read_context(filepath, issue["line"])
        if all_lines is None:
            unfixable.append(f"{filepath}: {issue['error'][:60]}")
            continue
        full_source = "\n".join(all_lines)

        # Ask Groq
        fix = groq_fix(issue["traceback"], context, full_source)
        if not fix:
            log(f"Groq error for {path.name}", "WARN")
            unfixable.append(f"{path.name}:{issue['line']} — Groq error")
            continue

        if not fix.get("old_code"):
            # Groq couldn't generate a fix — check if already fixed via backup
            if list(BACKUPS.glob(f"{path.name}.*.bak")):
                log(f"Already fixed (Groq confirms): {path.name}:{issue['line']}")
            else:
                log(f"Groq: cannot fix {path.name}:{issue['line']} — {fix.get('explanation','')}")
                unfixable.append(f"{path.name}:{issue['line']} — {fix.get('explanation','cannot fix')[:60]}")
            continue

        log(f"Proposed fix: {fix['explanation']}")

        if is_bot:
            ok, detail = apply_fix(filepath, fix)
            if ok:
                log(f"Fixed {path.name}: {fix['explanation']} (backup: {detail})")
                fixed.append(f"{path.name}:{issue['line']} — {fix['explanation']}")
            elif detail == "already_fixed":
                log(f"Already fixed: {path.name}:{issue['line']}")
            else:
                log(f"Fix failed for {path.name}: {detail}", "WARN")
                unfixable.append(f"{path.name}:{issue['line']} — {detail}")
        else:
            # Server file — propose only
            pfile = propose_server_fix(filepath, issue["traceback"], context, fix)
            log(f"Proposal written: {pfile}")
            proposed.append(f"{path.name}:{issue['line']} — {fix['explanation']} → {pfile}")

    # 4. Summary ntfy
    parts = []
    if fixed:
        parts.append(f"Fixed ({len(fixed)}):\n" + "\n".join(f"  • {f}" for f in fixed))
    if proposed:
        parts.append(f"Proposals ({len(proposed)}):\n" + "\n".join(f"  • {p}" for p in proposed))
    if unfixable:
        parts.append(f"Unfixable ({len(unfixable)}):\n" + "\n".join(f"  • {u}" for u in unfixable))
    if svc_issues:
        parts.append(f"Service alerts:\n" + "\n".join(f"  • {s}" for s in svc_issues))

    if parts:
        ntfy(
            title=f"Cathedral Guardian — {len(fixed)} fixed, {len(proposed)} proposed, {len(unfixable)} unfixable",
            body="\n\n".join(parts),
            priority="high" if svc_issues or unfixable else "default",
            tags="wrench,robot"
        )
        log(f"ntfy sent: {len(fixed)} fixed, {len(proposed)} proposed, {len(unfixable)} unfixable")
    else:
        log("No issues found — system clean")

    log("Guardian scan complete")

if __name__ == "__main__":
    run()
