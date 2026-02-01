from typing import Optional

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class BaseAgent:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model_name: str,
        system_prompt: str,
        map_prompt: Optional[str],
        reduce_prompt: Optional[str],
        direct_user_template: str,
        map_user_template: Optional[str],
        reduce_user_template: Optional[str],
        parse_map_json: bool,
    ):
        model = ChatOpenAI(
            base_url=base_url,
            api_key=api_key,
            model=model_name,
        )
        direct_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt),
                ("user", direct_user_template),
            ]
        )
        self.direct_chain = direct_prompt | model
        if map_prompt is not None and reduce_prompt is not None:
            map_prompt_template = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        map_prompt,
                    ),
                    ("user", map_user_template or direct_user_template),
                ]
            )
            reduce_prompt_template = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        reduce_prompt,
                    ),
                    ("user", reduce_user_template or direct_user_template),
                ]
            )
            if parse_map_json:
                json_output_parser = JsonOutputParser()
                self.map_chain = map_prompt_template | model | json_output_parser
            else:
                self.map_chain = map_prompt_template | model
            self.reduce_chain = reduce_prompt_template | model
        else:
            self.map_chain = None
            self.reduce_chain = None
