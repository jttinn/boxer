# File: run.py
# Version: 1.1.0
# Last updated: 2026-02-10
# Description:
#   Development entry point for the Boxer Flask app.
#   Uses app factory pattern and supports local debug execution.

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)