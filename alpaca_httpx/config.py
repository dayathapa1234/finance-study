from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AlpacaConfig:
    api_key: str
    secret_key: str
    base_url: str = "https://paper-api.alpaca.markets"
    marketdata_url: str = "https://data.alpaca.markets"
    data_feed: str = "iex"
    timeout: float = 10.0
    retries: int = 2

    @classmethod
    def from_env(cls) -> "AlpacaConfig":
        api_key = os.getenv("APCA_API_KEY_ID")
        secret_key = os.getenv("APCA_API_SECRET_KEY")
        base_url = os.getenv("BASE_URL", "https://paper-api.alpaca.markets")
        marketdata_url = os.getenv("MARKETDATA_URL", "https://data.alpaca.markets")
        data_feed = os.getenv("DATA_FEED", "iex")

        if not api_key or not secret_key:
            raise ValueError("Missing APCA_API_KEY_ID or APCA_API_SECRET_KEY in environment")

        return cls(
            api_key=api_key,
            secret_key=secret_key,
            base_url=base_url,
            marketdata_url=marketdata_url,
            data_feed=data_feed,
        )
