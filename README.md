# 🚀 IBM App Connect Enterprise (ACE) MCP Ecosystem

A powerful and user-friendly **Model Context Protocol (MCP)** server for IBM App Connect Enterprise (ACE), providing seamless natural language interaction with your Integration Nodes. Manage, monitor, and troubleshoot ACE infrastructure through AI-powered assistants or simple web interfaces.

---

## ✨ Core Features

*   🔍 **Infrastructure Discovery**: Instantly list all Integration Nodes, Servers, Applications, and Message Flows.
*   📊 **Deep Monitoring**: Check the running status of Applications and Message Flows with natural language.
*   🧠 **Smart Workflows**: Automatically locate failing integrations across any Integration Node.
*   🛡️ **Production Protection**: Hostname-based filtering prevents accidental queries to production systems.
*   🎯 **Intelligent Query Routing**: Smart resource listing ensures the right context is obtained before querying ACE.
*   🌐 **Universal REST Support**: Fully integrated with the ACE Admin REST API version 2.
*   ⚡ **Offline Search**: Fast searching leveraging the `node_dump.csv` manifest.

---

## 🛠️ The ACE Toolset

The server exposes the following tools to any connected MCP client:

1.  **`list_nodes`**: List Integration Nodes on the specified host.
2.  **`list_servers`**: List Integration Servers on a specific node.
3.  **`get_server_status`**: Get the status of a specific Integration Server.
4.  **`list_applications`**: List Applications deployed on an Integration Server.
5.  **`get_application_status`**: Get the status of a specific Application.
6.  **`list_message_flows`**: List Message Flows within an Application or Integration Server.
7.  **`get_message_flow_status`**: Get the detailed status and state of a Message Flow.
8.  **`search_local_dump`**: Instantly searches a local snapshot (`node_dump.csv`) for any string (Node, Server, App, Flow) across all hosts.

---

## 📂 Project Architecture

```text
acemcp_v1/
├── server/
│   └── acemcpserver.py             # ⚡ FastMCP Server (The Core)
├── resources/
│   └── node_dump.csv               # 📄 Offline Snapshot Data
├── .env                            # 🔐 Secrets & Configuration
├── requirements.txt                # 📦 Core Dependencies
└── requirements-llm.txt            # 📦 Optional LLM Dependencies
```

---

## 🚀 Quick Start

### 0. ACE REST API Prerequisite
Before running the ecosystem, ensure the IBM ACE Admin REST API (apiv2) is active and accessible on your ACE host at port `7600`.

### 1. Environment Setup

We recommend using a Python virtual environment:

```powershell
# Create & Activate
python -m venv venv
.\venv\Scripts\Activate.ps1   # Windows
source venv/bin/activate      # Linux/Mac

# Install core dependencies
pip install -r requirements.txt

# Install LLM dependencies (OpenAI / Anthropic / Gemini — pick what you need)
pip install -r requirements-llm.txt
```

### 2. Configuration (`.env`)

Create a `.env` file in the root directory:

```env
ACE_USER_NAME=acereader
ACE_PASSWORD=your_password

# Production Protection: Allowed hostname prefixes (comma-separated)
ACE_ALLOWED_HOSTNAME_PREFIXES=lod,loq,lot

# Server Logging Level (INFO, DEBUG, WARNING, ERROR)
ACE_LOG_LEVEL=INFO

# OpenAI Configuration (for AI Client)
OPENAI_MODEL=gpt-5-mini
OPENAI_API_KEY=


# Server Configuration (stdio or sse mode)
ACE_MCP_HOST=0.0.0.0
ACE_MCP_PORT=7600
ACE_MCP_TRANSPORT=stdio   # 'stdio' (default) or 'sse'
```

### 3. Developer Testing

You can use the official MCP Inspector to interact with the server via a web interface. This is great for debugging tool outputs.

```powershell
# Ensure venv is active
npx @modelcontextprotocol/inspector python server/acemcpserver.py
```

### 4. Claude Desktop Integration
To use this server with Claude Desktop, add it to your configuration:
- **Path**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "ibm-ace": {
      "command": "python",
      "args": ["C:/absolute/path/to/acemcp_v1/server/acemcpserver.py"],
      "env": {
        "ACE_USER_NAME": "ace-user",
        "ACE_PASSWORD": "ace-password"
      }
    }
  }
}
```

---

## 🛡️ Security & Stability

*   **Process Isolation**: Clients launch the MCP server as a dedicated subprocess utilizing the active virtual environment.
*   **Logging**: Server-side diagnostic messages use Python's `logging` module and are routed to `stderr` to keep `stdout` clean for the MCP JSON-RPC protocol.
