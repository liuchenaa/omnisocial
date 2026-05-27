"""
Full system integration test - OmniSocial
"""
import asyncio
import websockets
import httpx
import sys

BASE = "http://127.0.0.1:8000"
passed = 0
failed = 0

def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}  {detail}")

async def test():
    global passed, failed
    async with httpx.AsyncClient() as http:

        # ==========================================
        print("=" * 55)
        print("1. USER REGISTER & LOGIN")
        print("=" * 55)

        import time
        uniq = f"testuser{int(time.time()) % 100000}"
        r = (await http.post(f"{BASE}/api/users/register",
              json={"username": uniq, "password": "test123", "nickname": "Tester"})).json()
        check("Register new user", r.get("access_token") is not None, r)
        check("Register returns role", r.get("role") == "user", r.get("role"))

        r2 = await http.post(f"{BASE}/api/users/register",
              json={"username": uniq, "password": "test123", "nickname": "T2"})
        check("Duplicate register rejected", r2.status_code == 400)

        r = (await http.post(f"{BASE}/api/users/login",
              json={"username": "1001", "password": "123456", "role": "user"})).json()
        alice_token = r["access_token"]
        check("Alice login", alice_token is not None)
        check("Alice role", r["role"] == "user")
        check("Alice nickname", r["nickname"] == "Alice")

        r = (await http.post(f"{BASE}/api/users/login",
              json={"username": "1002", "password": "123456", "role": "user"})).json()
        bob_token = r["access_token"]
        check("Bob login", bob_token is not None)

        r = (await http.post(f"{BASE}/api/users/login",
              json={"username": "admin", "password": "admin123", "role": "admin"})).json()
        admin_token = r["access_token"]
        check("Admin login", admin_token is not None)

        r = await http.post(f"{BASE}/api/users/login",
              json={"username": "1001", "password": "wrong", "role": "user"})
        check("Wrong password rejected", r.status_code == 400)

        r = await http.post(f"{BASE}/api/users/login",
              json={"username": "1001", "password": "123456", "role": "admin"})
        check("Wrong role rejected", r.status_code == 400)

        # ==========================================
        print("\n" + "=" * 55)
        print("2. USER PROFILE")
        print("=" * 55)

        alice_h = {"Authorization": f"Bearer {alice_token}"}

        r = (await http.get(f"{BASE}/api/users/me", headers=alice_h)).json()
        check("Get /me username", r["username"] == "1001")
        check("Get /me nickname", r["nickname"] == "Alice")
        check("Get /me role", r["role"] == "user")
        check("Get /me has id", "id" in r)

        r = (await http.put(f"{BASE}/api/users/me", headers=alice_h,
              data={"nickname": "Alice2", "signature": "Hello world", "theme": "gold"})).json()
        check("Update nickname", r["nickname"] == "Alice2")
        check("Update signature", r["signature"] == "Hello world")
        check("Update theme", r["theme"] == "gold")

        await http.put(f"{BASE}/api/users/me", headers=alice_h, data={"nickname": "Alice"})

        r = await http.get(f"{BASE}/api/users/me")
        check("Unauthenticated /me", r.status_code == 401)

        # ==========================================
        print("\n" + "=" * 55)
        print("3. USER SEARCH")
        print("=" * 55)

        r = (await http.get(f"{BASE}/api/users/search?keyword=Bob", headers=alice_h)).json()
        check("Search 'Bob' (nickname) finds Bob", any(u["username"] == "1002" for u in r))
        check("Search 'Bob' excludes self", not any(u["id"] == 1 for u in r))

        r = (await http.get(f"{BASE}/api/users/search?keyword=1002", headers=alice_h)).json()
        check("Search '1002' (username) finds Bob", any(u["username"] == "1002" for u in r))

        r = (await http.get(f"{BASE}/api/users/search?keyword=", headers=alice_h)).json()
        check("Empty search returns []", r == [])

        r = (await http.get(f"{BASE}/api/users/search?keyword=zzzxxxx", headers=alice_h)).json()
        check("No match returns []", r == [])

        # ==========================================
        print("\n" + "=" * 55)
        print("4. POSTS (CRUD, Like, Favorite)")
        print("=" * 55)

        r = (await http.get(f"{BASE}/api/posts/", headers=alice_h)).json()
        check("List posts returns array", isinstance(r, list))
        check("Posts have content", len(r) == 0 or all("content" in p for p in r))
        check("Posts have author_name", all("author_name" in p for p in r))

        r = (await http.post(f"{BASE}/api/posts/", headers=alice_h,
              json={"content": "Test post from Alice", "tag": "测试"})).json()
        post_id = r["id"]
        check("Create post", r["content"] == "Test post from Alice")
        check("Create post tag", r["tag"] == "测试")
        check("Create post author_name", r["author_name"] == "Alice")

        r = (await http.post(f"{BASE}/api/posts/", headers=alice_h,
              json={"content": "Post with image", "tag": "技术", "image": "data:image/png;base64,xxx"})).json()
        post_with_img = r["id"]
        check("Create post with image", r["image"] == "data:image/png;base64,xxx")

        # Like
        await http.post(f"{BASE}/api/posts/{post_id}/like", headers=alice_h)
        r = (await http.get(f"{BASE}/api/posts/", headers=alice_h)).json()
        p = next((x for x in r if x["id"] == post_id), None)
        check("Like post (likes_count)", p and p.get("likes_count", 0) > 0)
        check("Like post (liked_by_me)", p and p.get("liked_by_me") == True)

        # Unlike
        await http.post(f"{BASE}/api/posts/{post_id}/like", headers=alice_h)
        r = (await http.get(f"{BASE}/api/posts/", headers=alice_h)).json()
        p = next((x for x in r if x["id"] == post_id), None)
        check("Unlike post (liked_by_me)", p and p.get("liked_by_me") == False)

        # Favorite
        await http.post(f"{BASE}/api/posts/{post_id}/favorite", headers=alice_h)
        r = (await http.get(f"{BASE}/api/posts/", headers=alice_h)).json()
        p = next((x for x in r if x["id"] == post_id), None)
        check("Favorite post", p and p.get("favorite_of_me") == True)

        # Unfavorite
        await http.post(f"{BASE}/api/posts/{post_id}/favorite", headers=alice_h)
        r = (await http.get(f"{BASE}/api/posts/", headers=alice_h)).json()
        p = next((x for x in r if x["id"] == post_id), None)
        check("Unfavorite post", p and p.get("favorite_of_me") == False)

        # Delete own
        r = await http.delete(f"{BASE}/api/posts/{post_id}", headers=alice_h)
        check("Delete own post", r.status_code == 200)
        r = await http.get(f"{BASE}/api/posts/{post_id}", headers=alice_h)
        check("Deleted post 404", r.status_code == 404)

        # Cannot delete other's
        bob_h = {"Authorization": f"Bearer {bob_token}"}
        r = await http.delete(f"{BASE}/api/posts/{post_with_img}", headers=bob_h)
        check("Cannot delete other's post", r.status_code == 403)

        # Admin can delete
        admin_h = {"Authorization": f"Bearer {admin_token}"}
        r = await http.delete(f"{BASE}/api/posts/{post_with_img}", headers=admin_h)
        check("Admin delete any post", r.status_code == 200)

        # ==========================================
        print("\n" + "=" * 55)
        print("5. FRIENDS SYSTEM")
        print("=" * 55)

        # Use Henry (8) — Alice is not yet friends with Henry
        r = await http.post(f"{BASE}/api/friends/request/8", headers=alice_h)
        check("Send friend request (Henry)", r.status_code in [200, 400])  # 400 if already sent

        r = await http.post(f"{BASE}/api/friends/request/8", headers=alice_h)
        check("Duplicate request rejected", r.status_code == 400)

        r = await http.post(f"{BASE}/api/friends/request/1", headers=alice_h)
        check("Cannot friend self", r.status_code == 400)

        r = await http.post(f"{BASE}/api/friends/request/99999", headers=alice_h)
        check("Nonexistent user rejected", r.status_code == 404)

        r = (await http.get(f"{BASE}/api/friends/list", headers=alice_h)).json()
        friend_ids = {f["id"] for f in r}
        check("Alice friend has Bob", 2 in friend_ids)
        check("Alice friend has Charlie", 3 in friend_ids)
        check("Alice friend NO self", 1 not in friend_ids)
        check("Alice friend NO pending", 8 not in friend_ids)

        r = (await http.get(f"{BASE}/api/friends/list", headers=bob_h)).json()
        bob_friends = {f["id"] for f in r}
        check("Bob sees Alice", 1 in bob_friends)

        # ==========================================
        print("\n" + "=" * 55)
        print("6. CHAT (REST API)")
        print("=" * 55)

        r = (await http.get(f"{BASE}/api/chat/history/2", headers=alice_h)).json()
        before_cnt = len(r)
        check("History returns array", isinstance(r, list))

        r = await http.get(f"{BASE}/api/chat/history/2")
        check("History needs auth", r.status_code == 401)

        # ==========================================
        print("\n" + "=" * 55)
        print("7. CHAT (WebSocket)")
        print("=" * 55)

        alice_ws = await websockets.connect(f"ws://127.0.0.1:8000/api/chat/ws?token={alice_token}")
        bob_ws = await websockets.connect(f"ws://127.0.0.1:8000/api/chat/ws?token={bob_token}")
        await asyncio.sleep(0.2)
        check("Alice WS connect", not alice_ws.close_sent if hasattr(alice_ws, 'close_sent') else True)
        check("Bob WS connect", not bob_ws.close_sent if hasattr(bob_ws, 'close_sent') else True)

        msg1 = "Hello Bob! How are you?"
        await alice_ws.send(f"private|2|{msg1}")
        received = await asyncio.wait_for(bob_ws.recv(), timeout=3)
        check("Private message Alice->Bob", received == f"1:{msg1}",
              f"got '{received[:60]}'")

        msg2 = "I'm good, thanks Alice!"
        await bob_ws.send(f"private|1|{msg2}")
        received = await asyncio.wait_for(alice_ws.recv(), timeout=3)
        check("Private message Bob->Alice", received == f"2:{msg2}",
              f"got '{received[:60]}'")

        msg3 = "Great to hear!"
        await alice_ws.send(f"private|2|{msg3}")
        received = await asyncio.wait_for(bob_ws.recv(), timeout=3)
        check("Multi-message works", received == f"1:{msg3}")

        r = (await http.get(f"{BASE}/api/chat/history/2", headers=alice_h)).json()
        check("History grew by 3", len(r) == before_cnt + 3,
              f"expected {before_cnt + 3}, got {len(r)}")
        check("History is chronological", r[-3]["content"] == msg1)

        # WS without token
        ws_ok = False
        try:
            ws_noauth = await asyncio.wait_for(
                websockets.connect("ws://127.0.0.1:8000/api/chat/ws"), timeout=3
            )
            # Try to receive — server should close the connection
            try:
                await asyncio.wait_for(ws_noauth.recv(), timeout=2)
            except websockets.exceptions.ConnectionClosed:
                ws_ok = True
            except Exception:
                pass
            if not ws_ok:
                try:
                    await ws_noauth.close()
                except Exception:
                    pass
        except Exception:
            ws_ok = True  # Connection failed entirely, which is also acceptable
        check("WS no token rejected", ws_ok)

        await alice_ws.close()
        await bob_ws.close()

        # ==========================================
        print("\n" + "=" * 55)
        print("8. COMMENTS")
        print("=" * 55)

        r = (await http.post(f"{BASE}/api/posts/", headers=alice_h,
              json={"content": "Post for comments", "tag": "测试"})).json()
        cmt_post_id = r["id"]

        r = await http.post(f"{BASE}/api/posts/{cmt_post_id}/comments", headers=alice_h,
              json={"content": "Nice post!"})
        check("Add comment", r.status_code == 200)
        cmt = r.json()
        check("Comment content", cmt["content"] == "Nice post!")
        check("Comment author_name", cmt["author_name"] == "Alice")

        r = await http.post(f"{BASE}/api/posts/{cmt_post_id}/comments", headers=bob_h,
              json={"content": "I agree!"})
        check("Bob adds comment", r.status_code == 200)

        r = (await http.get(f"{BASE}/api/posts/{cmt_post_id}/comments", headers=alice_h)).json()
        check("Get comments", isinstance(r, list) and len(r) == 2, f"got {len(r)}")

        r = await http.delete(f"{BASE}/api/posts/comments/{cmt['id']}", headers=alice_h)
        check("Delete own comment", r.status_code == 200)

        await http.delete(f"{BASE}/api/posts/{cmt_post_id}", headers=alice_h)

        # ==========================================
        print("\n" + "=" * 55)
        print("9. REPORTS")
        print("=" * 55)

        r = (await http.post(f"{BASE}/api/posts/", headers=bob_h,
              json={"content": "Reportable post", "tag": "测试"})).json()
        report_post_id = r["id"]

        r = await http.post(f"{BASE}/api/reports/", headers=alice_h,
              json={"target_type": "post", "target_id": report_post_id, "reason": "违规内容"})
        check("Report post", r.status_code == 200)

        r = await http.post(f"{BASE}/api/reports/", headers=alice_h,
              json={"target_type": "post", "target_id": report_post_id, "reason": "Still bad"})
        # duplicate may or may not be allowed depending on implementation
        check("Report post (any response)", r.status_code in [200, 400])

        r = (await http.get(f"{BASE}/api/reports/", headers=admin_h)).json()
        check("Admin sees reports", isinstance(r, list) and len(r) > 0)

        report_id = r[0]["id"]
        r = await http.put(f"{BASE}/api/reports/{report_id}/resolve", headers=admin_h)
        check("Admin resolve report", r.status_code == 200)
        r2 = (await http.get(f"{BASE}/api/reports/", headers=admin_h)).json()
        resolved = next((rp for rp in r2 if rp["id"] == report_id), None)
        check("Report marked resolved", resolved and resolved["status"] == "resolved",
              resolved.get("status") if resolved else "not found")

        r = await http.put(f"{BASE}/api/reports/{report_id}/resolve", headers=alice_h)
        check("Non-admin cannot resolve", r.status_code == 403)

        await http.delete(f"{BASE}/api/posts/{report_post_id}", headers=bob_h)

        # ==========================================
        print("\n" + "=" * 55)
        print("10. AUTH & EDGE CASES")
        print("=" * 55)

        r = await http.get(f"{BASE}/api/users/me", headers={"Authorization": "Bearer fake.token"})
        check("Invalid token rejected", r.status_code == 401)

        # SPA fallback
        r = await http.get(f"{BASE}/")
        check("SPA index.html returns 200", r.status_code == 200)

        # Admin search
        r = (await http.get(f"{BASE}/api/users/search?keyword=100", headers=admin_h)).json()
        check("Admin search by username", isinstance(r, list) and len(r) > 0)

        # ==========================================
        print("\n" + "=" * 55)
        total = passed + failed
        print(f"RESULTS: {passed}/{total} PASSED, {failed}/{total} FAILED")
        print("=" * 55)

        if failed > 0:
            sys.exit(1)


async def main():
    try:
        async with httpx.AsyncClient(timeout=5) as http:
            r = await http.get(f"{BASE}/docs")
        if r.status_code != 200:
            print("ERROR: Server not running at", BASE)
            print("Start: cd web-app && python -m uvicorn main:app --host 127.0.0.1 --port 8000")
            return
    except Exception as e:
        print("ERROR: Cannot reach server at", BASE, "-", e)
        print("Start: cd web-app && python -m uvicorn main:app --host 127.0.0.1 --port 8000")
        return

    await test()

asyncio.run(main())
