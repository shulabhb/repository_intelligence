"""Tests for skills/repository-intelligence/scripts/generate_codebase_context.py using synthetic fixtures only.

Run from the repository root:  python -m unittest discover -s tests -v
"""

from __future__ import annotations

import collections
import hashlib
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
import zipfile
from pathlib import Path
from typing import Dict, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
GENERATOR = REPO_ROOT / "skills" / "repository-intelligence" / "scripts" / "generate_codebase_context.py"
OUT = "docs/codebase-context"

# Fake credentials are assembled at runtime so this file never contains them literally.
FAKE_AWS_KEY = "AKIA" + "IOSFODNN7" + "EXAMPLE"
FAKE_GITHUB_TOKEN = "ghp" + "_" + "a1B2c3D4" * 5
HERMETIC = ["--secret-scanner", "builtin", "--mermaid-cli", "off"]

PY_APP = {
    "pyproject.toml": "[project]\nname = 'app'\n",
    "src/app/__init__.py": "from .core import run\n",
    "src/app/core.py": textwrap.dedent("""\
        import json
        import requests
        from . import util
        from .util import helper
        from app.missing import nothing


        class Base:
            pass


        class Service(Base):
            def go(self):
                return helper(1)


        def run():
            util.helper(2)
            return Service().go()


        if __name__ == "__main__":
            run()
        """),
    "src/app/util.py": "def helper(x):\n    return x\n",
    "src/app/web.py": textwrap.dedent("""\
        from .core import run


        class Router:
            def get(self, path):
                return lambda f: f


        router = Router()


        @router.get("/health?verbose=1")
        def health():
            return run()
        """),
    "src/app/broken.py": "def oops(:\n",
    "tests/test_core.py": "from app.core import run\n\n\ndef test_run():\n    assert run() == 1\n",
}


def write_tree(root: Path, files: Dict[str, str]) -> None:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "init.defaultBranch=main", "-c", "user.name=Test", "-c", "user.email=t@example.invalid",
                    "-c", "commit.gpgsign=false", *args], cwd=root, check=True, capture_output=True)


class GeneratorTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="ri-test-")
        self.tmp = Path(self._tmp.name)
        self.env = {k: v for k, v in os.environ.items() if k != "SOURCE_DATE_EPOCH"}

    def tearDown(self) -> None:
        for path in self.tmp.rglob("*"):
            if path.is_dir() and not path.is_symlink():
                path.chmod(0o755)
        self._tmp.cleanup()

    def repo(self, files: Dict[str, str], name: str = "repo", parent: Optional[Path] = None) -> Path:
        root = (parent or self.tmp) / name
        root.mkdir(parents=True)
        write_tree(root, files)
        return root

    def run_gen(self, root: Path, *args: str, hermetic: bool = True,
                env: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
        cmd = [sys.executable, str(GENERATOR), "--root", str(root), *(HERMETIC if hermetic else []), *args]
        return subprocess.run(cmd, capture_output=True, text=True, env=env or self.env)

    def manifest(self, root: Path) -> dict:
        return json.loads((root / OUT / "manifest.json").read_text(encoding="utf-8"))

    def outputs(self, root: Path) -> Dict[str, bytes]:
        base = root / OUT
        return {p.relative_to(base).as_posix(): p.read_bytes() for p in sorted(base.rglob("*")) if p.is_file()}

    def check(self, manifest: dict, name: str) -> dict:
        return next(c for c in manifest["validation"]["checks"] if c["name"] == name)

    def fake_tool(self, name: str, body: str) -> Dict[str, str]:
        bindir = self.tmp / "bin"
        bindir.mkdir(exist_ok=True)
        script = bindir / name
        script.write_text(f"#!{sys.executable}\n" + textwrap.dedent(body), encoding="utf-8")
        script.chmod(0o755)
        return dict(self.env, PATH=f"{bindir}{os.pathsep}{self.env.get('PATH', '')}")

    def path_without(self, *tools: str) -> Dict[str, str]:
        dirs = [d for d in self.env.get("PATH", "").split(os.pathsep)
                if d and not any((Path(d) / t).exists() for t in tools)]
        return dict(self.env, PATH=os.pathsep.join(dirs))


class EmptyAndScaffoldTests(GeneratorTestCase):
    def test_empty_directory_produces_no_fabricated_facts(self) -> None:
        root = self.repo({})
        proc = self.run_gen(root, "--no-vcs")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        manifest = self.manifest(root)
        self.assertEqual(manifest["mode"], "foundation")
        self.assertEqual(manifest["depth"], "minimal")
        self.assertEqual(manifest["analysis"]["included_file_count"], 0)
        self.assertIsNone(manifest["source"]["commit"])
        self.assertEqual(manifest["source"]["input_fingerprint_sha256"], hashlib.sha256(b"").hexdigest())
        state = (root / OUT / "current-state.md").read_text()
        self.assertIn("No eligible files were found", state)
        self.assertNotIn("Python static analysis", state)
        self.assertEqual(sorted(self.outputs(root)),
                         ["README.md", "architecture.md", "current-state.md", "manifest.json", "repository-tree.txt"])

    @unittest.skipIf(shutil.which("git") is None, "git not installed")
    def test_unborn_git_repository(self) -> None:
        root = self.repo({"README.md": "# idea\n"})
        git(root, "init")
        proc = self.run_gen(root, "--zip")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        source = self.manifest(root)["source"]
        self.assertEqual((source["vcs"], source["commit"], source["commit_state"]), ("git", None, "unborn"))
        self.assertTrue(any("unborn-" in p.name for p in (root / "exports").iterdir()))


class DeterminismTests(GeneratorTestCase):
    def test_repeated_runs_are_byte_identical(self) -> None:
        root = self.repo(PY_APP)
        for _ in range(2):
            self.assertIn(self.run_gen(root, "--no-vcs", "--depth", "full").returncode, (0,))
        first = self.outputs(root)
        self.assertEqual(self.run_gen(root, "--no-vcs", "--depth", "full").returncode, 0)
        self.assertEqual(first, self.outputs(root))

    def test_identical_inputs_in_different_locations_match(self) -> None:
        env = dict(self.env, SOURCE_DATE_EPOCH="1700000000")
        roots = [self.repo(PY_APP, parent=self.tmp / side) for side in ("a", "b")]
        for root in roots:
            proc = self.run_gen(root, "--no-vcs", "--depth", "standard", "--zip", env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.outputs(roots[0]), self.outputs(roots[1]))
        zips = [next((r / "exports").iterdir()).read_bytes() for r in roots]
        self.assertEqual(zips[0], zips[1])

    def test_check_reports_drift_without_writing(self) -> None:
        root = self.repo(PY_APP)
        self.run_gen(root, "--no-vcs")
        self.assertEqual(self.run_gen(root, "--no-vcs", "--check").returncode, 0)
        before = self.outputs(root)
        (root / "src/app/util.py").write_text("def helper(x):\n    return x + 1\n")
        proc = self.run_gen(root, "--no-vcs", "--check")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("manifest.json", proc.stdout)
        self.assertEqual(before, self.outputs(root))


class ExclusionTests(GeneratorTestCase):
    def test_sensitive_generated_and_unsafe_files_are_excluded(self) -> None:
        outside = self.tmp / "outside.py"
        outside.write_text("SECRET_OUTSIDE = 1\n")
        root = self.repo({
            "app.py": "print('ok')\n",
            ".env": "TOKEN=abc\n",
            ".env.example": "TOKEN=\n",
            "id_rsa": "not a key\n",
            "certs/server.pem": "pem\n",
            "node_modules/lib/index.js": "x\n",
            ".venv/lib/site.py": "x\n",
            "build/out.js": "x\n",
            "logs/app.log": "x\n",
            "data/customers.csv": "a,b\n",
            "package-lock.json": "{}\n",
            "legacy/old.py": "x = 1\n",
            "big.py": "x = 1\n" * 50,
            ".DS_Store": "junk",
            "nested/.git/HEAD": "ref: refs/heads/main\n",
            "nested/inner.py": "x = 1\n",
            ".agents/skills/some-skill/helper.py": "x = 1\n",
            ".claude/settings.json": "{}\n",
            OUT + "/generator-config.json": json.dumps({"max_file_bytes": 100}),
        })
        (root / "binary.py").write_bytes(b"x = 1\0\0\0")
        (root / "link.py").symlink_to(outside)
        (root / "linkdir").symlink_to(self.tmp)
        proc = self.run_gen(root, "--no-vcs", "--depth", "standard", "--exclude", "legacy/*")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        manifest = self.manifest(root)
        graph = json.loads((root / OUT / "codebase-graph.json").read_text())
        included = {n["path"] for n in graph["nodes"] if n["kind"] == "file"}
        self.assertEqual(included, {"app.py"})
        reasons = manifest["analysis"]["excluded_counts_by_reason"]
        for reason in ("secret_bearing", "dependencies", "build_output", "runtime_data", "data_file",
                       "lockfile", "repository_exclusion", "too_large", "binary_content", "symlink",
                       "os_artifact", "nested_repository", "agent_tooling"):
            self.assertIn(reason, reasons)
        blob = b"".join(self.outputs(root).values())
        for needle in (b"SECRET_OUTSIDE", b"TOKEN", str(self.tmp).encode()):
            self.assertNotIn(needle, blob)

    @unittest.skipIf(shutil.which("git") is None, "git not installed")
    def test_gitignored_files_are_not_listed(self) -> None:
        root = self.repo({"app.py": "x = 1\n", "scratch/notes.py": "x = 2\n", ".gitignore": "scratch/\nexports/\n"})
        git(root, "init")
        self.run_gen(root)
        tree = (root / OUT / "repository-tree.txt").read_text()
        self.assertIn("app.py", tree)
        self.assertNotIn("notes.py", tree)


class SecretTests(GeneratorTestCase):
    def test_source_secrets_are_counted_but_never_copied(self) -> None:
        root = self.repo({"config.py": f'AWS_KEY = "{FAKE_AWS_KEY}"\n'})
        proc = self.run_gen(root, "--no-vcs", "--depth", "standard", "--zip")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        findings = self.manifest(root)["analysis"]["secret_findings_in_sources"]
        self.assertEqual(findings["by_rule"], {"aws-access-key-id": 1})
        self.assertIn("config.py:1 aws-access-key-id", proc.stderr)
        self.assertNotIn(FAKE_AWS_KEY, proc.stdout + proc.stderr)
        self.assertNotIn(FAKE_AWS_KEY.encode(), b"".join(self.outputs(root).values()))
        with zipfile.ZipFile(next((root / "exports").iterdir())) as z:
            self.assertFalse(any(FAKE_AWS_KEY.encode() in z.read(n) for n in z.namelist()))

    def test_secret_in_curated_doc_blocks_export(self) -> None:
        root = self.repo({"app.py": "x = 1\n"})
        self.run_gen(root, "--no-vcs")
        arch = root / OUT / "architecture.md"
        arch.write_text(arch.read_text() + f"\nDeploy token: {FAKE_GITHUB_TOKEN}\n")
        proc = self.run_gen(root, "--no-vcs", "--zip")
        self.assertEqual(proc.returncode, 3)
        self.assertFalse((root / "exports").exists())
        self.assertEqual(self.check(self.manifest(root), "secret_scan_builtin")["status"], "fail")
        self.assertNotIn(FAKE_GITHUB_TOKEN, proc.stdout + proc.stderr + (root / OUT / "manifest.json").read_text())

    def test_allow_marker_suppresses_verified_false_positive(self) -> None:
        root = self.repo({"app.py": "x = 1\n"})
        self.run_gen(root, "--no-vcs")
        arch = root / OUT / "architecture.md"
        arch.write_text(arch.read_text() + f"\nExample only: {FAKE_GITHUB_TOKEN} <!-- ri-allow-secret -->\n")
        self.assertEqual(self.run_gen(root, "--no-vcs", "--zip").returncode, 0)

    def test_absolute_user_paths_in_outputs_are_flagged(self) -> None:
        root = self.repo({"app.py": "x = 1\n"})
        self.run_gen(root, "--no-vcs")
        arch = root / OUT / "architecture.md"
        arch.write_text(arch.read_text() + "\nCloned at /Users/alice/work/app\n")
        self.assertEqual(self.run_gen(root, "--no-vcs", "--zip").returncode, 3)

    def test_gitleaks_integration_pass_fail_and_missing(self) -> None:
        env = self.fake_tool("gitleaks", """\
            import json, os, sys
            args = sys.argv[1:]
            report = args[args.index("--report-path") + 1]
            stage = args[1] if args[0] == "dir" else args[args.index("--source") + 1]
            leaks = []
            if os.environ.get("FAKE_LEAK"):
                leaks = [{"RuleID": "fake-rule", "File": os.path.join(stage, "architecture.md"), "StartLine": 3}]
            open(report, "w").write(json.dumps(leaks))
            sys.exit(1 if leaks else 0)
            """)
        root = self.repo({"app.py": "x = 1\n"})
        args = ["--no-vcs", "--secret-scanner", "gitleaks", "--mermaid-cli", "off"]
        self.assertEqual(self.run_gen(root, *args, hermetic=False, env=env).returncode, 0)
        self.assertEqual(self.check(self.manifest(root), "secret_scan_gitleaks")["status"], "pass")
        proc = self.run_gen(root, *args, "--zip", hermetic=False, env=dict(env, FAKE_LEAK="1"))
        self.assertEqual(proc.returncode, 3)
        detail = self.check(self.manifest(root), "secret_scan_gitleaks")["detail"]
        self.assertIn("architecture.md:3 fake-rule", detail)
        missing = self.run_gen(root, *args, hermetic=False, env=self.path_without("gitleaks"))
        self.assertEqual(self.check(self.manifest(root), "secret_scan_gitleaks")["status"], "fail")
        self.assertEqual(missing.returncode, 0)
        self.run_gen(root, "--no-vcs", "--mermaid-cli", "off", hermetic=False, env=self.path_without("gitleaks"))
        manifest = self.manifest(root)
        self.assertEqual(self.check(manifest, "secret_scan_gitleaks")["status"], "skipped")
        self.assertEqual(manifest["validation"]["status"], "partial")


class MermaidTests(GeneratorTestCase):
    def test_missing_cli_is_skipped_not_passed(self) -> None:
        root = self.repo(PY_APP)
        self.run_gen(root, "--no-vcs", "--depth", "standard", "--secret-scanner", "builtin",
                     hermetic=False, env=self.path_without("mmdc"))
        manifest = self.manifest(root)
        self.assertEqual(self.check(manifest, "mermaid_structure")["status"], "pass")
        self.assertEqual(self.check(manifest, "mermaid_cli")["status"], "skipped")
        self.assertNotEqual(manifest["validation"]["status"], "pass")

    def test_cli_required_and_present(self) -> None:
        root = self.repo(PY_APP)
        base = ["--no-vcs", "--depth", "standard", "--secret-scanner", "builtin"]
        self.run_gen(root, *base, "--mermaid-cli", "required", hermetic=False, env=self.path_without("mmdc"))
        self.assertEqual(self.check(self.manifest(root), "mermaid_cli")["status"], "fail")
        env = self.fake_tool("mmdc", "import sys\nsys.exit(0)\n")
        self.run_gen(root, *base, "--mermaid-cli", "required", hermetic=False, env=env)
        self.assertEqual(self.check(self.manifest(root), "mermaid_cli")["status"], "pass")

    def test_malformed_curated_diagram_fails_structure_check(self) -> None:
        root = self.repo(PY_APP)
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        (root / OUT / "diagrams/system-architecture.mmd").write_text("flowchart LR\n  a[\"unclosed --> b\n")
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        manifest = self.manifest(root)
        self.assertEqual(self.check(manifest, "mermaid_structure")["status"], "fail")
        entry = next(f for f in manifest["files"] if f["path"] == "diagrams/system-architecture.mmd")
        self.assertEqual(entry["ownership"], "curated")


class CuratedPreservationTests(GeneratorTestCase):
    def test_curated_bytes_survive_regeneration_and_generated_region_updates(self) -> None:
        root = self.repo(PY_APP)
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        arch = root / OUT / "architecture.md"
        state = root / OUT / "current-state.md"
        arch.write_bytes("# Architecture\n\nHand written. Ünïcode kept.\r\nNo trailing newline".encode())
        state.write_text(state.read_text().replace("_Unfilled._", "Debt: none recorded yet."))
        arch_before = arch.read_bytes()
        curated_tail = state.read_text().split("<!-- repository-intelligence:generated:end -->")[1]
        (root / "src/app/extra.py").write_text("def more():\n    return 2\n")
        for _ in range(2):
            self.assertEqual(self.run_gen(root, "--no-vcs", "--depth", "standard").returncode, 0)
        self.assertEqual(arch.read_bytes(), arch_before)
        text = state.read_text()
        self.assertEqual(text.split("<!-- repository-intelligence:generated:end -->")[1], curated_tail)
        self.assertIn("| python | 7 |", text)

    def test_unmanaged_files_are_not_overwritten(self) -> None:
        root = self.repo(PY_APP)
        out = root / OUT
        out.mkdir(parents=True)
        (out / "repository-tree.txt").write_text("my own notes\n")
        (out / "current-state.md").write_text("# Current state\n\nNo markers here.\n")
        proc = self.run_gen(root, "--no-vcs")
        self.assertEqual(proc.returncode, 4)
        self.assertEqual((out / "repository-tree.txt").read_text(), "my own notes\n")
        self.assertEqual((out / "current-state.md").read_text(), "# Current state\n\nNo markers here.\n")
        self.assertEqual(self.check(self.manifest(root), "ownership")["status"], "fail")

    def test_stale_detection_follows_cited_sources(self) -> None:
        root = self.repo(PY_APP)
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        arch = root / OUT / "architecture.md"
        arch.write_text("# Architecture\n\n`src/app/core.py` defines `Service`.\n")
        decisions = root / OUT / "decisions-and-drift.md"
        decisions.write_text("# Decisions\n\nNo decisions recorded.\n")
        self.assertEqual(self.run_gen(root, "--no-vcs", "--depth", "standard", "--mark-reviewed").returncode, 0)
        review = self.manifest(root)["curated_review"]
        self.assertEqual(review["status"], "reviewed")
        self.assertEqual(sorted(review["reviewed_files"]), ["architecture.md", "decisions-and-drift.md"])

        (root / "src/app/web.py").write_text("x = 1\n")
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        fresh = {f["path"]: f["freshness"] for f in self.manifest(root)["files"]}
        self.assertEqual(fresh["architecture.md"], "reviewed")
        self.assertEqual(fresh["decisions-and-drift.md"], "stale")
        self.assertEqual(fresh["security-and-reliability.md"], "template_unfilled")

        (root / "src/app/core.py").write_text("def run():\n    return 1\n")
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        manifest = self.manifest(root)
        self.assertIn("architecture.md", manifest["curated_review"]["stale_files"])
        self.assertEqual(manifest["curated_review"]["changed_inputs_since_review"]["modified"],
                         ["src/app/core.py", "src/app/web.py"])

    def test_broken_curated_reference_fails_validation(self) -> None:
        root = self.repo(PY_APP)
        self.run_gen(root, "--no-vcs")
        (root / OUT / "architecture.md").write_text("# Architecture\n\nSee `src/app/gone.py`.\n")
        self.run_gen(root, "--no-vcs")
        self.assertEqual(self.check(self.manifest(root), "curated_references")["status"], "fail")


# Gitleaks' generic-api-key rule (keyword list as published), used to keep digests from reading as credentials.
GENERIC_API_KEY = re.compile(
    r"""(?i)[\w.-]{0,50}?(?:access|auth|(?-i:[Aa]pi|API)|credential|creds|key|passw(?:or)?d|secret|token)"""
    r"""(?:[ \t\w.-]{0,20})[\s'"]{0,3}(?:=|>|:{1,3}=|\|\||:|=>|\?=|,)[\x60'"\s=]{0,5}"""
    r"""([\w.=-]{10,150}|[a-z0-9][a-z0-9+/]{11,}={0,3})(?:[\x60'"\s;]|\\[nr]|$)""")


def entropy(text: str) -> float:
    counts = collections.Counter(text)
    return -sum(n / len(text) * math.log2(n / len(text)) for n in counts.values())


class ManifestDigestTests(GeneratorTestCase):
    FILES = {**PY_APP, "src/app/api.py": "x = 1\n", "src/auth/token_store.py": "y = 2\n",
             "config/secret_rotation.md": "# Rotation\n"}

    def test_digests_are_labelled_and_not_mistaken_for_api_keys(self) -> None:
        root = self.repo(self.FILES)
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        (root / OUT / "architecture.md").write_text("# Architecture\n\n`src/app/api.py` is a stub.\n")
        self.assertEqual(self.run_gen(root, "--no-vcs", "--depth", "standard", "--mark-reviewed").returncode, 0)
        reviewed = self.manifest(root)["curated_review"]["reviewed_inputs"]
        self.assertIsInstance(reviewed, list)
        self.assertIn({"path": "src/app/api.py", "sha256": hashlib.sha256(b"x = 1\n").hexdigest()}, reviewed)
        for path in sorted((root / OUT).rglob("*.json")):
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for match in GENERIC_API_KEY.finditer(line):
                    self.assertLessEqual(entropy(match.group(1)), 3.5, f"{path.name}:{number}: {line.strip()}")

    def test_path_keyed_digests_from_schema_2_0_are_still_read(self) -> None:
        root = self.repo(self.FILES)
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        (root / OUT / "architecture.md").write_text("# Architecture\n\n`src/app/api.py` is a stub.\n")
        self.run_gen(root, "--no-vcs", "--depth", "standard", "--mark-reviewed")
        manifest_path = root / OUT / "manifest.json"
        manifest = self.manifest(root)
        review = manifest["curated_review"]
        review["reviewed_inputs"] = {e["path"]: e["sha256"] for e in review["reviewed_inputs"]}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        (root / "src/app/api.py").write_text("x = 2\n")
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        review = self.manifest(root)["curated_review"]
        self.assertEqual(review["changed_inputs_since_review"]["modified"], ["src/app/api.py"])
        self.assertEqual(review["stale_files"], ["architecture.md"])
        self.assertIsInstance(review["reviewed_inputs"], list)


class AgentSnapshotAdoptionTests(GeneratorTestCase):
    """A snapshot written by an agent without tooling must be adoptable by the generator."""

    def test_generator_takes_over_agent_snapshot_without_conflicts(self) -> None:
        agent_files = {
            OUT + "/manifest.json": json.dumps({
                "generator": "repository-intelligence", "producer": "agent", "schema_version": "2.0",
                "mode": "discovery", "depth": "minimal",
                "source": {"vcs": "none", "commit": None, "input_fingerprint_sha256": None},
                "curated_review": {"status": "reviewed", "reviewed_source_commit": None, "stale_files": []},
                "files": [], "validation": {"status": "partial", "checks": []},
            }),
            OUT + "/repository-tree.txt": "# Generated by repository-intelligence. Do not edit; regenerate instead.\n.\n",
            OUT + "/architecture.md": "# Architecture\n\nAgent analysis of `src/app/core.py`.\n",
            OUT + "/current-state.md": ("# Current state\n\n<!-- repository-intelligence:generated:start -->\n"
                                        "Agent inventory.\n<!-- repository-intelligence:generated:end -->\n\n"
                                        "## Feature status\n\nAgent-written.\n"),
            OUT + "/README.md": ("# Codebase context\n\n<!-- repository-intelligence:generated:start -->\n"
                                 "Agent status.\n<!-- repository-intelligence:generated:end -->\n\nAgent notes.\n"),
            OUT + "/diagrams/components.mmd": "flowchart LR\n  a[\"app\"] -.-> b[\"util\"]\n",
        }
        root = self.repo(dict(PY_APP, **agent_files))
        arch_before = (root / OUT / "architecture.md").read_bytes()
        proc = self.run_gen(root, "--no-vcs", "--depth", "standard")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        manifest = self.manifest(root)
        self.assertEqual(manifest["producer"], "script")
        self.assertEqual(manifest["analysis"]["ownership_conflicts"], [])
        self.assertEqual(manifest["curated_review"]["status"], "unreviewed")
        self.assertEqual((root / OUT / "architecture.md").read_bytes(), arch_before)
        self.assertTrue((root / OUT / "current-state.md").read_text().endswith("## Feature status\n\nAgent-written.\n"))
        self.assertTrue((root / OUT / "README.md").read_text().endswith("Agent notes.\n"))
        self.assertNotIn("Agent inventory.", (root / OUT / "current-state.md").read_text())
        entry = next(f for f in manifest["files"] if f["path"] == "diagrams/components.mmd")
        self.assertEqual(entry["ownership"], "curated")
        self.assertEqual(self.check(manifest, "mermaid_structure")["status"], "pass")


class ZipTests(GeneratorTestCase):
    def test_zip_contents_match_manifest_and_contain_no_source(self) -> None:
        root = self.repo(PY_APP)
        proc = self.run_gen(root, "--no-vcs", "--depth", "standard", "--zip")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        archive = next((root / "exports").iterdir())
        self.assertRegex(archive.name, r"^repo-codebase-context-nogit-[0-9a-f]{8}\.zip$")
        manifest = self.manifest(root)
        with zipfile.ZipFile(archive) as z:
            self.assertIsNone(z.testzip())
            names = z.namelist()
            self.assertEqual(len(names), len(set(names)))
            self.assertTrue(all(n.startswith("codebase-context/") and ".." not in n for n in names))
            self.assertFalse(any(n.endswith(".py") for n in names))
            rels = {n[len("codebase-context/"):] for n in names}
            self.assertEqual(rels, {f["path"] for f in manifest["files"]} | {"manifest.json"})
            for entry in manifest["files"]:
                data = z.read("codebase-context/" + entry["path"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
            self.assertEqual(json.loads(z.read("codebase-context/manifest.json")), manifest)
            self.assertNotIn(b"def helper", b"".join(z.read(n) for n in names))

    def test_existing_different_export_is_not_overwritten_silently(self) -> None:
        root = self.repo(PY_APP)
        self.assertEqual(self.run_gen(root, "--no-vcs", "--zip").returncode, 0)
        self.assertEqual(self.run_gen(root, "--no-vcs", "--zip").returncode, 0)
        arch = root / OUT / "architecture.md"
        arch.write_text("# Architecture\n\nUpdated.\n")
        self.assertEqual(self.run_gen(root, "--no-vcs", "--zip").returncode, 3)
        self.assertEqual(self.run_gen(root, "--no-vcs", "--zip", "--replace-export").returncode, 0)


class SafetyTests(GeneratorTestCase):
    def test_output_outside_root_is_refused(self) -> None:
        root = self.repo(PY_APP)
        for bad in ("../escape", str(self.tmp / "abs"), ".git/x", "."):
            proc = self.run_gen(root, "--no-vcs", "--output", bad)
            self.assertEqual(proc.returncode, 2, bad)
        self.assertFalse((self.tmp / "escape").exists())
        self.assertFalse((self.tmp / "abs").exists())

    def test_symlinked_output_is_refused(self) -> None:
        root = self.repo(PY_APP)
        (root / "docs").mkdir()
        (root / "docs/codebase-context").symlink_to(self.tmp)
        self.assertEqual(self.run_gen(root, "--no-vcs").returncode, 2)

    @unittest.skipIf(os.name == "nt" or os.geteuid() == 0, "permission semantics differ")
    def test_unwritable_output_fails_without_manifest(self) -> None:
        root = self.repo(PY_APP)
        (root / "docs").mkdir()
        (root / "docs").chmod(stat.S_IRUSR | stat.S_IXUSR)
        proc = self.run_gen(root, "--no-vcs")
        self.assertEqual(proc.returncode, 2)
        self.assertFalse((root / OUT / "manifest.json").exists())


class AnalysisTests(GeneratorTestCase):
    def test_python_relationships_routes_and_failures(self) -> None:
        root = self.repo(PY_APP)
        self.assertEqual(self.run_gen(root, "--no-vcs", "--depth", "standard").returncode, 0)
        graph = json.loads((root / OUT / "codebase-graph.json").read_text())
        edges = {(e["source"], e["type"], e["target"]) for e in graph["edges"]}
        core, util, web = "src/app/core.py", "src/app/util.py", "src/app/web.py"
        self.assertIn((f"file:{core}", "imports", f"file:{util}"), edges)
        self.assertIn((f"py:{core}::Service.go", "calls", f"py:{util}::helper"), edges)
        self.assertIn((f"py:{core}::run", "calls", f"py:{util}::helper"), edges)
        self.assertIn((f"py:{core}::Service", "inherits", f"py:{core}::Base"), edges)
        routes = [n for n in graph["nodes"] if n["kind"] == "route"]
        self.assertEqual([r["symbol"] for r in routes], ["GET /health"])
        self.assertEqual([(u["target"], u["reason"]) for u in graph["unresolved"]],
                         [("app.missing", "module_not_found")])
        external = {m["name"]: m["classification"] for m in graph["external_modules"]}
        if sys.version_info >= (3, 10):
            self.assertEqual(external.get("json"), "stdlib")
            self.assertEqual(external.get("requests"), "third_party")
        else:
            self.assertEqual(external.get("requests"), "unclassified")
        manifest = self.manifest(root)
        self.assertEqual([f["path"] for f in manifest["analysis"]["parse_failures"]], ["src/app/broken.py"])
        self.assertIn("`/health`", (root / OUT / "api-map.md").read_text())
        ids = [n["id"] for n in graph["nodes"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_namespace_subpackage_inside_regular_package(self) -> None:
        root = self.repo({
            "src/pkg/__init__.py": "",
            "src/pkg/helpers.py": "def h():\n    return 1\n",
            "src/pkg/sansio/app.py": "from ..helpers import h\nfrom pkg.sansio import extra\n",
            "src/pkg/sansio/extra.py": "x = 1\n",
            "src/pkg/app.py": "from .sansio.app import h\n",
        })
        self.run_gen(root, "--no-vcs", "--depth", "standard")
        graph = json.loads((root / OUT / "codebase-graph.json").read_text())
        edges = {(e["source"], e["target"]) for e in graph["edges"] if e["type"] == "imports"}
        self.assertIn(("file:src/pkg/sansio/app.py", "file:src/pkg/helpers.py"), edges)
        self.assertIn(("file:src/pkg/sansio/app.py", "file:src/pkg/sansio/extra.py"), edges)
        self.assertIn(("file:src/pkg/app.py", "file:src/pkg/sansio/app.py"), edges)
        self.assertEqual(graph["unresolved"], [])

    def test_typescript_is_inventory_only(self) -> None:
        root = self.repo({
            "package.json": '{"name": "web"}\n',
            "src/index.ts": "import { a } from './a';\nexport const b = a + 1;\n",
            "src/a.ts": "export const a = 1;\n",
            "src/a.test.ts": "test('a', () => {});\n",
        })
        self.assertEqual(self.run_gen(root, "--no-vcs", "--depth", "standard").returncode, 0)
        graph = json.loads((root / OUT / "codebase-graph.json").read_text())
        self.assertEqual(graph["edges"], [])
        coverage = {c["language"]: c["analysis"] for c in graph["coverage"]}
        self.assertEqual(coverage["typescript"], "inventory_only")
        state = (root / OUT / "current-state.md").read_text()
        self.assertNotIn("Python static analysis", state)
        self.assertIn("`src/a.test.ts`", state)
        self.assertFalse((root / OUT / "diagrams/component-dependencies.mmd").exists())
        self.assertTrue(self.manifest(root)["analysis"]["omitted_outputs"])


@unittest.skipIf(shutil.which("git") is None, "git not installed")
class GitTests(GeneratorTestCase):
    def test_commit_dirty_state_and_export_name(self) -> None:
        root = self.repo(dict(PY_APP, **{".gitignore": "exports/\n"}))
        git(root, "init")
        git(root, "add", "-A")
        git(root, "commit", "-m", "init")
        self.assertEqual(self.run_gen(root, "--zip").returncode, 0)
        source = self.manifest(root)["source"]
        self.assertEqual(len(source["commit"]), 40)
        self.assertFalse(source["dirty"], "snapshot outputs must not make the tree dirty")
        name = next((root / "exports").iterdir()).name
        self.assertIn(f"-codebase-context-{source['commit'][:7]}.zip", name)

        (root / "src/app/util.py").write_text("def helper(x):\n    return 0\n")
        (root / "new_private_name.py").write_text("x = 1\n")
        self.run_gen(root)
        source = self.manifest(root)["source"]
        self.assertTrue(source["dirty"])
        self.assertEqual(source["dirty_scope_summary"], {"modified": 1, "untracked": 1})
        self.assertNotIn("new_private_name", json.dumps(source))


class ExampleSnapshotTests(unittest.TestCase):
    def test_checked_in_example_is_current(self) -> None:
        example = REPO_ROOT / "examples" / "inventory-service"
        manifest = json.loads((example / OUT / "manifest.json").read_text(encoding="utf-8"))
        running = f"{sys.version_info.major}.{sys.version_info.minor}"
        if manifest["tooling"]["python"] != running:
            self.skipTest(f"example was generated with Python {manifest['tooling']['python']}, running {running}")
        proc = subprocess.run([sys.executable, str(GENERATOR), "--root", str(example), "--no-vcs",
                               "--depth", "standard", "--check", *HERMETIC], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(manifest["curated_review"]["status"], "reviewed")


if __name__ == "__main__":
    unittest.main()
