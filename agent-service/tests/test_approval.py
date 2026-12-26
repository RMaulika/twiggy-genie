import unittest

from app.approval import (
    classify_approval,
    save_pending,
    get_pending,
    clear_pending,
    resolve_approval,
)


class ApprovalTests(unittest.TestCase):

    def tearDown(self):
        clear_pending("user-one-token")
        clear_pending("user-two-token")

    def test_clear_approval(self):
        self.assertEqual(classify_approval("Yes, place it"), "yes")

    def test_ambiguous_approval(self):
        self.assertEqual(classify_approval("Looks good"), "ambiguous")

    def test_changed_quantity_is_not_approval(self):
        self.assertEqual(
            classify_approval("Yes, but change quantity"),
            "ambiguous"
        )

    def test_rejection(self):
        self.assertEqual(classify_approval("No"), "no")

    def test_negative_with_apostrophe(self):
        self.assertEqual(classify_approval("Don't place it"), "no")

    def test_pending_order_is_user_specific(self):
        save_pending("user-one-token", "confirmation-123", False)
        self.assertIsNotNone(get_pending("user-one-token"))
        self.assertIsNone(get_pending("user-two-token"))

    def test_normal_order_approval(self):
        save_pending("user-one-token", "confirmation-123", False)
        self.assertEqual(
            resolve_approval("user-one-token", "Yes, place it"),
            "authorized"
        )

    def test_high_value_requires_two_approvals(self):
        save_pending("user-one-token", "confirmation-456", True)

        first = resolve_approval("user-one-token", "Yes, place it")
        self.assertEqual(first, "needs_high_value_approval")

        second = resolve_approval("user-one-token", "Yes, confirm")
        self.assertEqual(second, "authorized_high_value")

    def test_ambiguous_does_not_authorize(self):
        save_pending("user-one-token", "confirmation-789", False)
        self.assertEqual(
            resolve_approval("user-one-token", "Looks good"),
            "ambiguous"
        )
        self.assertIsNotNone(get_pending("user-one-token"))

    def test_high_value_rejection_after_first_approval(self):
        save_pending("user-one-token", "confirmation-999", True)

        first = resolve_approval("user-one-token", "Yes, place it")
        self.assertEqual(first, "needs_high_value_approval")

        second = resolve_approval("user-one-token", "No, cancel the order")
        self.assertEqual(second, "rejected")

        self.assertIsNone(get_pending("user-one-token"))

    def test_high_value_ambiguous_second_response(self):
        save_pending("user-one-token", "confirmation-888", True)

        first = resolve_approval("user-one-token", "Yes, place it")
        self.assertEqual(first, "needs_high_value_approval")

        second = resolve_approval("user-one-token", "Maybe later")
        self.assertEqual(second, "ambiguous")

        self.assertIsNotNone(get_pending("user-one-token"))

if __name__ == "__main__":
    unittest.main(verbosity=2)
