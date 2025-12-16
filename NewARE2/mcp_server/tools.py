import asyncio
import json
from typing import Dict, Any, Optional

from .itsm_service import ITSMService

itsm = ITSMService()

# -----------------------------
# Ollama call helper
# -----------------------------
async def _call_ollama(prompt: str) -> str:
    """
    Call Ollama LLM (Python SDK or fallback CLI) to generate structured incident info.
    """
    try:
        import ollama  # type: ignore

        response = ollama.chat(
            model="llama3.2",
            messages=[{"role": "user", "content": prompt}],
        )
        return response["message"]["content"]

    except Exception:
        # CLI fallback
        proc = await asyncio.create_subprocess_exec(
            "ollama",
            "query",
            "llama3.2",
            prompt,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        out, err = await proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError(err.decode())
        return out.decode()


# -----------------------------
# Tool: Analyze Incident
# -----------------------------
async def analyze_incident(text: str) -> Dict[str, Any]:
    """
    Convert free-form text into structured incident info using AI.
    """
    prompt = f"""
You are an ITSM automation AI.

Extract incident info from the text below.
Return ONLY valid JSON with keys:
- title
- description
- priority (Low, Medium, High)
- category

Incident text:
{text}

Example JSON:
{{
  "title": "VPN outage",
  "description": "VPN is down for finance team",
  "priority": "High",
  "category": "Network"
}}
"""
    raw = await _call_ollama(prompt)

    # Extract JSON safely
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1:
            return json.loads(raw[start:end + 1])
        raise ValueError(f"Invalid JSON from LLM:\n{raw}")


# -----------------------------
# Tool: Execute Incident Action (Always Create)
# -----------------------------
async def execute_incident_action(action: Dict[str, Any]) -> Dict[str, Any]:
    """
    Always create a new incident based on AI-filled action dict.
    """
    incident = await itsm.create_incident(
        title=action.get("title", "Untitled"),
        description=action.get("description", ""),
        priority=action.get("priority", "Medium"),
        category=action.get("category", "General")
    )
    return {"result": "created", "incident": incident}


# -----------------------------
# Tool: Get Incidents
# -----------------------------
async def get_incidents() -> Dict[str, Any]:
    incs = await itsm.list_incidents()
    return {
        "count": len(incs),
        "incidents": incs
    }
