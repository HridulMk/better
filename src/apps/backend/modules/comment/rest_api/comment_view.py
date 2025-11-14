from dataclasses import asdict
from datetime import datetime

from bson import ObjectId
from flask import request, jsonify
from flask.typing import ResponseReturnValue

from modules.comment.comment_service import CommentService
from modules.comment.errors import CommentBadRequestError
from modules.comment.types import CreateCommentParams, UpdateCommentParams


def _serialize_comment(comment) -> dict:
    """Serialize comment model to dict, handling ObjectId."""
    data = asdict(comment)
    
    # Convert ObjectId to string (Flask's jsonify handles datetime automatically)
    if data.get("id") is not None:
        data["id"] = str(data["id"])
    
    return data


class CommentView:
    @staticmethod
    def list_comments(task_id: str) -> ResponseReturnValue:
        comments = CommentService.list_comments(task_id=task_id)
        return jsonify([_serialize_comment(c) for c in comments]), 200

    @staticmethod
    def create_comment(task_id: str) -> ResponseReturnValue:
        request_data = request.get_json()

        if request_data is None:
            raise CommentBadRequestError("Request body is required")

        if not request_data.get("author"):
            raise CommentBadRequestError("Author is required")

        if not request_data.get("comment"):
            raise CommentBadRequestError("Comment text is required")

        create_params = CreateCommentParams(
            task_id=task_id,
            author=request_data["author"],
            comment=request_data["comment"],
        )

        created_comment = CommentService.create_comment(params=create_params)
        comment_dict = _serialize_comment(created_comment)

        return jsonify(comment_dict), 201

    @staticmethod
    def update_comment(task_id: str, comment_id: str) -> ResponseReturnValue:
        request_data = request.get_json()

        if request_data is None:
            raise CommentBadRequestError("Request body is required")

        # At least one field must be provided for update
        if "author" not in request_data and "comment" not in request_data:
            raise CommentBadRequestError("At least one field (author or comment) must be provided for update")

        update_params = UpdateCommentParams(
            comment_id=comment_id,
            author=request_data.get("author"),
            comment=request_data.get("comment"),
        )

        updated_comment = CommentService.update_comment(params=update_params)
        comment_dict = _serialize_comment(updated_comment)

        return jsonify(comment_dict), 200

    @staticmethod
    def delete_comment(task_id: str, comment_id: str) -> ResponseReturnValue:
        CommentService.delete_comment(comment_id=comment_id)
        return "", 204
