from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas import FriendOut
from auth import get_db, get_current_user
from models import User, Friend

router = APIRouter(tags=["friends"])

@router.post("/request/{friend_id}")
def send_request(friend_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if friend_id == current_user.id:
        raise HTTPException(status_code=400, detail="不能添加自己")
    friend = db.query(User).filter(User.id == friend_id).first()
    if not friend:
        raise HTTPException(status_code=404, detail="用户不存在")
    existing = db.query(Friend).filter(
        ((Friend.user_id == current_user.id) & (Friend.friend_id == friend_id)) |
        ((Friend.user_id == friend_id) & (Friend.friend_id == current_user.id))
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="好友关系已存在或已发送请求")
    req = Friend(user_id=current_user.id, friend_id=friend_id, status="pending")
    db.add(req)
    db.commit()
    return {"detail": "请求已发送"}

@router.post("/accept/{friend_id}")
def accept_request(friend_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    req = db.query(Friend).filter(
        Friend.user_id == friend_id,
        Friend.friend_id == current_user.id,
        Friend.status == "pending"
    ).first()
    if not req:
        raise HTTPException(status_code=404, detail="没有待处理的请求")
    req.status = "accepted"
    db.commit()
    return {"detail": "已接受"}

@router.get("/list", response_model=list[FriendOut])
def friend_list(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    friends = db.query(Friend).filter(
        ((Friend.user_id == current_user.id) | (Friend.friend_id == current_user.id)) &
        (Friend.status == "accepted")
    ).all()
    result = []
    for f in friends:
        other_id = f.friend_id if f.user_id == current_user.id else f.user_id
        other = db.query(User).filter(User.id == other_id).first()
        if other:
            result.append(FriendOut(id=other.id, username=other.username, nickname=other.nickname))
    return result

@router.get("/requests", response_model=list[FriendOut])
def pending_requests(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reqs = db.query(Friend).filter(Friend.friend_id == current_user.id, Friend.status == "pending").all()
    result = []
    for r in reqs:
        user = db.query(User).filter(User.id == r.user_id).first()
        if user:
            result.append(FriendOut(id=user.id, username=user.username, nickname=user.nickname))
    return result