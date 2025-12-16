import json
import asyncio
from pathlib import Path

DATA_FILE = Path("incidents/incidents.json")
LOCK = asyncio.Lock()


class ITSMService:
    async def _load(self):
        if not DATA_FILE.exists():
            DATA_FILE.parent.mkdir(exist_ok=True)
            with open(DATA_FILE, "w") as f:
                json.dump({"next_id": 1000, "incidents": []}, f)

        with open(DATA_FILE) as f:
            return json.load(f)

    async def _save(self, data):
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2)

    async def create_incident(self, title, description, priority, category):
        async with LOCK:
            data = await self._load()
            inc_id = f"INC{data['next_id']}"
            data["next_id"] += 1

            incident = {
                "id": inc_id,
                "title": title,
                "description": description,
                "priority": priority,
                "category": category,
                "status": "New"
            }

            data["incidents"].append(incident)
            await self._save(data)
            return incident

    async def update_status(self, inc_id, status):
        async with LOCK:
            data = await self._load()
            for i in data["incidents"]:
                if i["id"] == inc_id:
                    i["status"] = status
                    await self._save(data)
                    return i
        raise ValueError("Incident not found")

    async def assign_incident(self, inc_id, assignee):
        async with LOCK:
            data = await self._load()
            for i in data["incidents"]:
                if i["id"] == inc_id:
                    i["assignee"] = assignee
                    await self._save(data)
                    return i
        raise ValueError("Incident not found")

    async def resolve_incident(self, inc_id, resolution):
        async with LOCK:
            data = await self._load()
            for i in data["incidents"]:
                if i["id"] == inc_id:
                    i["status"] = "Resolved"
                    i["resolution"] = resolution
                    await self._save(data)
                    return i
        raise ValueError("Incident not found")

    async def list_incidents(self, status=None):
        data = await self._load()
        if status:
            return [i for i in data["incidents"] if i["status"] == status]
        return data["incidents"]
