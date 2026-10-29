"""Start the site: .venv/Scripts/python flask_app.py  ->  http://127.0.0.1:8000

Set ADMIN_TOKEN (Review screen password) and SECRET_KEY in the environment
before letting anyone else reach the server.
"""

import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8000)), debug=bool(os.environ.get("DEBUG")))
