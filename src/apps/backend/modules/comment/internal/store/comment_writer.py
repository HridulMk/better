from datetime import datetime

from bson.objectid import ObjectId
from pymongo import ReturnDocument

from modules.comment.errors import CommentNotFoundError
from modules.comment.internal.store.comment_model import CommentModel
from modules.comment.internal.store.comment_repository import CommentRepository
from modules.comment.types import CreateCommentParams, UpdateCommentParams


class CommentWriter:
    @staticmethod
    def create_comment(*, params: CreateCommentParams) -> CommentModel:
        comment_bson = CommentModel(
            task_id=params.task_id, author=params.author, comment=params.comment
        ).to_bson()

        query = CommentRepository.collection().insert_one(comment_bson)
        created_comment_bson = CommentRepository.collection().find_one({"_id": query.inserted_id})

        return CommentModel.from_bson(created_comment_bson)

    @staticmethod
    def update_comment(*, params: UpdateCommentParams) -> CommentModel:
        update_fields = {"updated_at": datetime.now()}
        
        if params.author is not None:
            update_fields["author"] = params.author
        if params.comment is not None:
            update_fields["comment"] = params.comment

        updated_comment_bson = CommentRepository.collection().find_one_and_update(
            {"_id": ObjectId(params.comment_id)},
            {"$set": update_fields},
            return_document=ReturnDocument.AFTER,
        )

        if updated_comment_bson is None:
            raise CommentNotFoundError(comment_id=params.comment_id)

        return CommentModel.from_bson(updated_comment_bson)

    @staticmethod
    def delete_comment(*, comment_id: str) -> bool:
        comment_bson = CommentRepository.collection().find_one({"_id": ObjectId(comment_id)})
        
        if comment_bson is None:
            raise CommentNotFoundError(comment_id=comment_id)

        result = CommentRepository.collection().delete_one({"_id": ObjectId(comment_id)})
        return result.deleted_count > 0
