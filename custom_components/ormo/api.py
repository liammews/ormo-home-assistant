"""A small client for Ormo's API."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import aiohttp


class OrmoError(Exception):
    """Ormo couldn't be reached or answered with an error."""


class OrmoAuthError(OrmoError):
    """The API key was refused."""


@dataclass(frozen=True)
class Workspace:
    """The workspace an API key belongs to."""

    id: str
    name: str


class OrmoClient:
    """Reads machines from an Ormo server with an API key."""

    def __init__(self, session: aiohttp.ClientSession, url: str, api_key: str) -> None:
        self._session = session
        self.url = url.rstrip("/")
        self._api_key = api_key

    async def _get(self, path: str, *, auth: bool = True) -> Any:
        headers = {"Authorization": f"Bearer {self._api_key}"} if auth else {}
        try:
            async with self._session.get(
                f"{self.url}{path}",
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=15),
            ) as resp:
                if resp.status in (401, 403):
                    raise OrmoAuthError(f"Ormo refused the API key ({resp.status})")
                if resp.status >= 400:
                    raise OrmoError(f"Ormo answered {resp.status} for {path}")
                return await resp.json(content_type=None)
        except aiohttp.ClientError as err:
            raise OrmoError(f"Couldn't reach Ormo: {err}") from err
        except TimeoutError as err:
            raise OrmoError("Ormo took too long to answer") from err

    async def workspace(self) -> Workspace:
        """The key's workspace, which also checks the key works."""
        data = await self._get("/api/v1/summary")
        workspace = data.get("workspace") or {}
        if not workspace.get("id"):
            raise OrmoError("Ormo's summary had no workspace")
        return Workspace(id=workspace["id"], name=workspace.get("name") or "Ormo")

    async def machines(self) -> list[dict[str, Any]]:
        """Every machine in the workspace, with its latest readings."""
        data = await self._get("/api/v1/machines")
        return list(data.get("machines") or [])

    async def latest_agent_version(self) -> str | None:
        """The newest agent release this Ormo server offers."""
        data = await self._get("/v1/agent/release", auth=False)
        version = data.get("version")
        return version if isinstance(version, str) else None
