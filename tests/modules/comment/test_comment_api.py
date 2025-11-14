import json
from datetime import datetime
from unittest.mock import MagicMock

from bson import ObjectId
import pytest

from tests.modules.comment.base_test_comment import (
    test_client,
    mock_comment_collection,
    sample_comment_bson,
    sample_comment_list_bson,
)


class TestCreateComment:
    def test_create_comment_success(self, test_client, mock_comment_collection, sample_comment_bson):
        """Test successful comment creation."""
        # Setup mocks
        mock_insert_result = MagicMock()
        mock_insert_result.inserted_id = sample_comment_bson["_id"]
        mock_comment_collection.insert_one.return_value = mock_insert_result
        mock_comment_collection.find_one.return_value = sample_comment_bson

        payload = {"author": "John Doe", "comment": "This is a test comment"}

        response = test_client.post(
            "/api/tasks/task123/comments",
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 201
        data = response.get_json()
        assert data["author"] == "John Doe"
        assert data["comment"] == "This is a test comment"
        assert data["task_id"] == "task123"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_comment_missing_author(self, test_client):
        """Test comment creation with missing author."""
        payload = {"comment": "This is a test comment"}

        response = test_client.post(
            "/api/tasks/task123/comments",
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 400
        data = response.get_json()
        assert "Author is required" in data["message"]
        assert data["code"] == "COMMENT_ERR_02"

    def test_create_comment_missing_comment_text(self, test_client):
        """Test comment creation with missing comment text."""
        payload = {"author": "John Doe"}

        response = test_client.post(
            "/api/tasks/task123/comments",
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 400
        data = response.get_json()
        assert "Comment text is required" in data["message"]
        assert data["code"] == "COMMENT_ERR_02"

    def test_create_comment_missing_body(self, test_client):
        """Test comment creation with missing request body."""
        response = test_client.post(
            "/api/tasks/task123/comments",
            content_type="application/json",
        )

        assert response.status_code == 400
        data = response.get_json()
        assert "Request body is required" in data["message"]
        assert data["code"] == "COMMENT_ERR_02"


class TestListComments:
    def test_list_comments_success(self, test_client, mock_comment_collection, sample_comment_list_bson):
        """Test successful comment listing."""
        mock_cursor = MagicMock()
        mock_cursor.sort.return_value = mock_cursor
        mock_cursor.__iter__ = lambda self: iter(sample_comment_list_bson)
        mock_comment_collection.find.return_value = mock_cursor

        response = test_client.get("/api/tasks/task123/comments")

        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]["author"] == "Alice"
        assert data[1]["author"] == "Bob"

    def test_list_comments_empty(self, test_client, mock_comment_collection):
        """Test listing comments when no comments exist."""
        mock_cursor = MagicMock()
        mock_cursor.sort.return_value = mock_cursor
        mock_cursor.__iter__ = lambda self: iter([])
        mock_comment_collection.find.return_value = mock_cursor

        response = test_client.get("/api/tasks/task123/comments")

        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 0


class TestUpdateComment:
    def test_update_comment_success(self, test_client, mock_comment_collection, sample_comment_bson):
        """Test successful comment update."""
        updated_bson = {**sample_comment_bson, "comment": "Updated comment"}
        mock_comment_collection.find_one_and_update.return_value = updated_bson

        payload = {"comment": "Updated comment"}

        response = test_client.put(
            "/api/tasks/task123/comments/{}".format(str(sample_comment_bson["_id"])),
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 200
        data = response.get_json()
        assert data["comment"] == "Updated comment"
        assert data["author"] == "John Doe"

    def test_update_comment_author_only(self, test_client, mock_comment_collection, sample_comment_bson):
        """Test updating only the author field."""
        updated_bson = {**sample_comment_bson, "author": "Jane Doe"}
        mock_comment_collection.find_one_and_update.return_value = updated_bson

        payload = {"author": "Jane Doe"}

        response = test_client.put(
            "/api/tasks/task123/comments/{}".format(str(sample_comment_bson["_id"])),
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 200
        data = response.get_json()
        assert data["author"] == "Jane Doe"

    def test_update_comment_both_fields(self, test_client, mock_comment_collection, sample_comment_bson):
        """Test updating both author and comment fields."""
        updated_bson = {**sample_comment_bson, "author": "Jane Doe", "comment": "Updated comment"}
        mock_comment_collection.find_one_and_update.return_value = updated_bson

        payload = {"author": "Jane Doe", "comment": "Updated comment"}

        response = test_client.put(
            "/api/tasks/task123/comments/{}".format(str(sample_comment_bson["_id"])),
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 200
        data = response.get_json()
        assert data["author"] == "Jane Doe"
        assert data["comment"] == "Updated comment"

    def test_update_comment_not_found(self, test_client, mock_comment_collection):
        """Test updating a non-existent comment."""
        mock_comment_collection.find_one_and_update.return_value = None

        payload = {"comment": "Updated comment"}

        response = test_client.put(
            "/api/tasks/task123/comments/507f1f77bcf86cd799439011",
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 404
        data = response.get_json()
        assert "not found" in data["message"].lower()
        assert data["code"] == "COMMENT_ERR_01"

    def test_update_comment_missing_body(self, test_client):
        """Test update with missing request body."""
        response = test_client.put(
            "/api/tasks/task123/comments/507f1f77bcf86cd799439011",
            content_type="application/json",
        )

        assert response.status_code == 400
        data = response.get_json()
        assert "Request body is required" in data["message"]

    def test_update_comment_no_fields(self, test_client):
        """Test update with no fields provided."""
        payload = {}

        response = test_client.put(
            "/api/tasks/task123/comments/507f1f77bcf86cd799439011",
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 400
        data = response.get_json()
        assert "At least one field" in data["message"]


class TestDeleteComment:
    def test_delete_comment_success(self, test_client, mock_comment_collection, sample_comment_bson):
        """Test successful comment deletion."""
        mock_comment_collection.find_one.return_value = sample_comment_bson
        mock_delete_result = MagicMock()
        mock_delete_result.deleted_count = 1
        mock_comment_collection.delete_one.return_value = mock_delete_result

        response = test_client.delete("/api/tasks/task123/comments/{}".format(str(sample_comment_bson["_id"])))

        assert response.status_code == 204
        assert response.data == b""

    def test_delete_comment_not_found(self, test_client, mock_comment_collection):
        """Test deleting a non-existent comment."""
        mock_comment_collection.find_one.return_value = None

        response = test_client.delete("/api/tasks/task123/comments/507f1f77bcf86cd799439011")

        assert response.status_code == 404
        data = response.get_json()
        assert "not found" in data["message"].lower()
        assert data["code"] == "COMMENT_ERR_01"
