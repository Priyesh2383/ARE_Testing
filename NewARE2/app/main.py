import asyncio
import sys

# 🔴 REQUIRED ON WINDOWS
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.mcp_client import get_client

app = FastAPI(title="ITSM Incident Service")


class IncidentRequest(BaseModel):
    text: str


@app.on_event("startup")
async def startup():
    """
    Start MCP server when FastAPI starts
    """
    client = get_client()
    await client.start()


@app.on_event("shutdown")
async def shutdown():
    """
    Stop MCP server when FastAPI stops
    """
    client = get_client()
    await client.stop()


@app.post("/incident")
async def create_incident(payload: IncidentRequest):
    """
    Create a new incident using MCP tools
    """
    try:
        client = get_client()

        # 1️⃣ Analyze text via MCP
        analysis = await client.call(
            "analyze_incident",
            {"text": payload.text}
        )

        # 2️⃣ Always create incident via MCP
        result = await client.call(
            "execute_incident_action",
            {"action": analysis}
        )

        return {
            "analysis": analysis,
            "result": result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/incidents")
async def list_incidents():
    """
    List incidents via MCP
    """
    try:
        client = get_client()
        return await client.call("get_incidents", {})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
