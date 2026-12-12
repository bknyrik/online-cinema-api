from datetime import timezone, datetime, timedelta

from sqlalchemy import (
    Column,
    Integer,
    String,
    Enum,
    DateTime,
    ForeignKey,
    Boolean,
    UniqueConstraint,
    Text,
    Date,
    func,
    text
)
from sqlalchemy.orm import relationship
from enum import StrEnum, auto

from src.database.models.base import Base
from src.database.models.rating import FavoriteMovieModel
from src.database.models import shopping as shopping_models


class UserGroupEnum(StrEnum):
    USER = auto()
    MODERATOR = auto()
    ADMIN = auto()


class UserGroupModel(Base):
    __tablename__ = "user_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(
        Enum(UserGroupEnum),
        default=UserGroupEnum.USER,
        nullable=False,
        unique=True
    )
    users = relationship(
        "UserModel",
        cascade="all, delete-orphan",
        back_populates="group"
    )


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=False, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )
    group_id = Column(
        Integer,
        ForeignKey("user_groups.id", ondelete="CASCADE"),
        nullable=False
    )
    group = relationship(UserGroupModel, back_populates="users")
    activation_token = relationship(
        "ActivationTokenModel",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    password_reset_token = relationship(
        "PasswordResetTokenModel",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    refresh_tokens = relationship(
        "RefreshTokenModel",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    profile = relationship(
        "UserProfileModel",
        back_populates="user",
        cascade="all, delete-orphan",
        uselist=False
    )
    cart = relationship(
        "CartModel",
        back_populates="user",
        cascade="all, delete-orphan",
        uselist=False
    )
    orders = relationship(
        shopping_models.OrderModel,
        back_populates="user",
        cascade="all, delete-orphan"
    )
    payments = relationship(
        shopping_models.PaymentModel,
        back_populates="user",
        cascade="all, delete-orphan"
    )


def get_expiration_date(td: timedelta = timedelta(days=1)) -> datetime:
    return datetime.now(timezone.utc) + td


class AbstractTokenModel(Base):
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    token = Column(
        String(255),
        unique=True,
        nullable=False,
    )
    expires_at = Column(
        DateTime(timezone=True),
        default=get_expiration_date,
        onupdate=get_expiration_date,
        nullable=False
    )
    user_id = Column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    @property
    def has_expired(self) -> bool:
        return datetime.now(timezone.utc) >= self.expires_at


class ActivationTokenModel(AbstractTokenModel):
    __tablename__ = "activation_tokens"

    user = relationship(UserModel, back_populates="activation_token")

    __table_args__ = (UniqueConstraint("user_id"),)


class PasswordResetTokenModel(AbstractTokenModel):
    __tablename__ = "password_reset_tokens"

    user = relationship(UserModel, back_populates="password_reset_token")

    __table_args__ = (UniqueConstraint("user_id"),)


class RefreshTokenModel(AbstractTokenModel):
    __tablename__ = "refresh_tokens"

    user = relationship(UserModel, back_populates="refresh_tokens")


class GenderEnum(StrEnum):
    MAN = auto()
    WOMAN = auto()


class UserProfileModel(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    avatar = Column(String(255), nullable=True)
    gender = Column(Enum(GenderEnum), nullable=True)
    date_of_birth = Column(Date, nullable=True)
    info = Column(Text, nullable=True)
    user = relationship(
        UserModel,
        back_populates="profile",
    )
    favorite_movies = relationship(
        FavoriteMovieModel,
        back_populates="profile",
        cascade="all, delete-orphan"
    )
    movie_likes = relationship(
        "MovieLikeModel",
        back_populates="profile",
        cascade="all, delete-orphan"
    )
    movie_comments = relationship(
        "MovieCommentModel",
        back_populates="profile",
        cascade="all, delete-orphan"
    )
    comment_replies = relationship(
        "CommentReplyModel",
        back_populates="profile",
        cascade="all, delete-orphan"
    )
    rates = relationship(
        "MovieRateModel",
        back_populates="profile",
        cascade="all, delete-orphan"
    )
    comment_likes = relationship(
        "CommentLikeModel",
        back_populates="profile",
        cascade="all, delete-orphan"
    )


class NotificationModel(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    is_read = Column(
        Boolean,
        server_default=text("false"),
        nullable=False
    )
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    text = Column(Text, nullable=False)
