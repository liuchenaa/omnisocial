from pydantic import BaseModel
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    password: str
    nickname: str = ""

class LoginRequest(BaseModel):
    username: str
    password: str
    role: str = "user"  # user / admin

class UserOut(BaseModel):
    id: int
    username: str
    nickname: str | None = ""
    role: str | None = "user"
    theme: str | None = "default"
    default_tag: str | None = ""
    avatar: str | None = ""
    signature: str | None = ""
    created_at: datetime
    class Config:
        from_attributes = True

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    nickname: str
    message: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str = "user"
    nickname: str = ""

class PostCreate(BaseModel):
    content: str
    tag: str = ""
    image: str = ""

class PostOut(BaseModel):
    id: int
    content: str
    tag: str
    image: str | None = ""
    user_id: int
    author_name: str | None = None
    author_avatar: str | None = ""
    likes_count: int = 0
    favorites_count: int = 0
    comments_count: int = 0
    liked_by_me: bool = False
    favorite_of_me: bool = False
    created_at: datetime
    class Config:
        from_attributes = True

class CommentCreate(BaseModel):
    content: str

class CommentOut(BaseModel):
    id: int
    content: str
    user_id: int
    post_id: int
    author_name: str | None = None
    created_at: datetime
    class Config:
        from_attributes = True

class ReportCreate(BaseModel):
    target_type: str = "post"
    target_id: int
    reason: str = ""

class ReportOut(BaseModel):
    id: int
    reporter_id: int
    target_type: str
    target_id: int
    reason: str
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

class FriendOut(BaseModel):
    id: int
    username: str
    nickname: str

class MessageOut(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    content: str
    created_at: datetime
    class Config:
        from_attributes = True
