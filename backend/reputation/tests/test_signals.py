from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from reputation import signals


class ReputationSignalUnitTests(SimpleTestCase):
    def test_get_points_for_returns_enabled_rule_points(self):
        rule = SimpleNamespace(points=5)
        with patch("reputation.signals.PointRule.objects.filter") as filter_mock:
            filter_mock.return_value.first.return_value = rule
            self.assertEqual(signals._get_points_for("post"), 5)

    def test_post_created_awards_points(self):
        author = SimpleNamespace(id=1)
        post = SimpleNamespace(author=author)

        with (
            patch("reputation.signals._get_points_for", return_value=5),
            patch("reputation.signals.PointTransaction.objects.create") as create_mock,
        ):
            signals.post_created_or_featured(sender=object, instance=post, created=True)

        create_mock.assert_called_once()
        kwargs = create_mock.call_args.kwargs
        self.assertEqual(kwargs["user"], author)
        self.assertEqual(kwargs["amount"], 5)
        self.assertEqual(kwargs["reason"], signals.PointTransaction.REASON_POST)
        self.assertIs(kwargs["post"], post)

    def test_comment_created_awards_points(self):
        author = SimpleNamespace(id=1)
        post = SimpleNamespace()
        comment = SimpleNamespace(author=author, post=post)

        with (
            patch("reputation.signals._get_points_for", return_value=2),
            patch("reputation.signals.PointTransaction.objects.create") as create_mock,
        ):
            signals.comment_created_award(sender=object, instance=comment, created=True)

        create_mock.assert_called_once()
        kwargs = create_mock.call_args.kwargs
        self.assertEqual(kwargs["user"], author)
        self.assertEqual(kwargs["amount"], 2)
        self.assertEqual(kwargs["reason"], signals.PointTransaction.REASON_COMMENT)
        self.assertIs(kwargs["post"], post)
        self.assertIs(kwargs["comment"], comment)

    def test_like_created_awards_points_for_post_author(self):
        author = SimpleNamespace(id=1)
        post = SimpleNamespace(author=author)
        like = SimpleNamespace(user_id=2, content_object=post)

        with (
            patch("reputation.signals._get_points_for", return_value=1),
            patch("reputation.signals.PointTransaction.objects.create") as create_mock,
        ):
            signals.like_created_award(sender=object, instance=like, created=True)

        create_mock.assert_called_once()
        kwargs = create_mock.call_args.kwargs
        self.assertEqual(kwargs["user"], author)
        self.assertEqual(kwargs["amount"], 1)
        self.assertEqual(kwargs["reason"], signals.PointTransaction.REASON_LIKE)
        self.assertIs(kwargs["post"], post)
