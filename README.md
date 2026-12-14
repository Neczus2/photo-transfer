# Photo Transfer

[![Tests](https://github.com/Neczus2/photo-transfer/actions/workflows/tests.yml/badge.svg)](https://github.com/Neczus2/photo-transfer/actions/workflows/tests.yml)

Photo Transfer is a small Flask app for transferring photos from a phone to a computer over a local Wi-Fi network. Uploads are saved on the computer running the app; they are not sent to a cloud service.

## Features

- Create a transfer session and display a QR code for opening the phone upload page.
- Upload multiple photos from a phone and show accepted and rejected counts.
- Validate image format, file size, and image dimensions before saving.
- Expire the active session after 120 seconds.

## Technology

Python, Flask, Pillow, qrcode, HTML, CSS, and JavaScript. Pytest for tests, Docker for running in a container, and GitHub Actions for continuous integration.

## Project structure

```text
app.py                  Flask application entry point
config.py               Upload and session limits
routes/upload.py        Pages, QR code, and upload route
services/               Session and image handling
tests/                  Pytest suite
templates/              HTML templates
static/                 CSS and JavaScript
shared_photos/           Local destination for uploaded photos (created as needed)
requirements.txt         Python dependencies
requirements-dev.txt     Runtime and test dependencies
Dockerfile               Container image for the app
docker-compose.yml       Container run configuration
.github/workflows/       GitHub Actions test pipeline
```

## Requirements

- Python 3.11 or newer (or Docker on Linux, see below)
- A computer and phone connected to the same Wi-Fi network

## Install and run

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`, then start the app with `.\.venv\Scripts\python.exe app.py`.

### Linux or macOS

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On the computer running the app, open the address printed in the terminal, `http://127.0.0.1:5000`. Scan the QR code with your phone, choose photos, and submit them. The QR code contains the computer's local network address and a session token. Uploaded files are stored in a timestamped folder under `shared_photos/`.

If the app cannot determine a local network address, connect the computer to Wi-Fi and select **Try again**.

### Firewall

The phone connects to the computer on port 5000, so the firewall must allow incoming connections on that port from the local network.

- **Windows:** when Windows Defender Firewall asks about Python on first start, allow access on **Private networks** and make sure the Wi-Fi network profile is set to *Private*.
- **macOS:** allow incoming connections for Python when prompted, or in **System Settings > Network > Firewall > Options**.
- **Linux:** if a firewall is active, open the port, for example `sudo ufw allow 5000/tcp` (ufw) or `sudo firewall-cmd --add-port=5000/tcp` (firewalld).

## Run with Docker

```sh
mkdir -p shared_photos
docker compose up --build
```

Then open `http://127.0.0.1:5000` on the computer, as above. Uploaded photos are saved to `shared_photos/` in the project folder through a bind mount. Stop the app with `Ctrl+C`, or with `docker compose down` when it runs in the background (`docker compose up -d`).

The container uses host networking (`network_mode: host`), because the app reads the computer's Wi-Fi address for the QR code and accepts desktop requests only from loopback. With the default bridge network, the QR code would contain the container's internal address and the desktop page would return 403.

- **Linux:** fully supported.
- **Windows and macOS:** Docker Desktop runs containers inside a virtual machine, so the detected address belongs to that machine and the phone cannot reach it. Run the app directly with Python as described above.

The container runs as a non-root user with UID 1000. If your Linux user has a different UID, make `shared_photos/` writable for UID 1000, for example with `sudo chown 1000:1000 shared_photos`.

## Run tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```

The suite contains 17 tests covering sessions, desktop access rules, image validation, and upload limits.

GitHub Actions runs the tests on every push and pull request with Python 3.11, 3.12, and 3.13, and checks that the Docker image builds. The workflow is defined in `.github/workflows/tests.yml`.

## Limits and security

- Up to 20 photos per request, 15 MB per file, and 100 MB per request.
- Accepted formats are JPEG, PNG, and WebP. Saved files use `.jpg`, `.png`, or `.webp` based on their detected format.
- The session creation page (`/`) and QR code (`/qr`) accept requests only from loopback addresses. Phones connect over Wi-Fi via `/upload/<token>`.
- Only one active session is supported; starting a new session replaces the previous one. Each session lasts 120 seconds.
- Run the app directly on a trusted local Wi-Fi network. Uploads use unencrypted HTTP, and anyone on the network with the active upload link can submit files. Avoid exposing port 5000 to the internet or forwarding requests through a reverse proxy on the same computer, where they can appear to come from loopback.
- Old photo folders are not removed automatically. Remove them manually when they are no longer needed.
- In the exceptional case of a write error followed by a failure to remove the partial file, an incomplete file may remain in the destination folder.


## Screenshots

### 1. Desktop - Active session and QR code

![Desktop view with QR code](photos/1.png)

### 2. Mobile - Photo upload

![Mobile upload page](photos/2.png)

### 3. Mobile - Upload completed

![Mobile upload confirmation](photos/3.png)

### 4. Desktop - Session expired

![Desktop session expired screen](photos/4.png)
