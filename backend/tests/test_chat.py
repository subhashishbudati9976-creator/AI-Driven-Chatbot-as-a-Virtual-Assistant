from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_create_and_list_sessions():
    """Test session creation and listing via API."""
    create_res = client.post("/api/sessions", json={"title": "Test Session"})
    assert create_res.status_code == 201
    session_data = create_res.json()
    assert "id" in session_data
    assert session_data["title"] == "Test Session"

    session_id = session_data["id"]

    # List sessions
    list_res = client.get("/api/sessions")
    assert list_res.status_code == 200
    sessions = list_res.json()
    assert any(s["id"] == session_id for s in sessions)


def test_send_chat_message():
    """Test sending a chat message to /api/chat endpoint."""
    chat_res = client.post(
        "/api/chat",
        json={"content": "Hello Virtual Assistant!"}
    )
    assert chat_res.status_code == 200
    data = chat_res.json()
    assert "session_id" in data
    assert "user_message" in data
    assert "assistant_message" in data
    assert data["user_message"]["content"] == "Hello Virtual Assistant!"
    assert data["assistant_message"]["role"] == "assistant"


def test_empty_chat_message_validation():
    """Test sending an empty message returns HTTP 400."""
    chat_res = client.post(
        "/api/chat",
        json={"content": "   "}
    )
    assert chat_res.status_code == 400
    assert "detail" in chat_res.json()


def test_session_detail_and_delete():
    """Test fetching session details with history and deleting session."""
    # Create session & chat
    chat_res = client.post(
        "/api/chat",
        json={"content": "What is DevOps?"}
    )
    session_id = chat_res.json()["session_id"]

    # Fetch session details
    detail_res = client.get(f"/api/sessions/{session_id}")
    assert detail_res.status_code == 200
    detail_data = detail_res.json()
    assert len(detail_data["messages"]) >= 2

    # Delete session
    del_res = client.delete(f"/api/sessions/{session_id}")
    assert del_res.status_code == 204

    # Verify session no longer exists
    get_res = client.get(f"/api/sessions/{session_id}")
    assert get_res.status_code == 404


def test_nonexistent_session_404():
    """Test requesting or deleting a non-existent session ID returns HTTP 404."""
    fake_id = "non-existent-uuid-12345"
    get_res = client.get(f"/api/sessions/{fake_id}")
    assert get_res.status_code == 404

    del_res = client.delete(f"/api/sessions/{fake_id}")
    assert del_res.status_code == 404
