# Photo Transfer

Photo Transfer is a small Flask app for transferring photos from a phone to a computer over a local Wi-Fi network. Uploads are saved on the computer running the app; they are not sent to a cloud service.

## Features

- Create a transfer session and display a QR code for opening the phone upload page.
- Upload multiple photos from a phone and show accepted and rejected counts.
- Validate image format, file size, and image dimensions before saving.
- Expire the active session after 120 seconds.

## Technology

Python, Flask, Pillow, qrcode, HTML, CSS, and JavaScript.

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
```

## Requirements

- Python 3.9 or newer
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

## Run tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```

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
