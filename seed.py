# backend/seed.py
# 运行此脚本可以向数据库中插入测试用虚假数据
# 执行：python seed.py

from database import SessionLocal, engine, Base
from models import User, Post, Friend, Message
from auth import hash_password
from datetime import datetime, timedelta
import random

def seed():
    # 创建所有表（如果还没有的话）
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # 检查是否已有数据，避免重复插入
    if db.query(User).count() > 0:
        print("数据库中已有用户，不再重复插入种子数据。")
        db.close()
        return

    # 1. 创建 10 个虚假用户
    fake_users = []
    for i in range(1, 11):
        user = User(
            username=f"user{i}",
            hashed_password=hash_password("123456"),
            nickname=f"测试{i}号",
            theme=random.choice(["default", "gold", "green"]),
            default_tag=random.choice(["技术", "生活", "艺术", "活动", ""]),
            created_at=datetime.now() - timedelta(days=random.randint(1, 60))
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        fake_users.append(user)

    # 2. 创建 20 条虚假动态（由不同用户发布）
    sample_contents = [
        "今天刚完成了一个 AI 项目，效果超棒！",
        "分享一幅最近画的数字插画 🎨",
        "有没有人一起组队参加黑客松？",
        "周末打算去徒步，有一起的吗？",
        "终于把毕设的 FastAPI 部分调通了，泪目……",
        "推荐一本书《人月神话》，软件开发必读。",
        "最近在学习 Vue3，组合式 API 真香。",
        "刚看了《奥本海默》，核爆场面太震撼。",
        "今天下午3点线上会议，大家别忘了。",
        "中午食堂的糖醋排骨不错。",
        "代码写累了，来杯咖啡 ☕️",
        "Python 3.13 出了，性能提升不少。",
        "有没有人用 Svelte 做项目？感觉如何？",
        "明天去面试，祝我好运吧！",
        "最近股市波动好大，有谁做量化交易的吗？",
        "分享一下我的桌面布局，极简风格。",
        "测试动态，请忽略。",
        "公司团建去了秦皇岛，玩得很开心。",
        "周末科技馆免费开放，带孩子去了。",
        "新买了一台机械键盘，打字手感绝了。"
    ]

    tags = ["技术", "生活", "艺术", "活动", ""]

    for i in range(20):
        user = random.choice(fake_users)
        post = Post(
            content=random.choice(sample_contents),
            tag=random.choice(tags),
            image="",   # 暂不填图片
            user_id=user.id,
            created_at=datetime.now() - timedelta(hours=random.randint(0, 168))
        )
        db.add(post)

    # 3. 添加一些点赞和收藏关系（使用中间表直接插入）
    # 由于我们使用了多对多关系，可以通过 SQL 直接插入一些数据
    # 为简单起见，这里先跳过复杂关系，只是让帖子有基本的点赞计数（0 即可）
    # 如果你需要丰富点赞收藏数据，可以继续扩展

    # 4. 添加几个好友关系（部分 accepted，部分 pending）
    # 示例：user1 与 user2 成为好友
    if len(fake_users) >= 2:
        friend1 = Friend(user_id=fake_users[0].id, friend_id=fake_users[1].id, status="accepted")
        friend2 = Friend(user_id=fake_users[2].id, friend_id=fake_users[1].id, status="pending")
        db.add(friend1)
        db.add(friend2)

    db.commit()
    print("种子数据插入成功！")
    db.close()

if __name__ == "__main__":
    seed()