import json

from ai.base_agent import BaseAgent
from ai.text_utils import chunk_tokens, tokenize

with open("config/agents.json", "r") as f:
    config = json.load(f)["summary"]

TOKEN_THRESHOLD: int = config["token_threshold"]


class SummaryAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            base_url=config["base_url"],
            api_key=config["api_key"],
            model_name=config["model"],
            system_prompt=config["system_prompt"],
            map_prompt=config["map_prompt"],
            reduce_prompt=config["reduce_prompt"],
            direct_user_template="```json\n{input}\n```",
            map_user_template="{input}",
            reduce_user_template="```json\n{input}\n```",
            parse_map_json=True,
        )

    def summary(self, message: str) -> str:
        repo = json.loads(message)
        readme_text = repo.get("readme", "") or ""
        cleaned_readme = readme_text
        repo["readme"] = cleaned_readme
        tokens = tokenize(cleaned_readme)
        if len(tokens) <= TOKEN_THRESHOLD:
            direct_input = json.dumps(repo, ensure_ascii=False)
            return self.direct_chain.invoke({"input": direct_input}).content
        chunks = chunk_tokens(tokens, 5000, 500)
        map_results = []
        for index, chunk in enumerate(chunks):
            chunk_text = " ".join(chunk)
            map_input_obj = {
                "name": repo.get("name", ""),
                "author": repo.get("author", ""),
                "url": repo.get("url", ""),
                "description": repo.get("description", ""),
                "chunk_index": index,
                "total_chunks": len(chunks),
                "readme_chunk": chunk_text,
            }
            map_input = json.dumps(map_input_obj, ensure_ascii=False)
            map_res = self.map_chain.invoke({"input": map_input})
            map_results.append(map_res)
        reduce_input_obj = {
            "name": repo.get("name", ""),
            "author": repo.get("author", ""),
            "url": repo.get("url", ""),
            "description": repo.get("description", ""),
            "chunk_summaries": map_results,
        }
        reduce_input = json.dumps(reduce_input_obj, ensure_ascii=False)
        return self.reduce_chain.invoke({"input": reduce_input}).content
