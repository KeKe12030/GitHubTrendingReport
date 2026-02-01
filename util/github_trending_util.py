import base64
import json

import requests

with open("config/github.json", "r") as f:
    config = json.load(f)

GITHUB_REPO_URL_PREFIX = "https://github.com/{author}/"
TRENDING_API_BASE_URL = config["trending-url"]
README_API_BASE_URL = config["readme-url"]
TOKEN = config["token"]

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}


def trending_api() -> dict:
    res_raw = requests.get(TRENDING_API_BASE_URL, timeout=10)
    res_raw.raise_for_status()
    return res_raw.json()


def readme(author: str, repo: str) -> str:
    real_url = README_API_BASE_URL.format(author=author, repo=repo)
    res_raw = requests.get(real_url, headers=headers, timeout=10)
    res_raw.raise_for_status()
    res = res_raw.json()
    readme_base64 = res["content"]
    readme = base64.b64decode(readme_base64, ).decode("utf-8")
    return readme


def get_repo(author: str, url: str) -> str:
    prefix = GITHUB_REPO_URL_PREFIX.format(author=author)
    return url.removeprefix(prefix)
