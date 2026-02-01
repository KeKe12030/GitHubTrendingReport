import json
from datetime import date

import requests

with open("config/feishu.json", "r") as f:
    config = json.load(f)

WEBHOOK_URL = config["webhook"]


def send_markdown(markdown_text: str, date_str: str | None = None) -> None:
    if date_str is None:
        date_str = date.today().isoformat()
    title = f"GitHub 热门项目速报 · {date_str}"
    payload = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": title,
                },
                "template": "blue",
            },
            "elements": [
                {
                    "tag": "markdown",
                    "content": markdown_text,
                }
            ],
        },
    }
    res = requests.post(WEBHOOK_URL, json=payload, timeout=10)
    res.raise_for_status()

