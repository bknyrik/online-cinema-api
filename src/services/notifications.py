from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from src.services import mixins
from src.database.models.accounts import UserModel, NotificationModel
from src.repositories.accounts import NotificationRepository



