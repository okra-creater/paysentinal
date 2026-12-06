"""Regressions for model evidence and the matching fallback example."""

import io
import json
import unittest
from unittest.mock import Mock, patch

from fuqianhecha.analyzer import BaselineAnalyzer
from fuqianhecha.assist import DEMO_ANSWER, DEMO_TEXT, ModelConfig, run_assist


class AssistTests(unittest.TestCase):
    def test_deepseek_uses_json_without_thinking(self):
        env = {"FQH_AI_BASE_URL": "https://api.deepseek.com", "FQH_AI_MODEL": "deepseek-flash"}
        with patch.dict("os.environ", env, clear=True):
            self.assertIsNone(ModelConfig.from_env())
        model = ModelConfig("deepseek-flash", "https://api.deepseek.com", "test-placeholder")
        payload = {"signals": [], "question_ids": [1]}
        body = json.dumps({"choices": [{"message": {"content": json.dumps(payload)}}]}).encode()
        with patch("fuqianhecha.assist.build_opener") as opener:
            opener.return_value.open.return_value = io.BytesIO(body)
            self.assertEqual(model.generate("Example JSON request"), payload)
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.deepseek.com/chat/completions")
        options = json.loads(request.data)
        self.assertEqual(options["response_format"], {"type": "json_object"})
        self.assertEqual(options["thinking"], {"type": "disabled"})

    def test_uses_literal_evidence_and_reviewed_mapping(self):
        model = Mock(spec=ModelConfig, name="model")
        model.name = "test-model"
        model.generate.return_value = {
            "signals": [
                {"rule_id": 2, "evidence_id": 1},
                {"rule_id": 2, "evidence_id": 9},
            ],
            "question_ids": [5, 5, "unrecognized"],
        }
        result = run_assist(BaselineAnalyzer(), DEMO_TEXT, "job", "HK", DEMO_ANSWER, model=model)
        self.assertEqual(result["report"]["status"], "risk_signals")
        self.assertEqual(result["baseline_status"], "insufficient_information")
        self.assertEqual(result["rule_report"]["status"], "insufficient_information")
        self.assertEqual(result["rejected_signals"], 1)
        self.assertEqual(result["observations"][0]["origin"], "answer")
        self.assertEqual(result["report"]["signals"][0]["source_ids"], ["S02"])
        self.assertEqual(len(result["questions"]), 1)

    def test_empty_model_output_preserves_underlying_risk(self):
        model = Mock(spec=ModelConfig)
        model.name = "test-model"
        model.generate.return_value = {"signals": [], "question_ids": []}
        text = "招聘方：先交三百培训费才能上岗。"
        result = run_assist(BaselineAnalyzer(), text, "job", "HK", model=model)
        self.assertEqual(result["report"]["status"], "risk_signals")
        self.assertIn("先交三百培训费", result["report"]["signals"][0]["evidence_quote"])

    def test_recording_always_labels_output_and_only_plays_its_sample(self):
        analyzer = BaselineAnalyzer()
        initial = run_assist(analyzer, DEMO_TEXT, "job", "HK", mode="demo")
        updated = run_assist(analyzer, DEMO_TEXT, "job", "HK", DEMO_ANSWER, mode="demo")
        self.assertEqual(initial["mode"], "demo")
        self.assertEqual(initial["baseline_status"], "insufficient_information")
        self.assertEqual(initial["report"]["status"], "risk_signals")
        self.assertEqual(initial["engine"], "qwen2.5:3b")
        self.assertGreater(len(initial["questions"]), 0)
        self.assertEqual(updated["report"]["status"], "risk_signals")
        with self.assertRaises(ValueError):
            run_assist(analyzer, DEMO_TEXT, "job", "HK", "我还不清楚", mode="demo")


if __name__ == "__main__":
    unittest.main()
