import asyncio
import json
import sys
from typing import Any, Dict, Optional


class MCPClient:
    """
    MCP Client that talks to mcp_server over stdio
    """

    def __init__(self):
        self.proc: Optional[asyncio.subprocess.Process] = None
        self._id = 0
        self._lock = asyncio.Lock()

    async def start(self):
        """
        Start MCP server as subprocess
        """
        if self.proc:
            return

        self.proc = await asyncio.create_subprocess_exec(
            sys.executable,
            "-m",
            "mcp_server",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        # Wait for "ready" signal
        while True:
            line = await self.proc.stdout.readline()
            if not line:
                raise RuntimeError("MCP server failed to start")
            if b"ready" in line.lower():
                break

    async def stop(self):
        if self.proc:
            self.proc.terminate()
            await self.proc.wait()
            self.proc = None

    async def call(self, tool: str, args: Dict[str, Any]) -> Any:
        """
        Call MCP tool via JSON over stdio
        """
        if not self.proc:
            raise RuntimeError("MCP client not started")

        async with self._lock:
            self._id += 1
            req = {
                "id": self._id,
                "tool": tool,
                "args": args,
            }

            # Send request
            self.proc.stdin.write((json.dumps(req) + "\n").encode())
            await self.proc.stdin.drain()

            # Read response
            while True:
                line = await self.proc.stdout.readline()
                if not line:
                    raise RuntimeError("MCP server terminated")

                try:
                    resp = json.loads(line.decode())
                except json.JSONDecodeError:
                    continue

                if resp.get("id") == self._id:
                    if "error" in resp:
                        raise RuntimeError(resp["error"])
                    return resp.get("result")


# ---------- Singleton instance ----------
_client: Optional[MCPClient] = None


def get_client() -> MCPClient:
    global _client
    if _client is None:
        _client = MCPClient()
    return _client
