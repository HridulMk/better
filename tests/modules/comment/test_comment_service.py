from datetime import datetime
from unittest.mock import patch, MagicMock
from bson import ObjectId

from modules.comment.comment_service import CommentService
from modules.comment.errors import CommentNotFoundError
from modules.comment.types import CreateCommentParams, UpdateCommentParams


class TestCommentServiceCreate:
    def test_create_comment_success(self):
        """Test successful comment creation."""
        with patch("modules.comment.internal.store.comment_writer.CommentWriter.create_comment") as mock_writer:
            mock_comment = MagicMock()
            mock_comment.task_id = "task123"
            mock_comment.author = "John Doe"
            mock_comment.comment = "Test comment"
            mock_writer.return_value = mock_comment

            params = CreateCommentParams(task_id="task123", author="John Doe", comment="Test comment")
            result = CommentService.create_comment(params=params)

            assert result == mock_comment
            mock_writer.assert_called_once_with(params=params)


class TestCommentServiceList:
    def test_list_comments_success(self):
        """Test successful comment listing."""
        with patch("modules.comment.internal.store.comment_reader.CommentReader.get_comments_by_task") as mock_reader:
            mock_comments = [MagicMock(), MagicMock()]
            mock_reader.return_value = mock_comments

            result = CommentService.list_comments(task_id="task123")

            assert result == mock_comments
            mock_reader.assert_called_once_with(task_id="task123")

    def test_list_comments_empty(self):
        """Test listing comments when no comments exist."""
        with patch("modules.comment.internal.store.comment_reader.CommentReader.get_comments_by_task") as mock_reader:
            mock_reader.return_value = []

            result = CommentService.list_comments(task_id="task123")

            assert result == []
            assert len(result) == 0


class TestCommentServiceUpdate:
    def test_update_comment_success(self):
        """Test successful comment update."""
        with patch("modules.comment.internal.store.comment_writer.CommentWriter.update_comment") as mock_writer:
            mock_updated_comment = MagicMock()
            mock_updated_comment.comment = "Updated comment"
            mock_writer.return_value = mock_updated_comment

            params = UpdateCommentParams(comment_id="comment123", comment="Updated comment")
            result = CommentService.update_comment(params=params)

            assert result == mock_updated_comment
            mock_writer.assert_called_once_with(params=params)

    def test_update_comment_author_only(self):
        """Test updating only the author field."""
        with patch("modules.comment.internal.store.comment_writer.CommentWriter.update_comment") as mock_writer:
            mock_updated_comment = MagicMock()
            mock_updated_comment.author = "Jane Doe"
            mock_writer.return_value = mock_updated_comment

            params = UpdateCommentParams(comment_id="comment123", author="Jane Doe")
            result = CommentService.update_comment(params=params)

            assert result == mock_updated_comment
            mock_writer.assert_called_once_with(params=params)

    def test_update_comment_not_found(self):
        """Test updating a non-existent comment."""
        with patch("modules.comment.internal.store.comment_writer.CommentWriter.update_comment") as mock_writer:
            mock_writer.side_effect = CommentNotFoundError(comment_id="comment123")

            params = UpdateCommentParams(comment_id="comment123", comment="Updated comment")

            try:
                CommentService.update_comment(params=params)
                assert False, "Expected CommentNotFoundError"
            except CommentNotFoundError as e:
                assert e.code == "COMMENT_ERR_01"
                assert "comment123" in e.message


class TestCommentServiceDelete:
    def test_delete_comment_success(self):
        """Test successful comment deletion."""
        with patch("modules.comment.internal.store.comment_writer.CommentWriter.delete_comment") as mock_writer:
            mock_writer.return_value = True

            result = CommentService.delete_comment(comment_id="comment123")

            assert result is True
            mock_writer.assert_called_once_with(comment_id="comment123")

    def test_delete_comment_not_found(self):
        """Test deleting a non-existent comment."""
        with patch("modules.comment.internal.store.comment_writer.CommentWriter.delete_comment") as mock_writer:
            mock_writer.side_effect = CommentNotFoundError(comment_id="comment123")

            try:
                CommentService.delete_comment(comment_id="comment123")
                assert False, "Expected CommentNotFoundError"
            except CommentNotFoundError as e:
                assert e.code == "COMMENT_ERR_01"
                assert "comment123" in e.message
