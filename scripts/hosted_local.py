"""Keep the study key on this Mac and send it only to the worker's hidden SSH prompt."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

from runpod_gateway import Gateway, ROOT

ENV = ROOT / ".env"
NAME = b"OPENROUTER_API_KEY="
KEY = re.compile(rb"sk-or-[a-zA-Z0-9_-]{30,}")


def configured_key(save=False):
    if subprocess.run(["git","check-ignore","-q",".env"],cwd=ROOT).returncode:
        raise SystemExit("The study .env must be untracked and Git-ignored.")
    if ENV.is_symlink() or (ENV.exists() and (not ENV.is_file() or ENV.stat().st_uid != os.getuid())):
        raise SystemExit("Unexpected local .env path")
    if ENV.exists():
        ENV.chmod(0o600)
    lines = ENV.read_bytes().splitlines() if ENV.exists() else []
    found = [i for i, line in enumerate(lines) if line.startswith(NAME)]
    if len(found) > 1:
        raise SystemExit("Multiple study key entries in .env")
    if save:
        key = subprocess.check_output(["/usr/bin/pbpaste"]).strip()
        if not KEY.fullmatch(key):
            raise SystemExit("No OpenRouter key on clipboard. The local configuration was left intact.")
        if found:
            lines[found[0]] = NAME + key
        else:
            lines.append(NAME + key)
        with tempfile.NamedTemporaryFile(dir=ROOT, prefix=".env.", suffix=".tmp", delete=False) as f:
            f.write(b"\n".join(lines) + b"\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(f.name,ENV)
        print("Saved to local .env with owner-only permissions.")
    stored = next((l[len(NAME):] for l in ENV.read_bytes().splitlines() if l.startswith(NAME)),b"") if ENV.exists() else b""
    if not KEY.fullmatch(stored):
        raise SystemExit("No configured study key")
    return stored


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save-clipboard",action="store_true")
    p.add_argument("--host",help="SSH gateway for the original study Pod")
    p.add_argument("--quality",action="store_true",help="Queue quality retries behind both hosted study versions")
    p.add_argument("--guess",action="store_true",help="Queue estimates after verified hosted quality retries")
    p.add_argument("--perspective",action="store_true",help="Queue the three-condition study after the existing jobs")
    args = p.parse_args()
    key = configured_key(args.save_clipboard)
    if not args.host:
        print("Local OpenRouter key configured.")
        return
    g = Gateway(args.host)
    try:
        script = ("perspective-study/scripts/perspective_worker.py hosted --start" if args.perspective else
                  "guess-study/scripts/quality_worker.py hosted --start --guess" if args.guess else
                  "quality-study/scripts/quality_worker.py hosted --start" if args.quality else
                  "combined-study/scripts/hosted_continuous.py --start --with-v3")
        g.proc.stdin.write((".venv/bin/python "+script+"\n").encode())
        g.proc.stdin.flush()
        g.read(b"key (hidden, use a $5 limited key): ",30)
        g.proc.stdin.write(key+b"\n")
        g.proc.stdin.flush()
        g.read(b"Background worker",60)
        print("Detached worker started. Check the hosted log for progress.")
    finally:
        g.close()


if __name__ == "__main__":
    main()
