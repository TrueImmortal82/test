# Aris CLI/TUI Interface Specification

## Project Overview
- **Project name**: Aris
- **Type**: CLI/TUI Application
- **Core functionality**: Agent CLI with interactive TUI, session management, and configuration support
- **Target users**: Developers and power users

## Functionality Specification

### Core Features

#### 1. CLI Commands (Typer-based)
- `chat` - Start an interactive chat session with the agent
- `index` - Manage knowledge index (add, remove, search)
- `run` - Execute a task non-interactively
- `status` - Show system status, active sessions, configuration

#### 2. TUI Interactive Mode (Rich/Textual)
- Interactive chat interface with message history
- Command palette (Ctrl+P)
- Status bar showing session info
- Markdown rendering for agent responses

#### 3. Session Management
- Create/list/delete sessions from CLI
- Session persistence to disk
- Active session indicator in TUI

#### 4. Configuration
- Config file location: `~/.aris/config.yaml`
- Settings: default model, max iterations, workspace path, session storage path
- Configurable via CLI flags or config file

### Data Model
- **Session**: id, name, created_at, messages[]
- **Message**: role (user/assistant), content, timestamp
- **Config**: model, max_iterations, workspace_path, session_dir

### Default Configuration
```yaml
model: gpt-4
max_iterations: 12
workspace_path: ~/.aris/workspace
session_dir: ~/.aris/sessions
```

## Acceptance Criteria
1. CLI responds to `aris --help` with all commands listed
2. `aris chat` launches interactive TUI
3. `aris status` shows current configuration and active sessions
4. Config file is created at ~/.aris/config.yaml on first run
5. Sessions persist across CLI invocations
