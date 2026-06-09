from interactions.utils import generate_anonymous_id


class TestAnonymousId:
    def test_same_user_same_post_consistent(self, db):
        id1 = generate_anonymous_id(1, 100)
        id2 = generate_anonymous_id(1, 100)
        assert id1 == id2

    def test_different_users_different_ids(self, db):
        id1 = generate_anonymous_id(1, 100)
        id2 = generate_anonymous_id(2, 100)
        assert id1 != id2

    def test_same_user_different_posts_different_ids(self, db):
        id1 = generate_anonymous_id(1, 100)
        id2 = generate_anonymous_id(1, 200)
        assert id1 != id2

    def test_format_starts_with_prefix(self, db):
        aid = generate_anonymous_id(1, 1)
        assert aid.startswith("匿名")
