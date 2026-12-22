"""Release checks for the skill's structure and documentation.

Run from the skill root:  python -m unittest discover -s tests -v
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = sorted(p for p in SKILL_ROOT.rglob("*.md") if ".git" not in p.parts)
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")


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
        self.skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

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
        skills = [p for p in SKILL_ROOT.rglob("SKILL.md") if ".git" not in p.parts]
        self.assertEqual(skills, [SKILL_ROOT / "SKILL.md"])

    def test_release_files_exist(self) -> None:
        for name in ("README.md", "LICENSE", "CHANGELOG.md", ".gitignore",
                     ".github/workflows/tests.yml", "scripts/generate_codebase_context.py"):
            self.assertTrue((SKILL_ROOT / name).is_file(), name)
        self.assertIn("MIT License", (SKILL_ROOT / "LICENSE").read_text(encoding="utf-8"))

    def test_no_local_artifacts(self) -> None:
        junk = [p for p in SKILL_ROOT.rglob("*")
                if p.name in (".DS_Store", ".Rhistory", "Thumbs.db") or p.name == "exports"]
        self.assertEqual(junk, [])


class DocumentationTests(unittest.TestCase):
    def test_relative_links_resolve(self) -> None:
        broken = []
        for path in MARKDOWN:
            text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
            for target in LINK_RE.findall(text):
                if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                    continue
                if not (path.parent / target.split("#")[0]).exists():
                    broken.append(f"{path.relative_to(SKILL_ROOT)} -> {target}")
        self.assertEqual(broken, [])

    def test_documented_generator_flags_exist(self) -> None:
        source = (SKILL_ROOT / "scripts" / "generate_codebase_context.py").read_text(encoding="utf-8")
        accepted = set(re.findall(r'add_argument\("(--[a-z-]+)"', source))
        documented = set()
        for name in ("README.md", "SKILL.md", "references/tooling.md", "references/validation.md"):
            text = (SKILL_ROOT / name).read_text(encoding="utf-8")
            for line in text.splitlines():
                if "generate_codebase_context.py" in line or line.startswith("| `--"):
                    documented |= set(re.findall(r"(--[a-z][a-z-]+)", line))
        self.assertTrue(documented)
        self.assertEqual(sorted(documented - accepted), [])

    def test_versions_agree(self) -> None:
        source = (SKILL_ROOT / "scripts" / "generate_codebase_context.py").read_text(encoding="utf-8")
        version = re.search(r'^VERSION = "([^"]+)"', source, re.M).group(1)
        changelog = (SKILL_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"## {version}", changelog)


if __name__ == "__main__":
    unittest.main()
