from flask import Flask

from config import configure_app
from routes.upload import register_routes


app = Flask(__name__)
configure_app(app)
register_routes(app)


if __name__ == "__main__":
    print("Open on this computer: http://127.0.0.1:5000", flush=True)
    app.run(host="0.0.0.0", port=5000, debug=False, use_debugger=False)
