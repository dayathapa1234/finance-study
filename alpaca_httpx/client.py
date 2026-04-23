from __future__ import annotations

from typing import Any, Dict, Optional
import time

import httpx

from .config import AlpacaConfig


class AlpacaClient:
    def __init__(self, config: AlpacaConfig, http_client: Optional[httpx.Client] = None) -> None:
        self.config = config
        self._client = http_client or httpx.Client(timeout=config.timeout)

    def __enter__(self) -> "AlpacaClient":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def close(self) -> None:
        self._client.close()

    def _headers(self) -> Dict[str, str]:
        return {
            "APCA-API-KEY-ID": self.config.api_key,
            "APCA-API-SECRET-KEY": self.config.secret_key,
        }

    def _request(self, method: str, url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        retries = max(0, int(self.config.retries))
        last_exc = None

        for attempt in range(retries + 1):
            try:
                resp = self._client.request(method, url, headers=self._headers(), params=params)
                if resp.status_code >= 400:
                    # Retry on 429 / 5xx
                    if resp.status_code in (429, 500, 502, 503, 504) and attempt < retries:
                        time.sleep(0.5 * (attempt + 1))
                        continue
                    raise httpx.HTTPStatusError(
                        f"HTTP {resp.status_code}: {resp.text}", request=resp.request, response=resp
                    )
                return resp.json()
            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                last_exc = exc
                if attempt < retries:
                    time.sleep(0.5 * (attempt + 1))
                    continue
                raise

        if last_exc:
            raise last_exc
        raise RuntimeError("Request failed without exception")

    # Trading endpoints
    def get_account(self) -> Dict[str, Any]:
        url = f"{self.config.base_url}/v2/account"
        return self._request("GET", url)

    # Market data endpoints
    def get_latest_trade(self, symbol: str, feed: Optional[str] = None) -> Dict[str, Any]:
        url = f"{self.config.marketdata_url}/v2/stocks/{symbol}/trades/latest"
        params = {"feed": feed or self.config.data_feed}
        return self._request("GET", url, params=params)

    def get_bars(
        self,
        symbol: str,
        timeframe: str = "1Day",
        start: Optional[str] = None,
        end: Optional[str] = None,
        limit: int = 100,
        feed: Optional[str] = None,
        adjustment: Optional[str] = None,
    ) -> Dict[str, Any]:
        url = f"{self.config.marketdata_url}/v2/stocks/{symbol}/bars"
        params: Dict[str, Any] = {
            "timeframe": timeframe,
            "start": start,
            "end": end,
            "limit": limit,
            "feed": feed or self.config.data_feed,
        }
        if adjustment:
            params["adjustment"] = adjustment
        return self._request("GET", url, params=params)
