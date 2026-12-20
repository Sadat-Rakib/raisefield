import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

from _load import ROOT
import importlib.util

spec = importlib.util.spec_from_file_location("install", os.path.join(ROOT, "install.py"))
install = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install)
_main = install.main


def run(args):
    with redirect_stdout(StringIO()):
        return _main(args)


class InstallTest(unittest.TestCase):
    def test_each_tool(self):
        for tool, (proj, _) in install.TOOLS.items():
            with tempfile.TemporaryDirectory() as d:
                run(["--tool", tool, "--dir", d])
                for s in install.skill_names():
                    self.assertTrue(os.path.isfile(os.path.join(d, proj, s, "SKILL.md")), tool + " " + s)

    def test_aliases(self):
        with tempfile.TemporaryDirectory() as d:
            run(["--tool", "claude-code", "--dir", d])
            self.assertTrue(os.path.isdir(os.path.join(d, ".claude", "skills", "raise-investors")))

    def test_all_and_agents_md_is_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "AGENTS.md"), "w") as f:
                f.write("# My project\n\nKeep this line.\n")
            run(["--all", "--dir", d])
            run(["--all", "--dir", d])
            with open(os.path.join(d, "AGENTS.md")) as f:
                text = f.read()
            self.assertIn("Keep this line.", text)
            self.assertEqual(text.count(install.MARK_START), 1)
            self.assertIn(".agents/skills/raise-deck/SKILL.md", text)
            for sub in (".claude/skills", ".agents/skills", ".kiro/skills", ".continue/skills", ".trae/skills"):
                self.assertTrue(os.path.isdir(os.path.join(d, sub, "raise-model")), sub)

    def test_uninstall(self):
        with tempfile.TemporaryDirectory() as d:
            run(["--tool", "codex", "--dir", d])
            run(["--tool", "codex", "--dir", d, "--uninstall"])
            self.assertEqual(os.listdir(os.path.join(d, ".agents", "skills")), [])

    def test_global_uses_home(self):
        with tempfile.TemporaryDirectory() as home:
            old = os.environ.get("HOME")
            os.environ["HOME"] = home
            try:
                run(["--tool", "opencode", "--global"])
            finally:
                if old is not None:
                    os.environ["HOME"] = old
            self.assertTrue(os.path.isfile(os.path.join(home, ".agents", "skills", "raise-scout", "scout.py")))

    def test_unknown_tool(self):
        with self.assertRaises(SystemExit):
            run(["--tool", "notatool"])


if __name__ == "__main__":
    unittest.main()
