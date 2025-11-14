from datetime import datetime
from unittest.mock import patch, MagicMock
import pytest
from bson import ObjectId

from src.apps.backend.server import app
from modules.comment.rest_api.comment_rest_api_server import CommentRestApiServer


@pytest.fixture
def test_client():
    CommentRestApiServer.create()
    return app.test_client()


@pytest.fixture
def mock_comment_collection():
    """Mock the comment repository collection."""
    with patch("modules.comment.internal.store.comment_repository.CommentRepository.collection") as mock_collection:
        mock_coll = MagicMock()
        mock_collection.return_value = mock_coll
        yield mock_coll


@pytest.fixture
def sample_comment_bson():
    """Sample comment BSON data."""
    comment_id = ObjectId()
    return {
        "_id": comment_id,
        "task_id": "task123",
        "author": "John Doe",
        "comment": "This is a test comment",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }


@pytest.fixture
def sample_comment_list_bson():
    """Sample list of comment BSON data."""
    return [
        {
            "_id": ObjectId(),
            "task_id": "task123",
            "author": "Alice",
            "comment": "First comment",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
        },
        {
            "_id": ObjectId(),
            "task_id": "task123",
            "author": "Bob",
            "comment": "Second comment",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
        },
    ]
