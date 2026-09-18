#!/usr/bin/env python3
"""
test_harness.py - Unit tests for Skill Evaluation Test Harness.

Verifies:
- AcceptanceCriteriaLoader parsing logic
- CodeEvaluator pattern matching and scoring rules
- FeedbackBuilder critique generation
- RalphLoopController iteration and stopping conditions
- MarkdownReporter artifact generation
"""

import sys
import unittest
from pathlib import Path

# Ensure repo root in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.harness.criteria_loader import AcceptanceCriteriaLoader
from tests.harness.evaluator import CodeEvaluator
from tests.harness.feedback_builder import FeedbackBuilder
from tests.harness.models import AcceptanceCriteria, Scenario
from tests.harness.ralph_loop import RalphLoopController
from tests.harness.reporters.markdown import MarkdownReporter
from tests.harness.runner import evaluate_skill, find_scenarios_root


class TestCriteriaLoader(unittest.TestCase):
    def test_load_arch_testing_strategies(self):
        criteria_file = find_scenarios_root() / "arch-testing-strategies" / "acceptance-criteria.md"
        self.assertTrue(criteria_file.exists())

        criteria = AcceptanceCriteriaLoader.load_from_file(criteria_file)
        self.assertEqual(criteria.skill_name, "arch-testing-strategies")
        self.assertTrue(any("createAndroidComposeRule" in imp for imp in criteria.correct_imports))
        self.assertTrue(any("Thread" in imp or "InstantTaskExecutorRule" in imp for imp in criteria.forbidden_imports))


class TestCodeEvaluator(unittest.TestCase):
    def setUp(self):
        self.scenario = Scenario(
            name="test_sample",
            prompt="Write a test",
            expected_patterns=["@Test", "assertEquals"],
            forbidden_patterns=["Thread\\.sleep"],
        )

    def test_evaluator_perfect_score(self):
        code = """
        @Test
        fun testFoo() {
            assertEquals(1, 1)
        }
        """
        eval_res = CodeEvaluator.evaluate(code, self.scenario)
        self.assertTrue(eval_res.passed)
        self.assertEqual(eval_res.score, 100.0)
        self.assertEqual(len(eval_res.missing_expected), 0)
        self.assertEqual(len(eval_res.matched_forbidden), 0)

    def test_evaluator_missing_pattern(self):
        code = """
        @Test
        fun testFoo() {
            val result = 1 + 1
        }
        """
        eval_res = CodeEvaluator.evaluate(code, self.scenario)
        self.assertFalse(eval_res.passed)
        self.assertEqual(eval_res.score, 50.0)
        self.assertIn("assertEquals", eval_res.missing_expected)

    def test_evaluator_forbidden_pattern_penalty(self):
        code = """
        @Test
        fun testFoo() {
            Thread.sleep(100)
            assertEquals(1, 1)
        }
        """
        eval_res = CodeEvaluator.evaluate(code, self.scenario)
        self.assertFalse(eval_res.passed)
        self.assertLess(eval_res.score, 100.0)
        self.assertIn("Thread\\.sleep", eval_res.matched_forbidden)


class TestFeedbackBuilder(unittest.TestCase):
    def test_feedback_prompt_construction(self):
        scenario = Scenario(
            name="test_sample",
            prompt="Implement ViewModel",
            expected_patterns=["WhileSubscribed"],
            forbidden_patterns=["GlobalScope"],
        )
        code = "class BadViewModel : ViewModel() { val scope = GlobalScope }"
        eval_res = CodeEvaluator.evaluate(code, scenario)

        feedback = FeedbackBuilder.build_refinement_prompt(
            scenario.prompt, eval_res, iteration=1
        )
        self.assertIn("WhileSubscribed", feedback)
        self.assertIn("GlobalScope", feedback)
        self.assertIn("Iteration 1", feedback)


class TestRalphLoop(unittest.TestCase):
    def test_ralph_loop_immediate_convergence(self):
        scenario = Scenario(
            name="immediate_pass",
            prompt="Return clean code",
            expected_patterns=["val clean = true"],
            mock_response="val clean = true",
        )
        controller = RalphLoopController(max_iterations=3, threshold=85.0)

        result = controller.run(scenario, None, lambda p: "val clean = true")
        self.assertTrue(result.converged)
        self.assertEqual(result.final_score, 100.0)
        self.assertEqual(len(result.iterations), 1)

    def test_ralph_loop_iterative_improvement(self):
        scenario = Scenario(
            name="iterative_pass",
            prompt="Return clean code",
            expected_patterns=["step1", "step2"],
            mock_response="step1\nstep2",
        )
        controller = RalphLoopController(max_iterations=3, threshold=85.0)

        step_counter = 0

        def improving_generator(prompt: str) -> str:
            nonlocal step_counter
            step_counter += 1
            if step_counter == 1:
                return "step1"  # 50%
            return "step1\nstep2"  # 100%

        result = controller.run(scenario, None, improving_generator)
        self.assertTrue(result.converged)
        self.assertEqual(result.final_score, 100.0)
        self.assertEqual(len(result.iterations), 2)


class TestMarkdownReporter(unittest.TestCase):
    def test_generate_markdown_report(self):
        scenarios_root = find_scenarios_root()
        report = evaluate_skill(
            skill_name="arch-testing-strategies",
            scenarios_root=scenarios_root,
            use_mock=True,
        )
        md = MarkdownReporter.generate_report([report])
        self.assertIn("# Skill Evaluation Test Harness Report", md)
        self.assertIn("arch-testing-strategies", md)
        self.assertIn("100.0%", md)


class TestReadmeTemplateVerification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util
        script_path = REPO_ROOT / "arch-testing-strategies" / "scripts" / "verify_skills.py"
        spec = importlib.util.spec_from_file_location("verify_skills", script_path)
        cls.verify_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.verify_module)

    def test_readme_templates_all_listed_and_valid(self):
        result = self.verify_module.VerificationResult()
        self.verify_module.verify_readme_templates(REPO_ROOT, result, verbose=False)
        self.assertEqual(result.failed, 0, f"Failures: {result.errors}")
        self.assertGreater(result.passed, 150)

    def test_readme_section_must_exist(self):
        result = self.verify_module.VerificationResult()
        # Non-existent directory should report failure
        fake_path = REPO_ROOT / "non_existent_dir_123"
        self.verify_module.verify_readme_templates(fake_path, result, verbose=False)
        self.assertEqual(result.failed, 1)
        self.assertIn("Missing root README.md file", result.errors[0])


if __name__ == "__main__":
    unittest.main()

