import pytest
from django.core.exceptions import ValidationError
from rest_framework import status

from posts.models import Board


@pytest.mark.django_db
class TestBoardModelAndApi:
    def test_board_str_returns_name(self, board):
        assert str(board) == "校园生活"

    def test_board_rejects_parent_cycle(self, board):
        child = Board.objects.create(name="子板块", slug="child-board", parent=board)
        board.parent = child

        with pytest.raises(ValidationError):
            board.clean()

    def test_list_boards_is_public_and_paginated(self, api_client, board):
        response = api_client.get("/api/posts/boards/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["code"] == 0
        assert response.data["data"]["count"] == 1
        assert response.data["data"]["results"][0]["slug"] == board.slug

    def test_normal_user_cannot_create_board(self, authenticated_client):
        client, _user = authenticated_client

        response = client.post(
            "/api/posts/boards/",
            {
                "name": "课程交流",
                "slug": "courses",
                "description": "课程交流讨论区",
            },
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_admin_can_create_update_and_delete_board(self, api_client, create_user):
        admin = create_user(student_id="ADMINB001", username="board_admin", is_staff=True)
        moderator = create_user(student_id="MODB001", username="board_moderator")
        api_client.force_authenticate(user=admin)

        create_response = api_client.post(
            "/api/posts/boards/",
            {
                "name": "课程交流",
                "slug": "courses",
                "description": "课程交流讨论区",
                "rules": "按课程分类发帖",
                "moderator_id": moderator.id,
            },
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        assert Board.objects.filter(slug="courses", moderator=moderator).exists()

        update_response = api_client.patch(
            "/api/posts/boards/courses/",
            {"description": "更新后的课程交流区"},
        )
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.data["data"]["description"] == "更新后的课程交流区"

        delete_response = api_client.delete("/api/posts/boards/courses/")
        assert delete_response.status_code == status.HTTP_200_OK
        assert not Board.objects.filter(slug="courses").exists()

    def test_parent_board_is_serialized(self, api_client, board):
        Board.objects.create(name="跳蚤市场", slug="market", parent=board)

        response = api_client.get("/api/posts/boards/market/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["parent"]["slug"] == board.slug
