import os
import re
import sys
import unittest

from _load import ROOT

SKILLS = sorted(os.listdir(os.path.join(ROOT, "skills")))


class RepoTest(unittest.TestCase):
    def test_eleven_skills(self):
        self.assertEqual(len(SKILLS), 11)

    def test_skill_files(self):
        for s in SKILLS:
            with open(os.path.join(ROOT, "skills", s, "SKILL.md"), encoding="utf-8") as f:
                text = f.read()
            m = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertIsNotNone(m, s + " front matter")
            self.assertEqual(m.group(1).strip(), s)
            self.assertLess(len(m.group(2)), 1024, s + " description too long for some tools")
            self.assertNotIn("CLAUDE_SKILL_DIR", text, s + " must work outside Claude")
            scripts = [f for f in os.listdir(os.path.join(ROOT, "skills", s)) if f.endswith(".py")]
            self.assertEqual(len(scripts), 1, s)
            self.assertIn(scripts[0], text, s + " SKILL.md should name its script")

    def test_standard_library_only(self):
        if sys.version_info < (3, 10):
            self.skipTest("needs sys.stdlib_module_names")
        allowed = set(sys.stdlib_module_names)
        for s in SKILLS:
            for f in os.listdir(os.path.join(ROOT, "skills", s)):
                if f.endswith(".py"):
                    with open(os.path.join(ROOT, "skills", s, f), encoding="utf-8") as fh:
                        for mod in re.findall(r"^(?:import|from) ([a-zA-Z_]+)", fh.read(), re.M):
                            self.assertIn(mod, allowed, "%s/%s imports %s" % (s, f, mod))

    def test_readme_and_license(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            readme = f.read()
        for s in SKILLS:
            self.assertIn(s, readme)
        with open(os.path.join(ROOT, "LICENSE"), encoding="utf-8") as f:
            lic = f.read()
        self.assertIn("MIT License", lic)
        self.assertIn("Mir Sadat Bin Rakib", lic)


if __name__ == "__main__":
    unittest.main()
