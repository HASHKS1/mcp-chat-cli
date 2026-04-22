import json
from dataclasses import dataclass
from typing import Any
from openai import OpenAI
from anthropic.types import Message
import os


@dataclass
class OpenRouterContentBlock:
    type: str
    text: str | None = None
    id: str | None = None
    name: str | None = None
    input: dict[str, Any] | None = None


@dataclass
class OpenRouterMessage:
    content: list[OpenRouterContentBlock]
    stop_reason: str


class OpenRouter:
    def __init__(self, model: str):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )
        self.model = model or "openai/gpt-oss-120b:free"

    def add_user_message(self, messages: list, message):
        user_message = {
            "role": "user",
            "content": message.content
            if isinstance(message, Message)
            else message,
        }
        messages.append(user_message)

    def add_assistant_message(self, messages: list, message):
        if isinstance(message, OpenRouterMessage):
            if message.stop_reason == "tool_use":
                tool_blocks = []
                for block in message.content:
                    if block.type == "tool_use":
                        tool_blocks.append(
                            {
                                "type": "tool_use",
                                "id": block.id,
                                "name": block.name,
                                "input": block.input or {},
                            }
                        )
                assistant_message = {
                    "role": "assistant",
                    "content": tool_blocks,
                }
            else:
                assistant_message = {
                    "role": "assistant",
                    "content": self.text_from_message(message),
                }
        else:
            assistant_message = {
                "role": "assistant",
                "content": message.content
                if isinstance(message, Message)
                else message,
            }
        messages.append(assistant_message)

    def text_from_message(self, message):
        if isinstance(message, OpenRouterMessage):
            return "\n".join(
                [
                    block.text
                    for block in message.content
                    if block.type == "text" and block.text
                ]
            )
        return "\n".join(
            [block.text for block in message.content if block.type == "text"]
        )

    def chat(
        self,
        messages,
        system=None,
        temperature=1.0,
        stop_sequences=[],
        tools=None,
        thinking=False,
        thinking_budget=1024,
    ):
        _ = thinking
        _ = thinking_budget

        request_messages = []
        if system:
            request_messages.append({"role": "system", "content": system})
        request_messages.extend(self._to_openrouter_messages(messages))

        params = {
            "model": self.model,
            "messages": request_messages,
            "temperature": temperature,
            "stop": stop_sequences or None,
        }

        if tools:
            params["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": tool["name"],
                        "description": tool.get("description", ""),
                        "parameters": tool.get("input_schema", {}),
                    },
                }
                for tool in tools
            ]

        response = self.client.chat.completions.create(**params)
        choice = response.choices[0]
        message = choice.message

        if message.tool_calls:
            content = []
            for tool_call in message.tool_calls:
                try:
                    parsed_input = (
                        json.loads(tool_call.function.arguments)
                        if tool_call.function.arguments
                        else {}
                    )
                except json.JSONDecodeError:
                    parsed_input = {}

                content.append(
                    OpenRouterContentBlock(
                        type="tool_use",
                        id=tool_call.id,
                        name=tool_call.function.name,
                        input=parsed_input,
                    )
                )
            return OpenRouterMessage(
                content=content,
                stop_reason="tool_use",
            )

        return OpenRouterMessage(
            content=[
                OpenRouterContentBlock(
                    type="text",
                    text=message.content or "",
                )
            ],
            stop_reason="end_turn",
        )

    def _to_openrouter_messages(self, messages: list) -> list[dict[str, Any]]:
        converted: list[dict[str, Any]] = []

        for message in messages:
            role = message.get("role")
            content = message.get("content", "")

            if role == "assistant" and isinstance(content, list):
                tool_calls = []
                for block in content:
                    if block.get("type") == "tool_use":
                        tool_calls.append(
                            {
                                "id": block.get("id"),
                                "type": "function",
                                "function": {
                                    "name": block.get("name"),
                                    "arguments": json.dumps(
                                        block.get("input", {})
                                    ),
                                },
                            }
                        )
                if tool_calls:
                    converted.append(
                        {
                            "role": "assistant",
                            "content": "",
                            "tool_calls": tool_calls,
                        }
                    )
                continue

            if role == "user" and isinstance(content, list):
                for block in content:
                    if block.get("type") == "tool_result":
                        converted.append(
                            {
                                "role": "tool",
                                "tool_call_id": block.get("tool_use_id"),
                                "content": block.get("content", ""),
                            }
                        )
                continue

            converted.append(
                {
                    "role": role,
                    "content": content if isinstance(content, str) else str(content),
                }
            )

        return converted
