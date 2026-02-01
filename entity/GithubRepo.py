from dataclasses import dataclass, asdict


@dataclass
class GithubRepo:
    name: str
    author: str
    url: str
    description: str
    readme: str

    def to_dict(self):
        return asdict(self)
