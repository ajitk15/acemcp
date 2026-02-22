"""
Tool logging utilities for Streamlit applications.

Provides reusable functions to display MCP tool calls with REST API endpoints.
Configurable via ACE_SHOW_TOOL_LOGGING environment variable.
"""

import os
import csv
from pathlib import Path

try:
    import streamlit as st
    STREAMLIT_AVAILABLE = True
except ImportError:
    STREAMLIT_AVAILABLE = False


def should_show_logging() -> bool:
    """Check if tool logging should be displayed based on environment variable."""
    return os.getenv("ACE_SHOW_TOOL_LOGGING", "true").lower() == "true"


def get_rest_api_url(tool_name: str, args: dict) -> str:
    """
    Construct the IBM ACE REST API URL for a given tool call.

    Args:
        tool_name: Name of the MCP tool being called
        args: Arguments passed to the tool

    Returns:
        REST API endpoint URL or file path for CSV-based tools
    """
    if tool_name == "search_local_dump":
        return "[CSV File] resources/node_dump.csv"
        
    if tool_name == "list_nodes":
        return "[Local Config] resources/node_config.csv"

    # Attempt to resolve from node_config for other endpoints
    node = args.get('node', 'UNKNOWN')
    host = "UNKNOWN_HOST"
    port = 7600
    
    config_path = Path(__file__).parent.parent / "resources" / "node_config.csv"
    if config_path.exists():
        try:
            with open(config_path, 'r') as f:
                reader = csv.DictReader(f, delimiter='|')
                for row in reader:
                    if row.get('node', '').upper() == node.upper():
                        host = row.get('host', host)
                        port = row.get('nodeport', port)
                        break
        except Exception:
            pass

    base_url = f"https://{host}:{port}/apiv2"

    if tool_name == "get_node_status":
        return f"{base_url}"
    elif tool_name == "list_servers":
        return f"{base_url}/servers"
    elif tool_name == "get_server_status":
        server = args.get('server', '')
        return f"{base_url}/servers/{server}"
    elif tool_name == "list_applications":
        server = args.get('server', '')
        return f"{base_url}/servers/{server}/applications"
    elif tool_name == "get_application_status":
        server = args.get('server', '')
        app = args.get('app', '')
        return f"{base_url}/servers/{server}/applications/{app}"
    elif tool_name == "list_message_flows":
        server = args.get('server', '')
        app = args.get('app', '')
        if app:
            return f"{base_url}/servers/{server}/applications/{app}/messageflows"
        return f"{base_url}/servers/{server}/messageflows"
    elif tool_name == "get_message_flow_status":
        server = args.get('server', '')
        app = args.get('app', '')
        flow = args.get('flow', '')
        if app:
            return f"{base_url}/servers/{server}/applications/{app}/messageflows/{flow}"
        return f"{base_url}/servers/{server}/messageflows/{flow}"
    else:
        return f"Unknown endpoint for tool: {tool_name}"
