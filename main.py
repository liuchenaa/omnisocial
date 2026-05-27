import os
import sys
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import engine, Base
from models import User, Post, Friend, Message, Comment, Report
from routers import users, posts, friends, chat, reports
from auth import hash_password
from datetime import datetime, timedelta

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="OmniSocial API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/api/users")
app.include_router(posts.router, prefix="/api/posts")
app.include_router(friends.router, prefix="/api/friends")
app.include_router(chat.router, prefix="/api/chat")
app.include_router(reports.router, prefix="/api/reports")

# ========== 静态文件服务 (SPA fallback) ==========
if getattr(sys, 'frozen', False):
    static_dir = Path(sys._MEIPASS)
else:
    static_dir = Path(__file__).parent / "frontend" / "dist"

if (static_dir / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(static_dir / "assets")), name="assets")

@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    """SPA fallback：所有非 API 路径返回 index.html"""
    # API 路径由上方路由处理，这里只服务静态文件和 SPA
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404)
    file_path = static_dir / full_path
    if file_path.exists() and file_path.is_file():
        return FileResponse(file_path)
    return FileResponse(static_dir / "index.html")


# ========== 虚假数据填充函数 ==========
def seed_fake_data():
    """如果数据库中没有用户和动态，则自动填充虚假数据"""
    from database import SessionLocal
    db = SessionLocal()
    
    # 检查是否已有用户
    existing_users = db.query(User).count()
    if existing_users > 0:
        db.close()
        return  # 已有数据，不重复填充
    
    print("[*] 数据库为空，正在填充虚假数据...")
    
    # 1. 创建虚假用户
    fake_users = [
        User(username="1001", hashed_password=hash_password("123456"), nickname="Alice", theme="default", default_tag="技术", created_at=datetime.utcnow() - timedelta(days=10)),
        User(username="1002", hashed_password=hash_password("123456"), nickname="Bob", theme="default", default_tag="生活", created_at=datetime.utcnow() - timedelta(days=8)),
        User(username="1003", hashed_password=hash_password("123456"), nickname="Charlie", theme="gold", default_tag="艺术", created_at=datetime.utcnow() - timedelta(days=7)),
        User(username="1004", hashed_password=hash_password("123456"), nickname="Diana", theme="default", default_tag="活动", created_at=datetime.utcnow() - timedelta(days=6)),
        User(username="1005", hashed_password=hash_password("123456"), nickname="Eve", theme="green", default_tag="技术", created_at=datetime.utcnow() - timedelta(days=5)),
        User(username="1006", hashed_password=hash_password("123456"), nickname="Frank", theme="default", default_tag="生活", created_at=datetime.utcnow() - timedelta(days=4)),
        User(username="1007", hashed_password=hash_password("123456"), nickname="Grace", theme="gold", default_tag="艺术", created_at=datetime.utcnow() - timedelta(days=3)),
        User(username="1008", hashed_password=hash_password("123456"), nickname="Henry", theme="default", default_tag="技术", created_at=datetime.utcnow() - timedelta(days=2)),
        User(username="1009", hashed_password=hash_password("123456"), nickname="Ivy", theme="green", default_tag="活动", created_at=datetime.utcnow() - timedelta(days=1)),
        User(username="1010", hashed_password=hash_password("123456"), nickname="Jack", theme="default", default_tag="生活", created_at=datetime.utcnow()),
        User(username="admin", hashed_password=hash_password("admin123"), nickname="管理员", role="admin", theme="default", default_tag="", created_at=datetime.utcnow() - timedelta(days=14)),
    ]
    for u in fake_users:
        db.add(u)
    db.commit()
    print(f"[+] 已创建 {len(fake_users)} 个虚假用户")
    
    # 2. 创建虚假好友关系
    fake_friends = [
        Friend(user_id=1, friend_id=2, status="accepted"),
        Friend(user_id=1, friend_id=3, status="accepted"),
        Friend(user_id=2, friend_id=4, status="accepted"),
        Friend(user_id=3, friend_id=5, status="accepted"),
        Friend(user_id=4, friend_id=1, status="accepted"),
        Friend(user_id=5, friend_id=2, status="pending"),
        Friend(user_id=6, friend_id=1, status="pending"),
        Friend(user_id=7, friend_id=3, status="accepted"),
    ]
    for f in fake_friends:
        db.add(f)
    db.commit()
    print(f"[+] 已创建 {len(fake_friends)} 条虚假好友关系")
    
    # 3. 创建虚假动态（帖子）
    fake_posts = [
        Post(content="今天刚完成了一个 AI 项目，效果超棒！分享给大家看看 🚀", tag="技术", image="", user_id=1, created_at=datetime.utcnow() - timedelta(hours=2)),
        Post(content="分享一幅最近画的数字插画 🎨，希望大家喜欢！", tag="艺术", image="", user_id=2, created_at=datetime.utcnow() - timedelta(hours=5)),
        Post(content="有没有人一起组队参加黑客松？🏆 求靠谱队友！", tag="活动", image="", user_id=3, created_at=datetime.utcnow() - timedelta(hours=8)),
        Post(content="周末去爬山了，风景很美 ⛰️ 推荐大家也去户外走走", tag="生活", image="", user_id=4, created_at=datetime.utcnow() - timedelta(hours=12)),
        Post(content="新学了一个 Vue3 的骚操作，原来组合式 API 可以这样用！", tag="技术", image="", user_id=5, created_at=datetime.utcnow() - timedelta(hours=18)),
        Post(content="最近在读一本关于设计的好书，推荐给所有设计师 📖", tag="艺术", image="", user_id=6, created_at=datetime.utcnow() - timedelta(hours=24)),
        Post(content="公司年会抽到了一等奖！太开心了 😆🎁", tag="生活", image="", user_id=7, created_at=datetime.utcnow() - timedelta(hours=30)),
        Post(content="下周有一个线上技术分享会，讲微服务架构，有人想听吗？", tag="技术", image="", user_id=8, created_at=datetime.utcnow() - timedelta(hours=36)),
        Post(content="熬夜写代码的第 N 天...咖啡是我的好朋友 ☕", tag="生活", image="", user_id=9, created_at=datetime.utcnow() - timedelta(hours=42)),
        Post(content="分享一张昨天拍的夕阳照片，太美了 🌇", tag="生活", image="", user_id=10, created_at=datetime.utcnow() - timedelta(hours=48)),
        Post(content="推荐一个开源项目：FastAPI + Vue3 全栈社交平台，值得学习！", tag="技术", image="", user_id=1, created_at=datetime.utcnow() - timedelta(hours=54)),
        Post(content="今天去看了艺术展，灵感爆棚！回来就开始创作 🖌️", tag="艺术", image="", user_id=2, created_at=datetime.utcnow() - timedelta(hours=60)),
        Post(content="有没有人玩原神？加好友一起刷副本呀~", tag="活动", image="", user_id=3, created_at=datetime.utcnow() - timedelta(days=3)),
        Post(content="健身打卡第 30 天！坚持就是胜利 💪", tag="生活", image="", user_id=4, created_at=datetime.utcnow() - timedelta(days=3)),
        Post(content="Python 3.14 马上要发布了，新特性抢先看 👀", tag="技术", image="", user_id=5, created_at=datetime.utcnow() - timedelta(days=4)),
    ]
    for p in fake_posts:
        db.add(p)
    db.commit()
    print(f"[+] 已创建 {len(fake_posts)} 条虚假动态")
    
    # 4. 创建虚假点赞（让一些帖子有赞）
    from models import post_likes, post_favorites
    # 手动插入点赞数据
    likes_data = [
        {"user_id": 1, "post_id": 2},
        {"user_id": 1, "post_id": 3},
        {"user_id": 2, "post_id": 1},
        {"user_id": 2, "post_id": 5},
        {"user_id": 3, "post_id": 1},
        {"user_id": 3, "post_id": 4},
        {"user_id": 4, "post_id": 1},
        {"user_id": 4, "post_id": 2},
        {"user_id": 5, "post_id": 1},
        {"user_id": 5, "post_id": 3},
        {"user_id": 6, "post_id": 7},
        {"user_id": 7, "post_id": 8},
        {"user_id": 8, "post_id": 9},
    ]
    for ld in likes_data:
        db.execute(post_likes.insert().values(**ld))
    
    # 虚假收藏
    favorites_data = [
        {"user_id": 1, "post_id": 2},
        {"user_id": 1, "post_id": 5},
        {"user_id": 2, "post_id": 1},
        {"user_id": 3, "post_id": 1},
        {"user_id": 4, "post_id": 3},
        {"user_id": 5, "post_id": 2},
    ]
    for fd in favorites_data:
        db.execute(post_favorites.insert().values(**fd))
    
    db.commit()
    print("[+] 已创建虚假点赞和收藏数据")
    print("[+] 虚假数据填充完成！")
    
    db.close()


# 启动时填充虚假数据
@app.on_event("startup")
def startup_event():
    seed_fake_data()