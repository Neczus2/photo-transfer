const expirationTimestamp = Number(
    document.body.dataset.expiration
);

const countdownElement = document.getElementById("countdown");
const timerElement = document.getElementById("session-timer");
let timerInterval = null;

function updateTimer() {
    const currentTime = Date.now() / 1000;
    const remainingTime = Math.max(
        0,
        Math.ceil(expirationTimestamp - currentTime)
    );

    const minutes = Math.floor(remainingTime / 60);
    const seconds = remainingTime % 60;

    countdownElement.textContent =
        `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;

    if (remainingTime <= 0) {
        clearInterval(timerInterval);
        timerInterval = null;
        timerElement.textContent = "Session expired";

        // Reload the phone page to show the expired-session message.
        if (window.location.pathname.startsWith("/upload/")) {
            window.location.reload();
        } else {
            // Hide the expired QR code on the desktop.
            const qrImage = document.querySelector('img[src="/qr"]');

            if (qrImage) {
                qrImage.hidden = true;
            }

            const newSessionForm = document.getElementById("new-session-form");

            if (newSessionForm) {
                newSessionForm.hidden = false;
            }
        }
    }
}

if (Number.isFinite(expirationTimestamp) && countdownElement && timerElement) {
    timerInterval = setInterval(updateTimer, 1000);
    updateTimer();
}
