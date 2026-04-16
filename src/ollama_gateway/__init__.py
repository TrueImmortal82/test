from typing import Any, Literal
from pydantic import BaseModel, Field
import httpx
import json
import time
from enum import Enum


class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(BaseModel):
    role: MessageRole
    content: str


class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any]


class ToolDefinition(BaseModel):
    name: str
    description: str
    parameters: dict[str, Any]


class ChatResponse(BaseModel):
    message: Message
    tool_calls: list[ToolCall] | None = None
    done: bool = True


class EmbedResponse(BaseModel):
    embedding: list[float]


class RetryPolicy(BaseModel):
    max_attempts: int = 3
    base_delay: float = 1.0
    max_delay: float = 10.0
    exponential_base: float = 2.0


class OllamaConfig(BaseModel):
    base_url: str = Field(default="http://localhost:11434")
    model: str = Field(default="llama3.2")
    timeout: float = Field(default=120.0)
    retry: RetryPolicy = Field(default_factory=RetryPolicy)


class OllamaGateway:
    def __init__(self, config: OllamaConfig | None = None):
        self.config = config or OllamaConfig()
        self._client = httpx.Client(
            base_url=self.config.base_url,
            timeout=self.config.timeout,
        )

    def _retry_request(self, func):
        policy = self.config.retry
        last_error = None
        for attempt in range(policy.max_attempts):
            try:
                return func()
            except httpx.HTTPError as e:
                last_error = e
                if attempt < policy.max_attempts - 1:
                    delay = min(
                        policy.base_delay * (policy.exponential_base ** attempt),
                        policy.max_delay,
                    )
                    time.sleep(delay)
        raise last_error if last_error else Exception("Request failed")

    def chat(
        self,
        messages: list[Message | dict],
        tools: list[ToolDefinition] | None = None,
        structured_output: type[BaseModel] | None = None,
    ) -> ChatResponse:
        formatted_messages = []
        for msg in messages:
            if isinstance(msg, dict):
                formatted_messages.append(msg)
            else:
                formatted_messages.append(msg.model_dump())

        payload: dict[str, Any] = {
            "model": self.config.model,
            "messages": formatted_messages,
            "stream": False,
        }

        if tools:
            payload["tools"] = [t.model_dump() for t in tools]

        if structured_output:
            payload["format"] = structured_output.model_json_schema()

        def make_request():
            response = self._client.post("/api/chat", json=payload)
            response.raise_for_status()
            return response.json()

        result = self._retry_request(make_request)

        message_data = result.get("message", {})
        message = Message(
            role=MessageRole(message_data.get("role", "assistant")),
            content=message_data.get("content", ""),
        )

        tool_calls = None
        if "tool_calls" in message_data:
            tool_calls = [
                ToolCall(
                    id=tc.get("id", ""),
                    name=tc.get("function", {}).get("name", ""),
                    arguments=tc.get("function", {}).get("arguments", {}),
                )
                for tc in message_data["tool_calls"]
            ]

        return ChatResponse(
            message=message,
            tool_calls=tool_calls,
            done=result.get("done", True),
        )

    def embed(self, input: str | list[str]) -> EmbedResponse:
        text_list = [input] if isinstance(input, str) else input

        payload = {
            "model": self.config.model,
            "input": text_list,
        }

        def make_request():
            response = self._client.post("/api/embed", json=payload)
            response.raise_for_status()
            return response.json()

        result = self._retry_request(make_request)

        return EmbedResponse(embedding=result.get("embeddings", [[]])[0])

    def close(self):
        self._client.close()


__all__ = [
    "OllamaGateway",
    "OllamaConfig",
    "ChatResponse",
    "EmbedResponse",
    "Message",
    "MessageRole",
    "ToolCall",
    "ToolDefinition",
]