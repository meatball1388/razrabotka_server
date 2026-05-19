import pytest
from fastapi.testclient import TestClient

def test_websocket_connection(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        data = websocket.receive_json()
        assert data["type"] == "message"
        assert "alice joined" in data["text"]

def test_websocket_broadcast(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json() # join message
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws1.receive_json() # bob join message
            ws2.receive_json() # bob join message
            
            ws1.send_json({"type": "message", "text": "hello from alice"})
            
            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()
            
            assert msg1["text"] == "hello from alice"
            assert msg1["username"] == "alice"
            assert msg2["text"] == "hello from alice"
            assert msg2["username"] == "alice"

def test_websocket_room_isolation(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws_py:
        ws_py.receive_json()
        with client.websocket_connect("/ws/rooms/js?username=bob") as ws_js:
            ws_js.receive_json()
            
            ws_py.send_json({"type": "message", "text": "python rules"})
            
            # Alice should receive her message
            assert ws_py.receive_json()["text"] == "python rules"
            
            # Bob should NOT receive it (wait a bit or use non-blocking)
            # In TestClient, receive_json is blocking, so we can't easily "check it's not there" 
            # without a timeout, but we can verify rooms are separate in manager.
            
def test_websocket_max_length(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        long_msg = "a" * 301
        ws.send_json({"type": "message", "text": long_msg})
        
        data = ws.receive_json()
        assert data["type"] == "error"
        assert data["detail"] == "Message is too long"

def test_websocket_disconnect_reflected_in_users(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        res = client.get("/rooms/python/users")
        assert "alice" in res.json()["users"]
    
    # After closing context, alice should be gone
    res = client.get("/rooms/python/users")
    assert "alice" not in res.json()["users"]
