"""
End-to-end test: chat messages, friend list, WebSocket
"""
import asyncio
import websockets
import httpx
import json

BASE = "http://127.0.0.1:8000"

async def test():
    async with httpx.AsyncClient() as http:
        # 1. Login as Alice and Bob
        print("=" * 50)
        print("1. Login")
        r1 = (await http.post(f"{BASE}/api/users/login", json={"username": "1001", "password": "123456", "role": "user"})).json()
        r2 = (await http.post(f"{BASE}/api/users/login", json={"username": "1002", "password": "123456", "role": "user"})).json()
        alice_token = r1["access_token"]
        bob_token = r2["access_token"]
        print(f"   Alice token: {alice_token[:30]}... nickname={r1['nickname']}")
        print(f"   Bob token:   {bob_token[:30]}... nickname={r2['nickname']}")

        # 2. Alice's friends list — she should NOT see herself
        print("\n" + "=" * 50)
        print("2. Alice friends list (should NOT include Alice)")
        headers = {"Authorization": f"Bearer {alice_token}"}
        r = (await http.get(f"{BASE}/api/friends/list", headers=headers)).json()
        for f in r:
            print(f"   id={f['id']}, nickname={f['nickname']}, username={f['username']}")
            assert f['id'] != 1, "FAIL: Alice sees herself in friends list!"
        print("   >> PASS: Alice does NOT see herself in friends list")

        # 3. Bob's friends list
        print("\n" + "=" * 50)
        print("3. Bob friends list")
        headers = {"Authorization": f"Bearer {bob_token}"}
        r = (await http.get(f"{BASE}/api/friends/list", headers=headers)).json()
        for f in r:
            print(f"   id={f['id']}, nickname={f['nickname']}, username={f['username']}")
        bob_friends_ids = {f['id'] for f in r}
        assert 1 in bob_friends_ids, "FAIL: Alice should be Bob's friend!"

        # 4. Chat history (may have previous messages)
        print("\n" + "=" * 50)
        print("4. Chat history Alice-Bob")
        r = (await http.get(f"{BASE}/api/chat/history/2", headers={"Authorization": f"Bearer {alice_token}"})).json()
        before_count = len(r)
        print(f"   Existing messages: {before_count}")

        # 5. WebSocket test: Alice sends to Bob
        print("\n" + "=" * 50)
        print("5. WebSocket real-time message test")

        # Connect Alice's WebSocket
        alice_ws = await websockets.connect(f"ws://127.0.0.1:8000/api/chat/ws?token={alice_token}")
        print("   Alice WebSocket connected")

        # Connect Bob's WebSocket
        bob_ws = await websockets.connect(f"ws://127.0.0.1:8000/api/chat/ws?token={bob_token}")
        print("   Bob WebSocket connected")

        await asyncio.sleep(0.3)

        # Alice sends private message to Bob
        test_msg = "Bob你还好吗"
        print(f"   Alice sends: '{test_msg}'")
        await alice_ws.send(f"private|2|{test_msg}")

        # Bob receives
        received = await asyncio.wait_for(bob_ws.recv(), timeout=3)
        print(f"   Bob receives: '{received}'")
        assert received == f"1:{test_msg}", f"FAIL: Expected '1:{test_msg}', got '{received}'"
        print("   >> PASS: Bob received Alice's message in real-time")

        # 6. Verify message in database
        print("\n" + "=" * 50)
        print("6. Check history after message")
        r = (await http.get(f"{BASE}/api/chat/history/2", headers={"Authorization": f"Bearer {alice_token}"})).json()
        print(f"   Messages: {len(r)} (was {before_count} before)")
        assert len(r) == before_count + 1, f"FAIL: Expected {before_count + 1} messages, got {len(r)}"
        assert r[-1]["content"] == test_msg, f"FAIL: Wrong content: {r[-1]['content']}"
        assert r[-1]["sender_id"] == 1, f"FAIL: Wrong sender: {r[-1]['sender_id']}"
        assert r[-1]["receiver_id"] == 2, f"FAIL: Wrong receiver: {r[-1]['receiver_id']}"
        print("   >> PASS: Message persisted correctly in database")

        # Cleanup
        await alice_ws.close()
        await bob_ws.close()

        print("\n" + "=" * 50)
        print("ALL TESTS PASSED!")

asyncio.run(test())
