from pymongo.collection import Collection
from pymongo.errors import OperationFailure

from modules.application.repository import ApplicationRepository
from modules.logger.logger import Logger
from modules.comment.internal.store.comment_model import CommentModel

COMMENT_VALIDATION_SCHEMA = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["task_id", "author", "comment", "created_at", "updated_at"],
        "properties": {
            "task_id": {"bsonType": "string"},
            "author": {"bsonType": "string"},
            "comment": {"bsonType": "string"},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}


class CommentRepository(ApplicationRepository):
    collection_name = CommentModel.get_collection_name()

    @classmethod
    def on_init_collection(cls, collection: Collection) -> bool:
        # Index to quickly fetch comments by task_id
        try:
            collection.create_index([("task_id", 1)], name="task_id_index")
        except Exception as e:
            # Handle cases where MongoDB is not available or index creation fails
            # (e.g., when using mongomock or MongoDB is down)
            Logger.warn(message=f"Could not create index for comments collection: {e}")

        add_validation_command = {
            "collMod": cls.collection_name,
            "validator": COMMENT_VALIDATION_SCHEMA,
            "validationLevel": "strict",
        }

        try:
            collection.database.command(add_validation_command)
        except OperationFailure as e:
            if e.code == 26:
                collection.database.create_collection(cls.collection_name, validator=COMMENT_VALIDATION_SCHEMA)
            else:
                Logger.error(message=f"OperationFailure occurred for collection comments: {e.details}")
        except Exception as e:
            # Handle cases where MongoDB is not available
            Logger.warn(message=f"Could not set validation schema for comments collection: {e}")
        return True
