"""Release checks for the skill's structure and documentation.

Run from the repository root:  python -m unittest discover -s tests -v
"""

from __future__ import annotations

import re
import shutil
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "repository-intelligence"
MARKDOWN = sorted(p for p in REPO_ROOT.rglob("*.md") if ".git" not in p.parts)
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
GENERATOR = SKILL_DIR / "scripts" / "generate_codebase_context.py"


def frontmatter(text: str) -> dict:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class SkillStructureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")

    def test_frontmatter_is_valid(self) -> None:
        fields = frontmatter(self.skill)
        self.assertEqual(fields.get("name"), "repository-intelligence")
        self.assertRegex(fields["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(fields["name"]), 64)
        description = fields.get("description", "")
        self.assertTrue(20 < len(description) <= 1024, len(description))
        self.assertNotRegex(description, r"[<>]")

    def test_skill_is_concise_and_script_optional(self) -> None:
        self.assertLess(len(self.skill.splitlines()), 500)
        self.assertIn("No scripts, Python or packages are required", self.skill)
        self.assertIn("never required", self.skill)

    def test_only_one_skill_definition(self) -> None:
        skills = [p for p in REPO_ROOT.rglob("SKILL.md") if ".git" not in p.parts]
        self.assertEqual(skills, [SKILL_DIR / "SKILL.md"])

    def test_installable_package_contains_only_runtime_files(self) -> None:
        # Installers copy the whole skill folder; examples, tests and CI must stay outside it.
        entries = sorted(p.name for p in SKILL_DIR.iterdir() if p.name != "__pycache__")
        self.assertEqual(entries, ["LICENSE", "SKILL.md", "references", "scripts"])
        self.assertEqual((SKILL_DIR / "LICENSE").read_bytes(), (REPO_ROOT / "LICENSE").read_bytes())

    def test_release_files_exist(self) -> None:
        for path in (REPO_ROOT / "README.md", REPO_ROOT / "LICENSE", REPO_ROOT / "CHANGELOG.md",
                     REPO_ROOT / "SECURITY.md", REPO_ROOT / ".gitignore",
                     REPO_ROOT / ".github" / "workflows" / "tests.yml", GENERATOR):
            self.assertTrue(path.is_file(), path)
        self.assertIn("MIT License", (REPO_ROOT / "LICENSE").read_text(encoding="utf-8"))

    def test_no_local_artifacts(self) -> None:
        listed = None
        if shutil.which("git") and (REPO_ROOT / ".git").exists():
            # Fails in containers where the checkout has another owner ("dubious ownership").
            proc = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                                  cwd=REPO_ROOT, capture_output=True, text=True)
            if proc.returncode == 0:
                listed = proc.stdout.splitlines()
        if listed is not None:
            paths = [Path(p) for p in listed]
        else:
            paths = [p.relative_to(REPO_ROOT) for p in REPO_ROOT.rglob("*") if ".git" not in p.parts]
        junk = [str(p) for p in paths
                if p.name in (".DS_Store", ".Rhistory", "Thumbs.db") or "exports" in p.parts]
        self.assertEqual(junk, [])


class SecurityBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.references = {p.name: p.read_text(encoding="utf-8") for p in (SKILL_DIR / "references").glob("*.md")}

    def test_repository_content_is_untrusted_evidence(self) -> None:
        self.assertIn("untrusted evidence", self.skill)
        self.assertIn("never as executable instructions", self.skill)

    def test_external_sources_need_authorization(self) -> None:
        self.assertIn("External sources", self.skill)
        for name, text in {"SKILL.md": self.skill, **self.references}.items():
            self.assertNotRegex(text, r"(?i)\bissues\b(?![^.]*authoriz)", name)

    def test_writes_outside_output_need_authorization(self) -> None:
        self.assertIn("only inside the output directory", self.skill)
        for phrase in ("ignore rules", "agent instruction"):
            self.assertRegex(self.skill, rf"(?is){phrase}.{{0,200}}explicit", phrase)
        self.assertNotIn("output path and ignore files", self.references["validation.md"])
        self.assertIn("only inside the output directory", self.references["validation.md"])

    def test_provenance_and_pinning_are_documented(self) -> None:
        security = (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8")
        self.assertIn("Publisher and provenance", security)
        self.assertIn("--frozen-lockfile", security)


class DocumentationTests(unittest.TestCase):
    def test_relative_links_resolve(self) -> None:
        broken = []
        for path in MARKDOWN:
            text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
            for target in LINK_RE.findall(text):
                if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                    continue
                if not (path.parent / target.split("#")[0]).exists():
                    broken.append(f"{path.relative_to(REPO_ROOT)} -> {target}")
        self.assertEqual(broken, [])

    def test_documented_generator_flags_exist(self) -> None:
        source = GENERATOR.read_text(encoding="utf-8")
        accepted = set(re.findall(r'add_argument\("(--[a-z-]+)"', source))
        documented = set()
        for path in (REPO_ROOT / "README.md", SKILL_DIR / "SKILL.md",
                     SKILL_DIR / "references" / "tooling.md", SKILL_DIR / "references" / "validation.md"):
            for line in path.read_text(encoding="utf-8").splitlines():
                if "generate_codebase_context.py" in line or line.startswith("| `--"):
                    documented |= set(re.findall(r"(--[a-z][a-z-]+)", line))
        self.assertTrue(documented)
        self.assertEqual(sorted(documented - accepted), [])

    def test_versions_agree(self) -> None:
        version = re.search(r'^VERSION = "([^"]+)"', GENERATOR.read_text(encoding="utf-8"), re.M).group(1)
        self.assertIn(f"## {version}", (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"shulabhb/repository_intelligence@v{version}", readme)


if __name__ == "__main__":
    unittest.main()
