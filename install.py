"""Copy the skills into the folder your AI agent reads.
  python install.py claude | codex | antigravity      for your user account
  python install.py project --dir path/to/project     into <project>/.agents/skills (Codex and Antigravity)
Existing skills with the same name are left alone unless you add --force."""
import argparse, os, shutil
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plugins", "arslan-video-editing", "skills")
HOME = os.path.expanduser("~")
TO = {"claude": os.path.join(HOME, ".claude", "skills"), "codex": os.path.join(HOME, ".agents", "skills"), "antigravity": os.path.join(HOME, ".gemini", "config", "skills")}
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("agent", choices=[*TO, "project"]); ap.add_argument("--dir", default="."); ap.add_argument("--force", action="store_true")
o = ap.parse_args(); dst = TO.get(o.agent) or os.path.join(os.path.abspath(o.dir), ".agents", "skills"); os.makedirs(dst, exist_ok=True)
new = skipped = 0
for s in sorted(os.listdir(SRC)):
    if not os.path.isfile(os.path.join(SRC, s, "SKILL.md")): continue
    if os.path.exists(os.path.join(dst, s)) and not o.force: skipped += 1; print("exists, skipped:", s); continue
    shutil.copytree(os.path.join(SRC, s), os.path.join(dst, s), dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.exe")); new += 1
print(f"{new} skills installed in {dst}" + (f", {skipped} skipped (use --force to update)" if skipped else "") + ". Start a new session to see them.")
