from typing import TypedDict, List

from langchain_core.messages import BaseMessage


class GraphInvokationResult(TypedDict):
    messages: List[BaseMessage]


class ToolCallFunctionDetails(TypedDict):
    name: str
    arguments: str


class ToolCallDetails(TypedDict):
    id: str
    function: ToolCallFunctionDetails
