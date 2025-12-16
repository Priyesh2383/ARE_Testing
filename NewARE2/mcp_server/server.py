import asyncio
import json
import sys
from .tools import analyze_incident, execute_incident_action, get_incidents


TOOLS = {
    "analyze_incident": analyze_incident,
    "execute_incident_action": execute_incident_action,
    "get_incidents": get_incidents
}


async def main():
    print("MCP Server ready", flush=True)

    while True:
        line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
        if not line:
            continue

        try:
            req = json.loads(line)
            tool = req["tool"]
            args = req.get("args", {})
            req_id = req.get("id")

            if tool not in TOOLS:
                raise ValueError(f"Unknown tool {tool}")

            result = await TOOLS[tool](**args)
            resp = {"id": req_id, "result": result}

        except Exception as e:
            resp = {"id": req.get("id"), "error": str(e)}

        print(json.dumps(resp), flush=True)
