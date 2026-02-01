import json
from typing import Any, Dict, List, Union

from ai.base_agent import BaseAgent
from ai.text_utils import tokenize

with open("config/agents.json", "r") as f:
    config = json.load(f)["digest"]

TOKEN_THRESHOLD: int = config["token_threshold"]


class DigestAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            base_url=config["base_url"],
            api_key=config["api_key"],
            model_name=config["model"],
            system_prompt=config["system_prompt"],
            map_prompt=config["map_prompt"],
            reduce_prompt=config["reduce_prompt"],
            direct_user_template="```json\n{input}\n```",
            map_user_template="```json\n{input}\n```",
            reduce_user_template="```json\n{input}\n```",
            parse_map_json=True,
        )

    def digest(self, message: str) -> str:
        tokens = tokenize(message)
        if len(tokens) <= TOKEN_THRESHOLD:
            return self.direct_chain.invoke({"input": message}).content
        data: Union[List[Any], Dict[str, Any]] = json.loads(message)
        if isinstance(data, dict) and "repos" in data:
            raw_repos = data.get("repos") or []
            date = data.get("date")
        else:
            raw_repos = data
            date = None
        map_results: List[Dict[str, Any]] = []
        for item in raw_repos:
            map_input = json.dumps(item, ensure_ascii=False)
            map_res = self.map_chain.invoke({"input": map_input})
            map_results.append(map_res)
        reduce_input_obj: Dict[str, Any] = {"repos": map_results}
        if date is not None:
            reduce_input_obj["date"] = date
        reduce_input = json.dumps(reduce_input_obj, ensure_ascii=False)
        return self.reduce_chain.invoke({"input": reduce_input}).content

    def summary(self, message: str) -> str:
        return self.digest(message)
