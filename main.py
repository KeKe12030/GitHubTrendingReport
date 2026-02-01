import json
from ai.digest_agent import DigestAgent
from ai.summary_agent import SummaryAgent
from entity.GithubRepo import GithubRepo
from entity.GithubRepoSum import GithubRepoSum
from util.feishu_bot_util import send_markdown
from util.github_trending_util import trending_api, readme, get_repo

readme

# 1. 获取今日榜单
trending_repos = trending_api()

repos:list[GithubRepo] = []

summary_agent = SummaryAgent()

for trending_repo in trending_repos:
    # 解析每个仓库的 README
    url = trending_repo["url"]
    author = trending_repo["author"]
    repoName = get_repo(author, url)
    readmeContent = readme(author=author, repo=repoName)
    repos.append(
        GithubRepo(name=trending_repo["name"], author=author, url=url, description=trending_repo["description"],
                   readme=readmeContent))

summary_repos: list[dict] = []

for repo in repos:
    json_content = json.dumps(repo.to_dict(), ensure_ascii=False)
    summary_res = summary_agent.summary(json_content)
    sum = GithubRepoSum(repo, summary_res)
    summary_repos.append(sum.to_dict())

# 将所有的 summary_repos 汇总
total_sum_json = json.dumps(summary_repos, ensure_ascii=False)

digest_agent = DigestAgent()

result = digest_agent.summary(total_sum_json)

send_markdown(result)