"""Textual TUI for Aris."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from textual.app import App, ComposeResult
from textual.containers import Container, VerticalScroll, Horizontal
from textual.widgets import Header, Footer, Static, Input, Button
from textual.binding import Binding

from aris.session import Session, SessionManager, Message
from aris.config import get_config


class ChatMessage(Static):
    """Chat message widget."""

    def __init__(self, role: str, content: str, **kwargs: Any):
        super().__init__(**kwargs)
        self.role = role
        self.content = content

    def compose(self) -> ComposeResult:
        prefix = "You" if self.role == "user" else "Aris"
        with Horizontal():
            yield Static(f"[b]{prefix}:[/b] ", classes="message-prefix")
            yield Static(self.content, classes="message-content")


class ChatView(VerticalScroll):
    """Chat message view."""

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)

    def add_message(self, role: str, content: str) -> None:
        """Add a message to the chat."""
        self.mount(ChatMessage(role, content))


class ChatInput(Input):
    """Chat input field."""

    def __init__(self, **kwargs: Any):
        super().__init__(placeholder="Type your message...", **kwargs)


class ArisTUI(App):
    """Interactive TUI for Aris."""

    CSS = """
    Screen {
        layout: vertical;
    }

    #chat-container {
        height: 1fr;
    }

    .message-prefix {
        width: 60;
        color: $accent;
    }

    .message-content {
        width: 1fr;
    }

    #input-container {
        height: auto;
        border-top: solid $accent;
    }

    #status-bar {
        height: 1;
        background: $surface;
        color: $text-muted;
        padding: 0 1;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit"),
        Binding("ctrl+p", "command_palette", "Commands"),
        Binding("ctrl+n", "new_session", "New Session"),
    ]

    def __init__(self, session: Session | None = None, **kwargs: Any):
        super().__init__(**kwargs)
        self.config = get_config()
        self.session_manager = SessionManager(self.config.session_dir)
        self._current_session = session or self.session_manager.create_session()

    def compose(self) -> ComposeResult:
        yield Header()
        with Container(id="chat-container"):
            yield ChatView(id="chat-view")
        with Container(id="input-container"):
            yield ChatInput(id="chat-input")
        yield Static(id="status-bar", classes="status-bar")

    def on_container_mount(self) -> None:
        status = self.query_one("#status-bar", Static)
        status.update(f"Session: {self._current_session.name} | Model: {self.config.model}")

    def on_mount(self) -> None:
        """Initialize the app."""
        self.query_one("#chat-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle message submission."""
        message = event.value.strip()
        if not message:
            return
        
        chat_view = self.query_one("#chat-view", ChatView)
        chat_view.add_message("user", message)
        
        self.query_one("#chat-input", Input).value = ""
        
        chat_view.add_message("assistant", f"Echo: {message}")
        
        self._current_session.messages.append(
            Message(role="user", content=message)
        )
        self.session_manager.update_session(self._current_session)

    def action_command_palette(self) -> None:
        """Show command palette."""
        self.notify("Commands: Ctrl+N for new session, Ctrl+C to quit")

    def action_new_session(self) -> None:
        """Create a new session."""
        self._current_session = self.session_manager.create_session()
        self.query_one("#chat-view", ChatView).remove_children()
        status = self.query_one("#status-bar", Static)
        status.update(f"Session: {self._current_session.name} | Model: {self.config.model}")
        self.notify("New session created")

    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()


def run_tui(session: Session | None = None) -> None:
    """Run the TUI."""
    app = ArisTUI(session)
    app.run()