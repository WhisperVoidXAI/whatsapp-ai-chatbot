import hashlib
import hmac
import json

from app.services.whatsapp import parse_webhook, verify_signature


def webhook(msg_id="wamid.1", text="مرحبا", msg_type="text"):
    message = {"id": msg_id, "from": "966500000000", "type": msg_type}
    if msg_type == "text":
        message["text"] = {"body": text}
    return {"entry": [{"changes": [{"value": {"messages": [message]}}]}]}


def test_verify_webhook(make_client):
    client = make_client()
    ok = client.get(
        "/whatsapp", params={"hub.mode": "subscribe", "hub.verify_token": "verify-me", "hub.challenge": "12345"}
    )
    assert ok.status_code == 200 and ok.text == "12345"
    bad = client.get(
        "/whatsapp", params={"hub.mode": "subscribe", "hub.verify_token": "nope", "hub.challenge": "1"}
    )
    assert bad.status_code == 403


def test_text_message_gets_reply(make_client, whatsapp):
    res = make_client().post("/whatsapp", json=webhook())
    assert res.json() == {"status": "ok", "received": 1}
    assert whatsapp.sent == [("966500000000", "echo: مرحبا")]


def test_duplicate_delivery_is_ignored(make_client, whatsapp, model):
    client = make_client()
    client.post("/whatsapp", json=webhook())
    client.post("/whatsapp", json=webhook())
    assert len(model.calls) == 1
    assert len(whatsapp.sent) == 1


def test_non_text_message(make_client, whatsapp, model):
    make_client().post("/whatsapp", json=webhook(msg_type="image"))
    assert model.calls == []
    assert "النصية" in whatsapp.sent[0][1]


def test_status_updates_are_ignored(make_client, whatsapp):
    payload = {"entry": [{"changes": [{"value": {"statuses": [{"id": "x"}]}}]}]}
    assert make_client().post("/whatsapp", json=payload).json()["received"] == 0
    assert whatsapp.sent == []


def test_invalid_json(make_client):
    assert make_client().post("/whatsapp", content=b"{not json").status_code == 400


def test_signature_enforced_when_secret_set(make_client, whatsapp):
    client = make_client(whatsapp_app_secret="s3cret")
    body = json.dumps(webhook()).encode()
    assert client.post("/whatsapp", content=body).status_code == 401
    sig = "sha256=" + hmac.new(b"s3cret", body, hashlib.sha256).hexdigest()
    res = client.post("/whatsapp", content=body, headers={"X-Hub-Signature-256": sig})
    assert res.status_code == 200
    assert len(whatsapp.sent) == 1


def test_parse_webhook_handles_garbage():
    assert parse_webhook({}) == []
    assert parse_webhook({"entry": [{"changes": [{"value": {"messages": [{"type": "text"}]}}]}]}) == []


def test_verify_signature_rejects_missing_header():
    assert not verify_signature("k", b"x", None)
    assert not verify_signature("k", b"x", "md5=abc")
