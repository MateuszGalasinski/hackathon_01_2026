from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import get_settings

_settings = get_settings()

# Global database client
client: AsyncIOMotorClient = None
database = None


async def connect_to_mongo():
    """Create database connection"""
    global client, database
    client = AsyncIOMotorClient(_settings.MONGODB_URL)
    database = client[_settings.MONGODB_DATABASE_NAME]
    print(f"Connected to MongoDB: {_settings.MONGODB_DATABASE_NAME}")


async def close_mongo_connection():
    """Close database connection"""
    global client
    if client:
        client.close()
        print("Disconnected from MongoDB")


def get_database():
    """Get database instance"""
    return database
