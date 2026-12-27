"""自然语言任务需要能匹配随包入口，默认提示须能定位同名技能。"""
from pathlib import Path
import re
import unittest


class HostRoutingTest(unittest.TestCase):
    def test_public_skills_support_implicit_invocation(self):
        skills = Path(__file__).resolve().parents[1] / "skills"
        policies = sorted(skills.glob("*/agents/openai.yaml"))
        self.assertGreaterEqual(len(policies), 6)
        for path in policies:
            name = path.parents[1].name
            with self.subTest(skill=name):
                metadata = path.read_text(encoding="utf-8")
                policy = re.findall(r"^  allow_implicit_invocation: (.+)$", metadata, re.M)
                self.assertEqual(policy, ["true"])
                for prompt in re.findall(r"^  default_prompt: (.+)$", metadata, re.M):
                    self.assertEqual(re.findall(r"\$([\w-]+)", prompt), [name])
