import datetime
from typing import Annotated

from fastapi import (
    Depends,
    HTTPException,
    status,
    Form,
    UploadFile,
    File,
    Query
)
from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    EmailStr,
    HttpUrl,
    field_validator,
    field_serializer
)

from src.database.models.accounts import UserGroupEnum, GenderEnum
from src.database.validators import accounts
from src.schemas.pagination import PaginationParams
from src.services.mixins import SortingOrderEnum


class UserRegistrationRequestSchema(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls, value: str) -> str:
        try:
            return accounts.validate_email(value)
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(error)
            )

    @field_validator("password", mode="before")
    @classmethod
    def validate_password(cls, value: str) -> str:
        try:
            return accounts.validate_password(value)
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(error)
            )


class UserRegistrationResponseSchema(BaseModel):
    id: int
    email: EmailStr


class ActivateUserAccountRequestSchema(BaseModel):
    activation_token: str
    email: EmailStr


class ReactivateUserAccountRequestSchema(BaseModel):
    email: EmailStr


class AccessTokenDetailResponseSchema(BaseModel):
    access_token: str
    token_type: str


class LoginRequestSchema(BaseModel):
    email: EmailStr
    password: str


class LoginResponseSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"


class LogoutRequestSchema(BaseModel):
    refresh_token: str


class UserGroupDetailSchema(BaseModel):
    name: str


class UserDetailResponseSchema(BaseModel):
    id: int
    email: EmailStr
    group: UserGroupDetailSchema

    @field_serializer("group")
    def serialize_into_str(self, group: UserGroupDetailSchema) -> str:
        return group.name


class UserListItemSchema(UserDetailResponseSchema):
    is_active: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime


class UserListResponseSchema(BaseModel):
    users: list[UserListItemSchema]
    total_users: int
    total_pages: int
    prev: str | None
    next: str | None

    model_config = ConfigDict(from_attributes=True)


class UserListQueryParams(PaginationParams):
    sort_by_created_at: SortingOrderEnum | None = Field(default=None)
    sort_by_updated_at: SortingOrderEnum | None = Field(default=None)
    search_by_email: str | None = Field(default=None)
    filter_by_is_active: bool | None = Field(default=None)
    filter_by_group: UserGroupEnum | None = Field(default=None)


UserListQuery = Annotated[UserListQueryParams, Query()]


class ChangeUserGroupRequestSchema(BaseModel):
    group: UserGroupEnum


class ChangeUserPasswordRequestSchema(BaseModel):
    old_password: str
    new_password: str

    @field_validator("new_password", mode="before")
    @classmethod
    def validate_new_password(cls, value: str) -> str:
        try:
            return accounts.validate_password(value)
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(error)
            )


class ResetUserPasswordRequestSchema(BaseModel):
    email: EmailStr

    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls, value: str) -> str:
        try:
            return accounts.validate_email(value)
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(error)
            )


class ResetPasswordCompleteRequestSchema(BaseModel):
    token: str
    email: EmailStr
    password: str

    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls, value: str) -> str:
        try:
            return accounts.validate_email(value)
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(error)
            )

    @field_validator("password", mode="before")
    @classmethod
    def validate_password(cls, value: str) -> str:
        try:
            return accounts.validate_password(value)
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(error)
            )


class RefreshAccessTokenRequestSchema(BaseModel):
    refresh_token: str
    email: EmailStr


class RefreshAccessTokenResponseSchema(BaseModel):
    access_token: str


class MessageResponseSchema(BaseModel):
    message: str


class UserProfileFormData(BaseModel):
    first_name: str | None = Form()
    last_name: str | None = Form()
    avatar: UploadFile | None = File(...)
    gender: GenderEnum | None = Form()
    date_of_birth: datetime.date | None = Form()
    info: str | None = Form()

    @classmethod
    def as_form(
        cls,
        first_name: str | None = Form(default=None),
        last_name: str | None = Form(default=None),
        avatar: UploadFile | None = File(default=None),
        gender: GenderEnum | None = Form(default=None),
        date_of_birth: datetime.date | None = Form(default=None),
        info: str | None = Form(default=None)
    ) -> "UserProfileFormData":
        return cls(
            first_name=first_name,
            last_name=last_name,
            avatar=avatar,
            gender=gender,
            date_of_birth=date_of_birth,
            info=info
        )


class UserProfileDetailResponseSchema(BaseModel):
    id: int | None
    first_name: str | None
    last_name: str | None
    avatar: HttpUrl | None
    gender: GenderEnum | None
    date_of_birth: datetime.date | None
    info: str | None


UserProfileForm = Annotated[
    UserProfileFormData,
    Depends(UserProfileFormData.as_form)
]


class NotificationDetailSchema(BaseModel):
    id: int
    created_at: datetime.datetime
    is_read: bool
    text: str


class NotificationListResponseSchema(BaseModel):
    notifications: list[NotificationDetailSchema]
    total_notifications: int
    total_pages: int
    prev: str | None
    next: str | None

    model_config = ConfigDict(from_attributes=True)


class NotificationListParams(PaginationParams):
    filter_by_user_id: int | None = None
    filter_by_is_read: bool | None = None

    model_config = ConfigDict(extra="forbid")


NotificationListQuery = Annotated[NotificationListParams, Query()]
