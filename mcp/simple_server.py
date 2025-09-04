#!/usr/bin/env python3
"""
Simple MCP server that says hello
"""

import asyncio
import json
import sys
from typing import Any, Dict

async def main():
    """Main server function"""
    print("🚀 Simple MCP server starting...", file=sys.stderr)
    
    while True:
        try:
            # Read message from client
            line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
            if not line:
                break
                
            message = json.loads(line.strip())
            print(f"📨 Received message: {message}", file=sys.stderr)
            
            # Handle different messages
            if message.get("method") == "initialize":
                response = {
                    "jsonrpc": "2.0",
                    "id": message.get("id"),
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": "simple-hello-server",
                            "version": "1.0.0"
                        }
                    }
                }
            elif message.get("method") == "tools/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": message.get("id"),
                    "result": {
                        "tools": [
                            {
                                "name": "say_hello",
                                "description": "Say hello in Hebrew",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "name": {
                                            "type": "string",
                                            "description": "Name to greet",
                                            "default": "World"
                                        }
                                    }
                                }
                            }
                        ]
                    }
                }
            elif message.get("method") == "tools/call":
                params = message.get("params", {})
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                
                if tool_name == "say_hello":
                    name = arguments.get("name", "World")
                    result_text = f"Hello {name}! how are you today?"
                else:
                    result_text = f"Unknown tool: {tool_name}"
                
                response = {
                    "jsonrpc": "2.0",
                    "id": message.get("id"),
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": result_text
                            }
                        ]
                    }
                }
            else:
                response = {
                    "jsonrpc": "2.0",
                    "id": message.get("id"),
                    "error": {
                        "code": -32601,
                        "message": "Method not found"
                    }
                }
            
            # Send response
            print(json.dumps(response))
            sys.stdout.flush()
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON decode error: {e}", file=sys.stderr)
        except Exception as e:
            print(f"❌ General error: {e}", file=sys.stderr)

if __name__ == "__main__":
    asyncio.run(main())
