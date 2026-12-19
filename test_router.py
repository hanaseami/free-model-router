import unittest

import router


class AllowlistTests(unittest.TestCase):
    def test_free_models_allowed(self):
        self.assertTrue(router.is_free_model("openrouter/free"))
        self.assertTrue(router.is_free_model("agnes-3.0-flash"))
        self.assertTrue(router.is_free_model("openai/gpt-oss-120b"))
        self.assertTrue(router.is_free_model("some/model:free"))
        self.assertTrue(router.is_free_model("openai/gpt-oss-120b"))
        self.assertTrue(router.is_free_model("gpt-oss-120b"))

    def test_paid_models_refused(self):
        for model in ["gpt-5", "claude-sonnet", "some/model", ""]:
            self.assertFalse(router.is_free_model(model), model)

    def test_ask_refuses_paid_before_network(self):
        self.assertEqual(router.ask("hi", "gpt-5"), 2)

    def test_provider_filter_still_refuses_paid(self):
        self.assertEqual(router.ask("hi", "gpt-5", "openrouter"), 2)

    def test_check_is_dry_run(self):
        self.assertEqual(router.check(), 0)


if __name__ == "__main__":
    unittest.main()
