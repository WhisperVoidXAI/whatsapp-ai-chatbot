def test_health(make_client):
    body = make_client().get("/health").json()
    assert body["status"] == "ok"


def test_chat_replies_and_keeps_history(make_client, model):
    client = make_client()
    assert client.post("/chat", json={"user_id": "u1", "message": "hi"}).json() == {"reply": "echo: hi"}
    client.post("/chat", json={"user_id": "u1", "message": "again"})

    history, message = model.calls[-1]
    assert message == "again"
    assert [(t.role, t.content) for t in history] == [("user", "hi"), ("assistant", "echo: hi")]

    stored = client.get("/chat/u1/history").json()
    assert [m["role"] for m in stored] == ["user", "assistant", "user", "assistant"]


def test_history_window_is_limited(make_client, model):
    client = make_client()
    for i in range(5):
        client.post("/chat", json={"user_id": "u1", "message": f"m{i}"})
    history, _ = model.calls[-1]
    assert len(history) == 4


def test_users_are_isolated(make_client, model):
    client = make_client()
    client.post("/chat", json={"user_id": "a", "message": "secret"})
    client.post("/chat", json={"user_id": "b", "message": "hello"})
    assert model.calls[-1][0] == []


def test_chat_validation(make_client):
    client = make_client(max_message_length=5)
    assert client.post("/chat", json={"user_id": "u", "message": ""}).status_code == 422
    assert client.post("/chat", json={"message": "x"}).status_code == 422
    assert client.post("/chat", json={"user_id": "u", "message": "too long"}).status_code == 413
