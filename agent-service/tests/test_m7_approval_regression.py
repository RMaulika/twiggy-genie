import unittest

from app.approval import classify_approval, is_explicit_affirmative


class M7ApprovalRegressionTests(unittest.TestCase):

    def test_explicit_affirmatives(self):
        accepted = [
            "yes",
            "yeah",
            "yep",
            "confirmed",
            "confirm",
            "go ahead",
            "proceed",
            "Yes, place it",
            "yeah please place the order",
            "place the order",
            "submit it",
            "Yes, confirm",
        ]

        for message in accepted:
            with self.subTest(message=message):
                self.assertTrue(is_explicit_affirmative(message))
                self.assertEqual(classify_approval(message), "yes")

    def test_ambiguous_responses_are_not_approval(self):
        ambiguous = [
            "",
            "looks good",
            "maybe",
            "yes but wait",
            "yes, don't place it",
            "not yet",
            "show me total",
            "I agree with price",
            "I approve",
            "I confirm",
        ]

        for message in ambiguous:
            with self.subTest(message=message):
                self.assertFalse(is_explicit_affirmative(message))
                self.assertEqual(classify_approval(message), "ambiguous")

    def test_explicit_rejections(self):
        rejected = [
            "no",
            "cancel",
            "cancel the order",
            "reject",
            "do not place it",
            "don't place it",
            "stop",
        ]

        for message in rejected:
            with self.subTest(message=message):
                self.assertEqual(classify_approval(message), "no")


if __name__ == "__main__":
    unittest.main()
