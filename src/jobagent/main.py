"""Uruchomienie aplikacji: serwer lokalny i otwarcie przeglądarki."""

import argparse
import threading
import webbrowser

import uvicorn

from jobagent import config
from jobagent.web.app import create_app


def run() -> None:
    parser = argparse.ArgumentParser(prog="jobagent", description="Find Work Agent")
    parser.add_argument("--port", type=int, default=config.PORT)
    parser.add_argument(
        "--no-browser", action="store_true", help="nie otwieraj przeglądarki po starcie"
    )
    args = parser.parse_args()

    url = f"http://{config.HOST}:{args.port}"
    if not args.no_browser:
        threading.Timer(1.0, webbrowser.open, [url]).start()

    print(f"Find Work Agent działa pod adresem {url} (Ctrl+C kończy)")
    uvicorn.run(create_app(), host=config.HOST, port=args.port, log_level="warning")


if __name__ == "__main__":
    run()
