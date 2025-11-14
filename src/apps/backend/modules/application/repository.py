from abc import ABC, abstractmethod
from typing import Optional

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.server_api import ServerApi

from modules.config.config_service import ConfigService
from modules.logger.logger import Logger


class ApplicationRepositoryClient:
    _client: Optional[MongoClient] = None

    @classmethod
    def get_client(cls) -> MongoClient:
        connection_caching = ConfigService[bool].get_value(key="mongodb.connection_caching")

        if connection_caching:
            if cls._client is None:
                cls._client = cls._create_client()

            return cls._client

        else:
            return cls._create_client()

    @staticmethod
    def _create_client() -> MongoClient:
        # First, try to use mongomock (in-memory, no MongoDB needed)
        try:
            import mongomock
            Logger.info(message="Using mongomock (in-memory database) - no MongoDB required")
            return mongomock.MongoClient()
        except ImportError:
            pass  # Continue to try real MongoDB
        
        # If mongomock not available, try real MongoDB connection
        try:
            connection_uri = ConfigService[str].get_value(key="mongodb.uri")
            Logger.info(message=f"connecting to database - {connection_uri}")
            client = MongoClient(connection_uri, server_api=ServerApi("1"))
            Logger.info(message=f"connected to database - {connection_uri}")
            return client
        except Exception as e:
            # If both fail, try mongomock one more time with better error message
            Logger.warn(message=f"MongoDB connection failed. Error: {e}")
            try:
                import mongomock
                Logger.info(message="Falling back to mongomock (in-memory database)")
                return mongomock.MongoClient()
            except ImportError:
                Logger.error(
                    message="Neither MongoDB nor mongomock is available. "
                    "The application requires one of them to function."
                )
                raise ImportError(
                    "Database not available. Please install mongomock (pip install mongomock) "
                    "for in-memory storage, or start MongoDB for persistent storage."
                )



class ApplicationRepository(ABC):
    _collection: Optional[Collection] = None

    @property
    @abstractmethod
    def collection_name(self) -> str:
        """Return collection name of the Repository"""
        pass

    @classmethod
    def collection(cls) -> Collection:
        if cls._collection is None:
            client = ApplicationRepositoryClient.get_client()
            # Get database name from config or use default
            try:
                db_name = ConfigService[str].get_value(key="mongodb.database_name")
            except Exception:
                # Extract database name from URI or use default
                try:
                    uri = ConfigService[str].get_value(key="mongodb.uri")
                    # Extract database name from URI (format: mongodb://host:port/dbname)
                    if "/" in uri:
                        db_name = uri.split("/")[-1].split("?")[0]  # Remove query params
                    else:
                        db_name = "test_db"  # Default database name
                except Exception:
                    db_name = "test_db"  # Default database name
            
            database = client.get_database(db_name)
            collection = database[cls.collection_name]

            # init hook
            cls.on_init_collection(collection)

            cls._collection = collection

        return cls._collection

    @classmethod
    def on_init_collection(cls, collection: Collection) -> bool:
        return False
