"""Offline layout, scope and prompt checks. No client account or network needed."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills" / "learn-heuristics"
INSTALLER = ROOT / "tools" / "install.py"


class PortabilityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name) / "project with spaces"
        self.project.mkdir()

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, INSTALLER, *args], cwd=self.project,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout

    def test_metadata_and_optional_links(self):
        doc = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
        _, header, body = doc.split("---\n", 2)
        fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
        self.assertEqual(set(fields), {"name", "description"})
        self.assertEqual(fields["name"], SOURCE.name)
        self.assertRegex(fields["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertTrue(0 < len(fields["description"]) <= 1024)
        self.assertLessEqual(len(doc.encode()), 2700)  # Cheap guard against context creep.
        for link in re.findall(r"\]\(([^)]+)\)", body):
            self.assertTrue((SOURCE / link).is_file(), link)

    def test_prompt_is_the_same_core_without_file_dependencies(self):
        prompt = self.cli("--prompt")
        source = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(prompt.strip(), source)
        self.assertTrue(prompt.startswith("# Learn Heuristics"))
        self.assertIn("Verify", prompt)
        for dependency in ("references/", "scripts/", "$learn-heuristics", "description:"):
            self.assertNotIn(dependency, prompt)
        self.assertFalse(list(self.project.iterdir()))

    def test_project_layouts(self):
        locations = {"shared": ".agents", "codex": ".agents", "claude-code": ".claude",
                     "cursor": ".cursor", "copilot": ".github", "gemini-cli": ".gemini",
                     "opencode": ".opencode", "cline": ".cline", "windsurf": ".windsurf",
                     "devin": ".devin", "grok": ".grok"}
        for agent, directory in locations.items():
            with self.subTest(agent=agent):
                root = self.project / agent
                root.mkdir()
                self.cli("--project", root, "--agent", agent)
                skill = root / directory / "skills" / SOURCE.name
                for src in SOURCE.rglob("*"):
                    if src.is_file() and "__pycache__" not in src.parts:
                        self.assertEqual((skill / src.relative_to(SOURCE)).read_bytes(), src.read_bytes())

    def test_existing_skill_is_preserved(self):
        self.cli("--project", ".")
        skill = self.project / ".agents" / "skills" / SOURCE.name / "SKILL.md"
        skill.write_text("local edits")
        self.cli("--project", ".", success=False)
        self.assertEqual(skill.read_text(), "local edits")

    def test_custom_directory_and_invalid_arguments(self):
        self.cli("--skills-dir", "custom")
        self.assertTrue((self.project / "custom" / SOURCE.name / "SKILL.md").is_file())
        self.cli("--project", "missing", success=False)
        self.cli("--prompt", "--agent", "codex", success=False)

    def test_project_links_cannot_redirect_install(self):
        outside = self.project.parent / "outside"
        outside.mkdir()
        try:
            (self.project / ".agents").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("directory symlinks unavailable")
        self.cli("--project", ".", success=False)
        self.assertFalse(list(outside.iterdir()))


if __name__ == "__main__":
    unittest.main()
