import asyncio
import json
import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from mcp.client.stdio import stdio_client
from mcp import StdioServerParameters, ClientSession
import uvicorn

# ============================================
# HTTP Wrapper for India Stock Exchange MCP
# ============================================

app = FastAPI(
    title="India Stock Exchange MCP HTTP Server",
    description="HTTP wrapper for India Stock Exchange MCP server",
    version="1.0.0"
)

# Enable CORS for browser access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Local MCP server configuration (adjusted for Docker)
LOCAL_MCP_CONFIG = {
    "command": "node",
    "args": ["build/index.js"],
    "cwd": "/app/Indian-Stock-Exchange-MCP"
}

# ============================================
# Helper: Connect to local MCP server
# ============================================

async def get_mcp_session():
    """Create a new connection to the local MCP server"""
    server_params = StdioServerParameters(
        command=LOCAL_MCP_CONFIG["command"],
        args=LOCAL_MCP_CONFIG["args"],
        cwd=LOCAL_MCP_CONFIG["cwd"],
        env={"PATH": os.environ.get("PATH", "")}
    )
    
    return stdio_client(server_params)

# ============================================
# HTTP Endpoints
# ============================================

@app.post("/mcp")
async def mcp_endpoint(request: Request):
    """Main MCP endpoint - handles JSON-RPC requests"""
    
    try:
        # Parse JSON-RPC request
        body = await request.json()
        method = body.get("method")
        params = body.get("params", {})
        request_id = body.get("id", 1)
        
        print(f"📥 Received: {method}")
        
        # Connect to local MCP server
        async with await get_mcp_session() as (read, write):
            async with ClientSession(read, write) as session:
                
                # Handle different MCP methods
                if method == "initialize":
                    result = await session.initialize()
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "protocolVersion": "2024-11-05",
                            "capabilities": {
                                "tools": result.capabilities.tools.__dict__ if hasattr(result.capabilities, 'tools') else {},
                                "resources": result.capabilities.resources.__dict__ if hasattr(result.capabilities, 'resources') else {},
                            },
                            "serverInfo": {
                                "name": result.server_info.name,
                                "version": result.server_info.version
                            }
                        }
                    }
                
                elif method == "tools/list":
                    result = await session.list_tools()
                    tools = [
                        {
                            "name": tool.name,
                            "description": tool.description,
                            "inputSchema": tool.input_schema
                        }
                        for tool in result.tools
                    ]
                    print(f"✅ Returning {len(tools)} tools")
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {"tools": tools}
                    }
                
                elif method == "tools/call":
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})
                    
                    print(f"🔧 Calling tool: {tool_name}")
                    result = await session.call_tool(tool_name, arguments)
                    
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": str(result.content[0].text if result.content else "")
                                }
                            ]
                        }
                    }
                
                elif method == "resources/list":
                    result = await session.list_resources()
                    resources = [
                        {
                            "uri": resource.uri,
                            "name": resource.name,
                            "description": resource.description,
                            "mimeType": resource.mime_type
                        }
                        for resource in result.resources
                    ]
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {"resources": resources}
                    }
                
                else:
                    return {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32601,
                            "message": f"Method not found: {method}"
                        }
                    }
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "jsonrpc": "2.0",
            "id": body.get("id", 1) if 'body' in locals() else 1,
            "error": {
                "code": -32603,
                "message": f"Internal error: {str(e)}"
            }
        }

@app.get("/")
async def root():
    """Health check and info endpoint"""
    return {
        "status": "ok",
        "service": "India Stock Exchange MCP HTTP Server",
        "version": "1.0.0",
        "endpoints": {
            "mcp": "POST /mcp - Main MCP JSON-RPC endpoint",
            "health": "GET /health - Health check"
        },
        "usage": {
            "connect": "Use streamablehttp_client('https://your-domain.railway.app/mcp')",
            "example": "See documentation for usage example"
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "India Stock Exchange MCP HTTP Server"
    }

# ============================================
# Run Server
# ============================================

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    
    print("="*60)
    print("🚀 Starting India Stock Exchange MCP HTTP Server")
    print("="*60)
    print(f"📡 Port: {port}")
    print(f"🔧 Wrapping MCP server: {LOCAL_MCP_CONFIG['cwd']}")
    print("="*60)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
