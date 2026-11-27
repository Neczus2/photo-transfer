from datetime import datetime
from io import BytesIO

import pytest
from PIL import Image

from app import app
from config import MAX_FILES, SESSION_TIMEOUT
from routes import upload as upload_routes
from services import image_handler, session


PHONE = {"REMOTE_ADDR": "192.168.1.24"}


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setitem(app.config, "TESTING", True)
    monkeypatch.setattr(upload_routes, "UPLOAD_FOLDER", tmp_path)
    monkeypatch.setattr(upload_routes, "get_local_ip", lambda: "192.168.1.10")
    monkeypatch.setattr(session, "active_session_token", None)
    monkeypatch.setattr(session, "active_transfer_folder", None)
    monkeypatch.setattr(session, "active_session_last_activity", None)
    return app.test_client()


@pytest.fixture
def upload_url(client):
    assert client.get("/").status_code == 200
    return f"/upload/{session.active_session_token}"


def image_file(image_format):
    stream = BytesIO()
    with Image.new("RGB", (4, 4)) as image:
        image.save(stream, format=image_format)
    stream.seek(0)
    return stream


@pytest.mark.parametrize("route", ["/", "/qr"])
def test_desktop_routes_reject_remote_clients(client, upload_url, route):
    response = client.get(
        route, environ_overrides=PHONE, headers={"X-Forwarded-For": "127.0.0.1"}
    )
    assert response.status_code == 403
    assert session.active_session_token == upload_url.rsplit("/", 1)[1]


def test_new_session_replaces_previous_token(client, upload_url):
    qr = client.get("/qr")
    assert qr.status_code == 200
    assert qr.mimetype == "image/png"
    assert client.get(upload_url, environ_overrides=PHONE).status_code == 200
    assert client.get("/").status_code == 200
    assert client.get(upload_url, environ_overrides=PHONE).status_code == 403


def test_expired_session(client, upload_url, monkeypatch):
    monkeypatch.setattr(session, "active_session_last_activity", datetime.now() - SESSION_TIMEOUT)
    assert client.get("/qr").status_code == 410
    assert client.get(upload_url, environ_overrides=PHONE).status_code == 403
    assert client.post(upload_url, environ_overrides=PHONE).status_code == 403


def test_invalid_token(client, upload_url):
    assert client.get("/upload/%C3%A9", environ_overrides=PHONE).status_code == 403


def test_network_unavailable(client, upload_url, monkeypatch):
    monkeypatch.setattr(upload_routes, "get_local_ip", lambda: None)
    assert client.get("/qr").status_code == 503
    response = client.get("/")
    assert response.status_code == 503
    assert b"Try again" in response.data


def test_local_ip_lookup_handles_socket_error(monkeypatch):
    def unavailable_socket(*args):
        raise OSError("Network unavailable")

    monkeypatch.setattr(upload_routes.socket, "socket", unavailable_socket)
    assert upload_routes.get_local_ip() is None


@pytest.mark.parametrize(
    "image_format, filename, extension",
    [("JPEG", "photo", ".jpg"), ("PNG", "photo.exe", ".png"), ("WEBP", "photo.jpg", ".webp")],
)
def test_upload_uses_detected_extension(client, upload_url, image_format, filename, extension):
    photo = image_file(image_format)
    expected = photo.getvalue()
    response = client.post(
        upload_url, data={"photos": (photo, filename)}, environ_overrides=PHONE
    )
    assert response.status_code == 200
    saved_file, = session.active_transfer_folder.iterdir()
    assert saved_file.name.endswith(f"_photo{extension}")
    assert saved_file.read_bytes() == expected


def test_invalid_files_are_rejected(client, upload_url):
    corrupt_png = BytesIO(image_file("PNG").getvalue()[:40])
    response = client.post(
        upload_url,
        data={"photos": [
            (BytesIO(), "empty.jpg"),
            (BytesIO(b"not an image"), "fake.jpg"),
            (corrupt_png, "corrupt.png"),
            (image_file("GIF"), "unsupported.png"),
        ]},
        environ_overrides=PHONE,
    )
    assert response.status_code == 200
    assert b"Photos rejected: <strong>4</strong>" in response.data
    assert not session.active_transfer_folder.exists()


def test_no_files(client, upload_url):
    assert client.post(upload_url, environ_overrides=PHONE).status_code == 400


def test_file_count_limit(client, upload_url):
    response = client.post(
        upload_url,
        data={"photos": [(image_file("PNG"), "photo.png") for _ in range(MAX_FILES + 1)]},
        environ_overrides=PHONE,
    )
    assert response.status_code == 400
    assert not session.active_transfer_folder.exists()


@pytest.mark.parametrize("limit", ["MAX_FILE_SIZE", "MAX_IMAGE_DIMENSION", "MAX_IMAGE_PIXELS"])
def test_individual_image_limits(client, upload_url, monkeypatch, limit):
    monkeypatch.setattr(image_handler, limit, 3)
    response = client.post(upload_url, data={"photos": (image_file("PNG"), "photo.png")})
    assert response.status_code == 200
    assert b"Photos rejected: <strong>1</strong>" in response.data
    assert not session.active_transfer_folder.exists()


def test_total_request_limit(client, upload_url, monkeypatch):
    monkeypatch.setitem(app.config, "MAX_CONTENT_LENGTH", 64)
    response = client.post(upload_url, data={"photos": (image_file("PNG"), "photo.png")})
    assert response.status_code == 413
    assert not session.active_transfer_folder.exists()
