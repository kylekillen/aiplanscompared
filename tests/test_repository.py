"""Repository checks (standard library unittest).  Run with `make test` (or: python -m unittest discover -s tests).

1. The verifier passes on the committed content (and on site/build if it was built).
2. No term removed from the review appears in any tracked file (hashed list in site/forbidden_terms.json).
3. No secrets, tokens, private keys or absolute home-directory paths in any tracked file.
4. The committed quote-check records agree with results.json.
5. Every source file a quote check names is listed in sources/MANIFEST.json.
6. The CI workflow keeps its safety properties: pull_request (never pull_request_target), read-only token, no secrets.
"""
import json, os, re, subprocess, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "site"))


def tracked_files():
    """Files git tracks (or, outside a git checkout, every file except build output and environments)."""
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode()
        files = [f for f in out.split("\0") if f]
        if files: return files
    except Exception:
        pass
    skip = {".git", ".venv", "__pycache__", "build", "audio-cache"}
    res = []
    for d, dirs, fs in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in skip]
        res += [os.path.relpath(os.path.join(d, f), ROOT) for f in fs]
    return res


def load(*parts):
    with open(os.path.join(ROOT, *parts)) as f:
        return json.load(f)


def read_text(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return f.read().decode("utf-8", errors="ignore")


TEXT = (".py", ".md", ".json", ".txt", ".yml", ".yaml", ".html", ".js", ".css", ".csv", ".toml", ".cfg", "Makefile", "LICENSE", "CODEOWNERS")


# The owner's ruling (8 December 2026): the copyright holder is named in the license files, and only there.  This exact phrase in
# these three files is the one exception to the removed-terms check; anywhere else the name still fails the test.
HOLDER = re.search(r"Copyright \(c\) \d{4} (.+)", open(os.path.join(ROOT, "LICENSE")).read()).group(1).strip()   # the holder named in LICENSE
HOLDER_FILES = {"LICENSE", "LICENSE-TEXT-AND-DATA.md", "LICENSING.md"}


class Repository(unittest.TestCase):
    def test_verifier_passes(self):
        env = dict(os.environ, SITE_AUDIO=os.environ.get("SITE_AUDIO", "0"))
        r = subprocess.run([sys.executable, os.path.join(ROOT, "site", "verify_site_data.py")], cwd=ROOT, env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-2000:])
        self.assertIn("PASS", r.stdout)

    def test_no_removed_terms_anywhere(self):
        import forbidden
        hits = []
        for rel in tracked_files():
            if not rel.endswith(TEXT): continue
            txt = read_text(rel)
            if rel in HOLDER_FILES: txt = txt.replace(HOLDER, " " * len(HOLDER))
            for h in forbidden.scan_text(txt):
                hits.append(f"{rel}: {h['kind']} at {h['offset']}: ...{h['context']}...")
        self.assertEqual(hits, [], "\n".join(hits[:50]))

    def test_no_secrets_or_private_paths(self):
        pats = [
            (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
            (r"\bAKIA[0-9A-Z]{16}\b", "AWS access key"),
            (r"\bgh[pousr]_[A-Za-z0-9]{36,}\b", "GitHub token"),
            (r"\bsk-[A-Za-z0-9_-]{20,}\b", "API secret key"),
            (r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b", "Slack token"),
            (r"\bAIza[0-9A-Za-z_-]{35}\b", "Google API key"),
            (r"(?i)\b(api[_-]?key|secret|password|passwd|token)\b\s*[:=]\s*['\"][^'\"\s]{8,}['\"]", "credential assignment"),
            (r"/Users/[A-Za-z0-9._-]+/", "macOS home path"),
            (r"/home/[a-z][a-z0-9_-]+/", "Linux home path"),
            (r"[A-Za-z]:\\\\Users\\\\", "Windows home path"),
            (r"\btailnet\b|\.ts\.net\b", "private network host"),
        ]
        hits = []
        for rel in tracked_files():
            if not rel.endswith(TEXT) or rel.endswith("test_repository.py"): continue
            t = read_text(rel)
            for p, why in pats:
                m = re.search(p, t)
                if m: hits.append(f"{rel}: {why}: {t[max(0, m.start()-30):m.end()+10]!r}")
        self.assertEqual(hits, [], "\n".join(hits))

    def test_quote_checks_match_results(self):
        res = load("paper", "results.json")["site"]["sources_read"]
        rc = load("sources", "read_checks.json")["checks"]
        self.assertEqual(set(res), set(rc))
        for k, v in res.items():
            self.assertEqual(v, {a: b for a, b in rc[k].items() if a != "saved_sha256"}, k)
            self.assertTrue(v["found_in_saved_text"], f"{k}: pattern not found in its source")

    def test_manifest_covers_every_checked_file(self):
        man = load("sources", "MANIFEST.json")
        entries = man["sources"] if isinstance(man, dict) and "sources" in man else man
        listed = set()
        for e in entries:
            for key in ("saved_file", "saved_files"):
                v = e.get(key)
                if isinstance(v, str): listed.add(v)
                elif isinstance(v, list): listed.update(v)
        rc = load("sources", "read_checks.json")["checks"]
        missing = sorted({v["file"][len("sources/"):] for v in rc.values() if v["file"][len("sources/"):] not in listed and v["file"] not in listed})
        self.assertEqual(missing, [], f"quote checks name files not in sources/MANIFEST.json: {missing}")

    def test_ci_is_safe_for_outside_pull_requests(self):
        wf_dir = os.path.join(ROOT, ".github", "workflows")
        for f in os.listdir(wf_dir):
            with open(os.path.join(wf_dir, f)) as fh:
                t = fh.read()
            body = "\n".join(l for l in t.splitlines() if not l.lstrip().startswith("#"))
            self.assertNotIn("pull_request_target", body, f)
            self.assertNotIn("secrets.", body, f)
            self.assertRegex(body, r"(?m)^permissions:\s*\n\s+contents:\s*read\s*$", f)
            self.assertNotRegex(body, r"(?m):\s*write\s*$", f)
            for m in re.finditer(r"uses:\s*(\S+)", body):
                self.assertRegex(m.group(1), r"@[0-9a-f]{40}$", f"{f}: action not pinned to a commit: {m.group(1)}")


if __name__ == "__main__":
    unittest.main()
