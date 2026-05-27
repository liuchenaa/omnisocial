from fastapi import APIRouter, Depends, HTTPException, Query, Form
from sqlalchemy.orm import Session
from schemas import UserCreate, LoginRequest, LoginResponse, Token, UserOut
from auth import hash_password, verify_password, create_access_token, get_db, get_current_user
from models import User

router = APIRouter(tags=["users"])

@router.post("/register", response_model=Token)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    hashed = hash_password(user.password)
    nickname = user.nickname.strip() if user.nickname.strip() else user.username
    db_user = User(username=user.username, hashed_password=hashed, nickname=nickname)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    token = create_access_token(data={"sub": db_user.username})
    return {"access_token": token, "token_type": "bearer", "role": db_user.role, "nickname": db_user.nickname}

@router.post("/login", response_model=LoginResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == req.username).first()
    if not db_user or not verify_password(req.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    if req.role == "admin" and db_user.role != "admin":
        raise HTTPException(status_code=400, detail="该账号不是管理员，请选择普通用户登录")
    token = create_access_token(data={"sub": db_user.username, "role": db_user.role})
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": db_user.role,
        "nickname": db_user.nickname,
        "message": "登录成功"
    }

@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=UserOut)
def update_me(
    nickname: str = Form(None),
    theme: str = Form(None),
    default_tag: str = Form(None),
    avatar: str = Form(None),
    signature: str = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if nickname is not None:
        current_user.nickname = nickname
    if theme is not None:
        current_user.theme = theme
    if default_tag is not None:
        current_user.default_tag = default_tag
    if avatar is not None:
        current_user.avatar = avatar
    if signature is not None:
        current_user.signature = signature
    db.commit()
    db.refresh(current_user)
    return current_user

@router.get("/search", response_model=list[UserOut])
def search_users(
    keyword: str = Query(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not keyword:
        return []
    return db.query(User).filter(
        (User.username.contains(keyword)) | (User.nickname.contains(keyword)),
        User.id != current_user.id
    ).limit(50).all()
