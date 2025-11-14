from typing import List

from bson.objectid import ObjectId

from modules.comment.errors import CommentNotFoundError
from modules.comment.internal.store.comment_model import CommentModel
from modules.comment.internal.store.comment_repository import CommentRepository


class CommentReader:
    @staticmethod
    def get_comments_by_task(*, task_id: str) -> List[CommentModel]:
        docs = CommentRepository.collection().find({"task_id": task_id}).sort([("created_at", -1), ("_id", -1)])
        return [CommentModel.from_bson(doc) for doc in docs]

    @staticmethod
    def get_comment_by_id(*, comment_id: str) -> CommentModel:
        comment_bson = CommentRepository.collection().find_one({"_id": ObjectId(comment_id)})
        if comment_bson is None:
            raise CommentNotFoundError(comment_id=comment_id)
        return CommentModel.from_bson(comment_bson)
