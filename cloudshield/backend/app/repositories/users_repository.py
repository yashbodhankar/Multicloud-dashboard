from app.database.collections import USERS
from app.repositories.base_repository import BaseMongoRepository
from app.utils.mongo import serialize_document


class UsersRepository(BaseMongoRepository):
    collection_name = USERS

    async def get_by_email(self, email: str) -> dict | None:
        document = await self.collection.find_one({"email": email.lower()})
        return serialize_document(document)

    async def get_by_verification_token_hash(self, token_hash: str) -> dict | None:
        document = await self.collection.find_one({"email_verification_token_hash": token_hash})
        return serialize_document(document)

    async def get_by_password_reset_token_hash(self, token_hash: str) -> dict | None:
        document = await self.collection.find_one({"password_reset_token_hash": token_hash})
        return serialize_document(document)
