## 项目简介

本项目用于自动获取 GitHub 当日热门项目（Trending），读取各仓库的 README，通过大模型生成简明结构化摘要，并将当日热门项目的汇总解读以卡片形式推送到飞书群，实现「GitHub 热门项目每日简报」的自动化播报。

整体流程：

- 调用配置好的 Trending 接口拉取当日热门仓库列表
- 使用 GitHub API 获取每个仓库的 README 内容
- 利用大模型对每个 README 进行分块摘要（Summary）
- 对所有项目摘要再次聚合消化（Digest）
- 通过飞书机器人以 Markdown 卡片形式推送日报

---

## 功能特性

- 自动抓取 GitHub Trending 仓库信息（名称、作者、链接、简介等）
- 通过 GitHub API 拉取 README 并做基础清洗
- 使用 Map-Reduce 方式对长 README 做分块总结，控制 token 长度
- 再次聚合多个项目摘要，生成适合群播的每日解读
- 通过飞书自定义机器人，以交互卡片 + Markdown 形式推送
- 所有大模型参数与密钥通过配置文件管理，方便切换模型服务商

---

## 目录结构（核心部分）

- `main.py`：入口脚本，串联 Trending 拉取、README 抓取、摘要和 Digest，以及飞书推送
- `ai/`
  - `base_agent.py`：通用大模型调用封装，基于 LangChain `ChatOpenAI`
  - `summary_agent.py`：针对单个仓库 README 的总结 Agent（支持长文本分块 Map-Reduce）
  - `digest_agent.py`：对多仓库摘要进行二次 Digest 的 Agent
  - `text_utils.py`：README 清洗、分词与分块工具
- `entity/`
  - `GithubRepo.py`：GitHub 仓库实体类，包含 name/author/url/description/readme
  - `GithubRepoSum.py`：带有 summary 字段的汇总实体
- `util/`
  - `github_trending_util.py`：封装 Trending 接口调用、README 拉取与仓库名解析
  - `feishu_bot_util.py`：飞书机器人 Markdown 卡片发送工具
- `config/`
  - `github.example.json`：GitHub 接口配置示例（Trending 接口地址、README API、Token）
  - `feishu.example.json`：飞书机器人 Webhook 配置示例
  - `agents.example.json`：大模型调用配置示例（base_url、api_key、model、token 阈值等）

> 实际运行时请根据示例创建对应的 `.json` 配置文件，详见下文。

---

## 环境与依赖

- Python 3.10+
- 已安装并可访问的 GitHub API（需 Personal Access Token）
- 可访问的大模型服务（当前示例为 SiliconFlow 兼容 OpenAI 接口）
- 可用的飞书自定义机器人 Webhook

项目未提供 `requirements.txt`，可以根据实际情况安装依赖，典型依赖包括（仅供参考）：

```bash
pip install \
  requests \
  langchain-core \
  langchain-openai
```

建议使用虚拟环境（如 `python -m venv .venv`）进行依赖隔离。

---

## 配置说明

### 1. GitHub 接口配置

参考示例文件：`config/github.example.json`

```json
{
  "trending-url": "http://localhost:8180",
  "readme-url": "https://api.github.com/repos/{author}/{repo}/readme",
  "token": "ghp_***"
}
```

- `trending-url`：提供 Trending 列表的接口地址，需要返回包含仓库基本信息的 JSON 数组（至少包括 `name`、`author`、`url`、`description` 字段）
- `readme-url`：读取 README 的 GitHub API 地址模板，保持 `{author}` 和 `{repo}` 占位符
- `token`：GitHub Personal Access Token（建议仅赋予必要只读权限）

运行前请创建实际配置文件：

```bash
cp config/github.example.json config/github.json
```

并将其中的 `token` 等字段替换为真实值。

### 2. 飞书机器人配置

参考示例文件：`config/feishu.example.json`

```json
{
  "webhook": "https://open.feishu.cn/open-apis/bot/v2/hook/***"
}
```

同样创建实际配置文件并填入真实 Webhook：

```bash
cp config/feishu.example.json config/feishu.json
```

### 3. 大模型 Agent 配置

参考示例文件：`config/agents.example.json`

```json
{
  "summary": {
    "base_url": "https://api.xxx.com/v1",
    "api_key": "sk-***",
    "model": "Pro/moonshotai/Kimi-K2-Instruct-0905",
    "token_threshold": 24000
  },
  "digest": {
    "base_url": "https://api.xxx.com/v1",
    "api_key": "sk-***",
    "model": "Pro/moonshotai/Kimi-K2.5",
    "token_threshold": 24000
  }
}
```

字段含义：

- `base_url`：大模型服务的 OpenAI 兼容接口地址
- `api_key`：访问大模型的密钥
- `model`：具体模型名称
- `token_threshold`：单次调用的 token 阈值，超过时会自动走 Map-Reduce 分块逻辑

创建实际配置文件并填入真实参数：

```bash
cp config/agents.example.json config/agents.json
```

> 仓库中的 `.gitignore` 已忽略所有真实的 `config/**/*.json`，仅保留 `*.example.json`，避免密钥意外提交到版本库。

---

## 快速开始

1. 克隆项目

```bash
git clone https://github.com/<your-name>/github-start-daily.git
cd github-start-daily
```

2. 创建并激活虚拟环境（可选但推荐）

```bash
python -m venv .venv
source .venv/bin/activate  # Windows 使用 .venv\Scripts\activate
```

3. 安装依赖

```bash
pip install requests langchain-core langchain-openai
```

4. 配置 GitHub / 飞书 / 大模型参数  
   按上一节说明，创建并编辑：

- `config/github.json`
- `config/feishu.json`
- `config/agents.json`

5. 启动 Trending 接口服务
   - 项目假定 `config/github.json` 中的 `trending-url` 地址可返回当日 Trending 仓库列表
   - 你可以自建一个服务，或将其指向现有的 Trending API（需要返回格式与 `util/github_trending_util.py` 的使用方式兼容）

6. 运行每日简报

```bash
python main.py
```

成功运行后，程序会：

- 调用 Trending 接口获取今日热门仓库
- 拉取每个仓库 README，生成项目摘要
- 对所有项目摘要进行 Digest，组合成一份 Markdown 报告
- 通过飞书机器人发送到指定群聊

---

## 运行流程说明

1. `util.github_trending_util.trending_api()` 调用配置好的 Trending 接口，获取当日仓库列表。
2. 对每个仓库：
   - 使用 `util.github_trending_util.readme()` 通过 GitHub API 读取 README（Base64 解码）；
   - 封装为 `entity.GithubRepo` 对象。
3. `ai.SummaryAgent.summary()` 对单个仓库 README 做 Map-Reduce 摘要，得到结构化 summary。
4. 将所有项目转换为 `entity.GithubRepoSum` 并序列化为列表 JSON。
5. `ai.DigestAgent.summary()` 对整个列表进行 Digest，生成适合群播的 Markdown 文本。
6. `util.feishu_bot_util.send_markdown()` 将结果以飞书交互卡片形式推送。

---

## 注意事项

- 请务必不要将真实的 `config/*.json` 上传到公开仓库，所有密钥应只保留在本地或安全的配置管理系统中。
- Trending 接口的返回格式需要与 `main.py` 中的使用保持一致（字段名、数据结构），否则需要自行调整代码。
- 如需切换模型服务商，只需修改 `config/agents.json` 中的 `base_url` / `model` / `api_key` 即可。

---

## 后续计划

- 支持多种推送渠道（企业微信、钉钉等）
- 提供 Web 管理界面配置 Trending 源与推送策略
