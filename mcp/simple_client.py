#!/usr/bin/env python3
"""
Simple MCP client that connects to the hello server
"""

import asyncio
import json
import subprocess
import sys
from typing import Any, Dict

class SimpleMCPClient:
    def __init__(self, server_command: str):
        self.server_command = server_command
        self.process = None
        self.request_id = 0
    
    async def start(self):
        """Start the server"""
        print("🚀 Starting server...")
        self.process = await asyncio.create_subprocess_exec(
            *self.server_command.split(),
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        print("✅ Server started!")
    
    async def send_request(self, method: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Send request to server"""
        self.request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params or {}
        }
        
        print(f"📤 Sending: {request}")
        
        # Send the request
        request_json = json.dumps(request) + "\n"
        self.process.stdin.write(request_json.encode())
        await self.process.stdin.drain()
        
        # Read the response
        response_line = await self.process.stdout.readline()
        response = json.loads(response_line.decode().strip())
        
        print(f"📥 Received: {response}")
        return response
    
    async def initialize(self):
        """Initialize the server"""
        print("🎯 Initializing server...")
        response = await self.send_request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "simple-client",
                "version": "1.0.0"
            }
        })
        print("✅ Server initialized!")
        return response
    
    async def list_tools(self):
        """List available tools"""
        print("🛠️ Requesting tools list...")
        response = await self.send_request("tools/list")
        return response
    
    async def call_tool(self, name: str, arguments: Dict[str, Any] = None):
        """Call a tool"""
        print(f"🔧 Calling tool: {name}")
        response = await self.send_request("tools/call", {
            "name": name,
            "arguments": arguments or {}
        })
        return response
    
    async def close(self):
        """Close the server"""
        if self.process:
            self.process.terminate()
            await self.process.wait()

async def main():
    """Main function"""
    print("🌟 Starting simple MCP client...")
    
    # Create client
    client = SimpleMCPClient("python simple_server.py")
    
    try:
        # Start the server
        await client.start()
        
        # Initialize
        await client.initialize()
        
        # List tools
        tools_response = await client.list_tools()
        tools = tools_response.get("result", {}).get("tools", [])
        print(f"🛠️ Available tools: {[tool['name'] for tool in tools]}")
        
        # Call the hello tool
        result = await client.call_tool("say_hello", {"name": "MATAN"})
        print(f"📝 Result: {result['result']['content'][0]['text']}")
        
        # Another call
        result2 = await client.call_tool("say_hello", {"name": "Matan"})
        print(f"📝 Result: {result2['result']['content'][0]['text']}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())
