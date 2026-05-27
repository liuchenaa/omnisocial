from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas import PostCreate, PostOut, CommentCreate, CommentOut
from auth import get_db, get_current_user
from models import Post, User, Comment
from datetime import datetime

router = APIRouter(tags=["posts"])

@router.post("/", response_model=PostOut)
def create_post(post: PostCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_post = Post(
        content=post.content, tag=post.tag, image=post.image,
        user_id=current_user.id, created_at=datetime.utcnow()
    )
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return format_post(new_post, current_user.id)

@router.get("/", response_model=list[PostOut])
def list_posts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    posts = db.query(Post).order_by(Post.created_at.desc()).all()
    return [format_post(p, current_user.id) for p in posts]

@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="动态不存在")
    return format_post(post, current_user.id)

@router.delete("/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="动态不存在")
    # 管理员或作者可删除
    if current_user.role != "admin" and post.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除")
    # 先删除关联评论
    db.query(Comment).filter(Comment.post_id == post_id).delete()
    db.delete(post)
    db.commit()
    return {"detail": "已删除"}

@router.post("/{post_id}/like")
def like_post(post_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="动态不存在")
    if current_user in post.liked_by:
        post.liked_by.remove(current_user)
    else:
        post.liked_by.append(current_user)
    db.commit()
    return {"detail": "ok"}

@router.post("/{post_id}/favorite")
def favorite_post(post_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="动态不存在")
    if current_user in post.favorited_by:
        post.favorited_by.remove(current_user)
    else:
        post.favorited_by.append(current_user)
    db.commit()
    return {"detail": "ok"}

# ========== 评论 ==========
@router.get("/{post_id}/comments", response_model=list[CommentOut])
def get_comments(post_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    comments = db.query(Comment).filter(Comment.post_id == post_id).order_by(Comment.created_at.asc()).all()
    return [format_comment(c) for c in comments]

@router.post("/{post_id}/comments", response_model=CommentOut)
def add_comment(post_id: int, comment: CommentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="动态不存在")
    c = Comment(content=comment.content, user_id=current_user.id, post_id=post_id)
    db.add(c)
    db.commit()
    db.refresh(c)
    return format_comment(c)

@router.delete("/comments/{comment_id}")
def delete_comment(comment_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    c = db.query(Comment).filter(Comment.id == comment_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="评论不存在")
    if current_user.role != "admin" and c.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除")
    db.delete(c)
    db.commit()
    return {"detail": "已删除"}

def format_comment(c: Comment) -> dict:
    return {
        "id": c.id, "content": c.content, "user_id": c.user_id,
        "post_id": c.post_id,
        "author_name": c.author.nickname or c.author.username if c.author else "Unknown",
        "created_at": c.created_at
    }

def format_post(post: Post, current_user_id: int) -> dict:
    return {
        "id": post.id, "content": post.content, "tag": post.tag,
        "image": post.image, "user_id": post.user_id,
        "author_name": post.author.nickname or post.author.username if post.author else "Unknown",
        "author_avatar": post.author.avatar if post.author else "",
        "likes_count": len(post.liked_by),
        "favorites_count": len(post.favorited_by),
        "comments_count": len(post.comments) if post.comments else 0,
        "liked_by_me": any(u.id == current_user_id for u in post.liked_by),
        "favorite_of_me": any(u.id == current_user_id for u in post.favorited_by),
        "created_at": post.created_at
    }
