import pytest
from unittest.mock import Mock, patch
from ollama_gateway import (
    OllamaGateway,
    OllamaConfig,
    Message,
    MessageRole,
    ToolDefinition,
    ChatResponse,
)


class TestOllamaConfig:
    def test_default_config(self):
        config = OllamaConfig()
        assert config.base_url == "http://localhost:11434"
        assert config.model == "llama3.2"
        assert config.timeout == 120.0

    def test_custom_config(self):
        config = OllamaConfig(
            base_url="http://custom:8080",
            model="mistral",
            timeout=60.0,
        )
        assert config.base_url == "http://custom:8080"
        assert config.model == "mistral"
        assert config.timeout == 60.0


class TestMessage:
    def test_message_creation(self):
        msg = Message(role=MessageRole.USER, content="Hello")
        assert msg.role == MessageRole.USER
        assert msg.content == "Hello"

    def test_message_to_dict(self):
        msg = Message(role=MessageRole.USER, content="Hello")
        d = msg.model_dump()
        assert d["role"] == "user"
        assert d["content"] == "Hello"


class TestToolDefinition:
    def test_tool_definition(self):
        tool = ToolDefinition(
            name="get_weather",
            description="Get weather for a location",
            parameters={"type": "object", "properties": {"location": {"type": "string"}}},
        )
        assert tool.name == "get_weather"


class TestOllamaGateway:
    @patch("ollama_gateway.httpx.Client")
    def test_chat_basic(self, mock_client_class):
        mock_response = Mock()
        mock_response.json.return_value = {
            "message": {"role": "assistant", "content": "Hello!"},
            "done": True,
        }
        mock_response.raise_for_status = Mock()

        mock_client = Mock()
        mock_client.post.return_value = mock_response
        mock_client_class.return_value = mock_client

        gateway = OllamaGateway()
        gateway._client = mock_client

        messages = [Message(role=MessageRole.USER, content="Hi")]
        response = gateway.chat(messages)

        assert response.message.content == "Hello!"
        assert response.message.role == MessageRole.ASSISTANT

    @patch("ollama_gateway.httpx.Client")
    def test_chat_with_tools(self, mock_client_class):
        mock_response = Mock()
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "id": "call_123",
                        "function": {
                            "name": "get_weather",
                            "arguments": {"location": "NYC"},
                        },
                    }
                ],
            },
            "done": True,
        }
        mock_response.raise_for_status = Mock()

        mock_client = Mock()
        mock_client.post.return_value = mock_response
        mock_client_class.return_value = mock_client

        gateway = OllamaGateway()
        gateway._client = mock_client

        tools = [
            ToolDefinition(
                name="get_weather",
                description="Get weather",
                parameters={"type": "object"},
            )
        ]
        messages = [Message(role=MessageRole.USER, content="What's the weather?")]
        response = gateway.chat(messages, tools=tools)

        assert response.tool_calls is not None
        assert len(response.tool_calls) == 1
        assert response.tool_calls[0].name == "get_weather"
        assert response.tool_calls[0].arguments == {"location": "NYC"}

    @patch("ollama_gateway.httpx.Client")
    def test_embed_single_string(self, mock_client_class):
        mock_response = Mock()
        mock_response.json.return_value = {
            "embeddings": [[0.1, 0.2, 0.3]],
        }
        mock_response.raise_for_status = Mock()

        mock_client = Mock()
        mock_client.post.return_value = mock_response
        mock_client_class.return_value = mock_client

        gateway = OllamaGateway()
        gateway._client = mock_client

        response = gateway.embed("hello world")

        assert response.embedding == [0.1, 0.2, 0.3]

    @patch("ollama_gateway.httpx.Client")
    def test_retry_on_failure(self, mock_client_class):
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception("Connection error")
        mock_response.json.return_value = {}

        mock_client = Mock()
        mock_client.post.return_value = mock_response
        mock_client_class.return_value = mock_client

        gateway = OllamaGateway()
        gateway._client = mock_client

        messages = [Message(role=MessageRole.USER, content="Hi")]

        with pytest.raises(Exception):
            gateway.chat(messages)

        assert mock_client.post.call_count == 3