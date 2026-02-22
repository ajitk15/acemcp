import streamlit as st
import asyncio
import json
import pandas as pd
from mcp.client.sse import sse_client
from mcp.client.session import ClientSession

# ---------------------------------------------------------------------------
# Traditional Programmatic UI Client (Option A: 0 Tokens)
# ---------------------------------------------------------------------------

st.set_page_config(page_title="IBM ACE Dashboard", page_icon="🖥️", layout="wide")

if "mcp_endpoint" not in st.session_state:
    st.session_state.mcp_endpoint = "http://127.0.0.1:7600/sse"
if "connection_status" not in st.session_state:
    st.session_state.connection_status = "disconnected"
if "dash_data" not in st.session_state:
    st.session_state.dash_data = None

# Custom CSS for UI
st.markdown("""
<style>
    .top-nav {
        background-color: #0f62fe;
        color: white;
        padding: 15px 25px;
        margin-bottom: 20px;
        border-radius: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .top-nav h2 { color: white !important; margin: 0; font-size: 22px; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="top-nav">
    <h2>🖥️ IBM ACE Traditional Dashboard (Zero Tokens)</h2>
</div>
""", unsafe_allow_html=True)

async def check_connection(endpoint):
    try:
        async with sse_client(endpoint) as streams:
            async with ClientSession(streams[0], streams[1]) as session:
                await session.initialize()
                return True, "Connected"
    except Exception as e:
        return False, str(e)

async def call_mcp_tool(endpoint, tool_name, arguments):
    try:
        async with sse_client(endpoint) as streams:
            async with ClientSession(streams[0], streams[1]) as session:
                await session.initialize()
                result = await session.call_tool(tool_name, arguments)
                if result.content:
                    return json.loads(result.content[0].text)
                return {}
    except Exception as e:
        return {"error": str(e)}

with st.sidebar:
    st.header("🔌 Connection Settings")
    mcp_endpoint = st.text_input("MCP Endpoint (SSE)", value=st.session_state.mcp_endpoint)
    
    if mcp_endpoint != st.session_state.mcp_endpoint:
        st.session_state.mcp_endpoint = mcp_endpoint
        st.session_state.connection_status = "disconnected"
        
    if st.button("🔄 Connect", use_container_width=True):
        with st.spinner("Connecting to ACE MCP Server..."):
            success, msg = asyncio.run(check_connection(mcp_endpoint))
            if success:
                st.session_state.connection_status = "connected"
                st.success("✅ Connected successfully")
            else:
                st.session_state.connection_status = "disconnected"
                st.error(f"❌ Connection failed: {msg}")

    st.markdown("---")
    st.info("💡 **Cost:** $0\n\n⚡ **Speed:** Instant\n\nThis client uses NO AI. It connects directly to the MCP tools.")

if st.session_state.connection_status != "connected":
    st.warning("Please connect to the MCP server in the sidebar to load the dashboard.")
    st.stop()

# --- Main Dashboard Setup ---
tab1, tab2 = st.tabs(["🔍 Global Search (Offline Dump)", "📂 IBM ACE Explorer"])

# Tab 1: Fast Global Search
with tab1:
    st.markdown("### Search offline manifest (`node_dump.csv`) instantly")
    search_col, btn_col = st.columns([4, 1])
    with search_col:
        search_term = st.text_input("Search Term", placeholder="e.g., Finance, stopped, App123")
    with btn_col:
        st.write("")
        st.write("")
        do_search = st.button("Search")
        
    if do_search and search_term:
        with st.spinner("Searching..."):
            res = asyncio.run(call_mcp_tool(st.session_state.mcp_endpoint, "search_local_dump", {"search_string": search_term}))
            if res.get("status") == "success":
                results = res.get("results", [])
                if results:
                    df = pd.DataFrame(results)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No matches found.")
            else:
                st.error(res.get("message", "Error searching dump"))

# Tab 2: Live Extractor
with tab2:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### Select Context")
        if st.button("Load Integration Nodes"):
            res = asyncio.run(call_mcp_tool(st.session_state.mcp_endpoint, "list_nodes", {}))
            if res.get("status") == "success":
                st.session_state.dash_data = {"nodes": res.get("configured_nodes", [])}
            else:
                st.error("Failed to load nodes")

        if st.session_state.dash_data and "nodes" in st.session_state.dash_data:
            nodes = [n.get("node") for n in st.session_state.dash_data["nodes"]]
            selected_node = st.selectbox("Select Node", nodes)
            
            if selected_node:
                if st.button("Get Node Status & Servers"):
                    # Get servers
                    srv_res = asyncio.run(call_mcp_tool(st.session_state.mcp_endpoint, "list_servers", {"node": selected_node}))
                    node_status_res = asyncio.run(call_mcp_tool(st.session_state.mcp_endpoint, "get_node_status", {"node": selected_node}))
                    st.session_state.dash_data["selected_node"] = selected_node
                    st.session_state.dash_data["servers"] = srv_res.get("raw_response", {}).get("server", [])
                    st.session_state.dash_data["status_view"] = node_status_res
                    st.rerun()

        if st.session_state.dash_data and "servers" in st.session_state.dash_data:
            servers = [s.get("name") for s in st.session_state.dash_data.get("servers", []) if isinstance(s, dict)]
            if servers:
                selected_server = st.selectbox("Select Server", servers)
                if selected_server:
                    col_btn1, col_btn2 = st.columns(2)
                    with col_btn1:
                        if st.button("Get Apps"):
                            res = asyncio.run(call_mcp_tool(st.session_state.mcp_endpoint, "list_applications", {"node": st.session_state.dash_data["selected_node"], "server": selected_server}))
                            st.session_state.dash_data["apps"] = res.get("raw_response", {}).get("application", [])
                            st.session_state.dash_data["selected_server"] = selected_server
                            st.rerun()
                    with col_btn2:
                        if st.button("Get Server Status"):
                            st.session_state.dash_data["status_view"] = asyncio.run(call_mcp_tool(st.session_state.mcp_endpoint, "get_server_status", {"node": st.session_state.dash_data["selected_node"], "server": selected_server}))
                            st.rerun()

    with col2:
        st.markdown("### Viewer")
        data = st.session_state.dash_data
        if data:
            if "status_view" in data:
                st.success("Status Lookup Result")
                st.json(data["status_view"])
                if st.button("Clear View"):
                    del st.session_state.dash_data["status_view"]
                    st.rerun()
            elif "apps" in data:
                st.info(f"Applications on {data.get('selected_server')}")
                apps = data.get("apps", [])
                if isinstance(apps, list) and len(apps) > 0:
                    df = pd.DataFrame([{"Name": a.get("name"), "Descr": a.get("descriptiveName"), "URI": a.get("uri")} for a in apps if isinstance(a, dict)])
                    st.dataframe(df, use_container_width=True)
                else:
                    st.write(apps)
