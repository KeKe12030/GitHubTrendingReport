from dataclasses import dataclass, asdict

from entity.GithubRepo import GithubRepo


@dataclass
class GithubRepoSum:
    name: str
    author: str
    url: str
    description: str
    summary: str

    def __init__(self, repo: GithubRepo, summary_res: str):
        self.name = repo.name
        self.author = repo.author
        self.url = repo.url
        self.description = repo.description
        self.summary = summary_res

    def to_dict(self):
        return asdict(self)
