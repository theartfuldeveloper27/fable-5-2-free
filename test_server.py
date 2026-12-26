import unittest

from server import (
    MODES,
    RECOMMENDED_MODELS,
    clean_options,
    demo_reply,
    safe_calculate,
    tool_reply,
)


class DemoReplyTests(unittest.TestCase):
    def test_greeting_explains_free_local_setup(self):
        reply = demo_reply([{"role": "user", "content": "Hello"}])
        self.assertIn("demo mode", reply)
        self.assertIn("Ollama", reply)

    def test_identity_is_honest(self):
        reply = demo_reply([{"role": "user", "content": "Who are you?"}])
        self.assertIn("not Claude", reply)
        self.assertIn("not made by Anthropic", reply)

    def test_empty_message(self):
        self.assertIn("Send me a message", demo_reply([]))


class ToolTests(unittest.TestCase):
    def test_calculator(self):
        self.assertEqual(safe_calculate("25*48 + sqrt(144)"), 1212)
        self.assertEqual(safe_calculate("(2+3)**2"), 25)

    def test_calculator_rejects_code(self):
        with self.assertRaises(Exception):
            safe_calculate("__import__('os').system('echo hi')")

    def test_calc_command(self):
        reply = tool_reply([{"role": "user", "content": "/calc 10/4"}])
        self.assertIn("2.5", reply)

    def test_help_command(self):
        self.assertIn("Deep Think", tool_reply([{"role": "user", "content": "/help"}]))

    def test_normal_message_is_not_a_tool(self):
        self.assertIsNone(tool_reply([{"role": "user", "content": "Hello there"}]))


class OptionsTests(unittest.TestCase):
    def test_modes_exist(self):
        for mode in ("general", "deep", "coding", "hindi", "research"):
            self.assertIn(mode, MODES)

    def test_bad_options_are_sanitised(self):
        options = clean_options(
            {"mode": "nope", "model": "bad model; rm -rf", "temperature": 99}
        )
        self.assertEqual(options["mode"], "general")
        self.assertNotIn(";", options["model"])
        self.assertLessEqual(options["temperature"], 1.5)

    def test_recommended_models_cover_ram_tiers(self):
        models = [item["model"] for item in RECOMMENDED_MODELS]
        self.assertIn("qwen3.5:4b", models)
        self.assertTrue(any("27b" in model or "30b" in model for model in models))


if __name__ == "__main__":
    unittest.main()
