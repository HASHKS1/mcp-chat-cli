# MCP Chat

MCP Chat is a command-line interface application that enables interactive chat capabilities with AI models through the OpenRouter API. The application supports city information retrieval, command-based prompts, and extensible tool integrations via the MCP (Model Control Protocol) architecture.

# POC 

This project demonstrates how to implement an MCP client and an MCP server in order to gain
a clear understanding of the MCP architecture.

## Prerequisites

- Python 3.9+
- OpenRouter API Key

## Setup

### Step 1: Configure the environment variables

1. Create or edit the `.env` file in the project root and verify that the following variables are set correctly:

```
OPENROUTER_API_KEY=""  # Enter your OpenRouter API secret key
```

### Step 2: Install dependencies

#### Option 1: Setup with uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver.

1. Install uv, if not already installed:

```bash
pip install uv
```

2. Create and activate a virtual environment:

```bash
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:

```bash
uv pip install -e .
```

4. Run the project

```bash
uv run main.py
```

#### Option 2: Setup without uv

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install anthropic openai python-dotenv prompt-toolkit "mcp[cli]==1.8.0"
```

3. Run the project

```bash
python main.py
```

## Usage

### Basic Interaction

Simply type your message and press Enter to chat with the model.

### City Retrieval

Use the @ symbol followed by a City to include information content in your query:

```
> Tell me about @paris
```

### Commands

Use the / prefix to execute commands defined in the MCP server:

```
> /format paris
```

Commands will auto-complete when you press Tab.
