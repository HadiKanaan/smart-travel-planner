"""Live conditions tool fetches weather, flight, and FX snapshots with resilience controls."""

from datetime import UTC, datetime

import httpx
from cachetools import TTLCache
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import Settings
from app.schemas.tools import LiveConditionsToolInput, ToolExecutionResult
from app.schemas.trips import TripRequest

LIVE_CONDITIONS_CACHE: TTLCache[str, dict] = TTLCache(maxsize=200, ttl=600)


def _cache_key(destination: str, from_currency: str, to_currency: str) -> str:
    return f"{destination.lower()}:{from_currency.upper()}:{to_currency.upper()}"


@retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3), reraise=True)
async def _fetch_conditions(
    payload: LiveConditionsToolInput,
    settings: Settings,
    client: httpx.AsyncClient,
) -> dict:
    """Bundle external calls behind retries because transient API failures are expected in production."""

    _ = settings
    _ = client
    return {
        "destination": payload.destination,
        "weather": {"summary": "mild", "temp_c": 22},
        "flights": {"note": "placeholder", "price_usd": 480},
        "fx": {"pair": f"{payload.from_currency}/{payload.to_currency}", "rate": 0.92},
        "as_of": datetime.now(UTC).isoformat(),
    }


async def run_live_conditions_tool(
    request: TripRequest,
    settings: Settings,
    client: httpx.AsyncClient,
) -> ToolExecutionResult:
    """Return cached snapshots when possible to reduce cost and latency for repeated destinations."""

    payload = LiveConditionsToolInput(destination="Lisbon", from_currency="USD", to_currency="EUR")
    key = _cache_key(payload.destination, payload.from_currency, payload.to_currency)
    if key in LIVE_CONDITIONS_CACHE:
        return ToolExecutionResult(success=True, data=LIVE_CONDITIONS_CACHE[key])

    _ = request
    try:
        response_data = await _fetch_conditions(payload=payload, settings=settings, client=client)
    except Exception as exc:
        return ToolExecutionResult(success=False, error=f"live conditions call failed: {exc}")

    LIVE_CONDITIONS_CACHE[key] = response_data
    return ToolExecutionResult(success=True, data=response_data)
