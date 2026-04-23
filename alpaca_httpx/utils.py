from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping, Optional

import pandas as pd


DEFAULT_BAR_COLUMN_MAP: Dict[str, str] = {
    "o": "open",
    "h": "high",
    "l": "low",
    "c": "close",
    "v": "volume",
    "vw": "vwap",
    "n": "trade_count",
}


def rename_bar_columns(
    df: pd.DataFrame, mapping: Optional[Mapping[str, str]] = None
) -> pd.DataFrame:
    """Return a copy with Alpaca bar columns renamed to friendly names."""
    mapping = dict(mapping) if mapping is not None else DEFAULT_BAR_COLUMN_MAP
    return df.rename(columns=mapping)


def bars_to_df(
    data: Any,
    *,
    rename: bool = True,
    mapping: Optional[Mapping[str, str]] = None,
    time_col: str = "t",
    keep_time_col: bool = False,
    output_time_col: str = "time",
    index_name: str = "time",
) -> pd.DataFrame:
    """
    Convert Alpaca bars response (dict or list) to a DataFrame.

    Accepts:
    - dict with key 'bars' -> list of bars
    - list of bar dicts
    - DataFrame (copied)
    """
    if isinstance(data, pd.DataFrame):
        df = data.copy()
    elif isinstance(data, dict) and "bars" in data:
        df = pd.DataFrame(data["bars"])
    elif isinstance(data, Iterable):
        df = pd.DataFrame(data)
    else:
        raise TypeError("Unsupported data type for bars_to_df")

    if time_col in df.columns:
        df[time_col] = pd.to_datetime(df[time_col])
        df.set_index(time_col, inplace=True)
    else:
        # If already indexed by time, just parse index
        if df.index.name:
            df.index = pd.to_datetime(df.index)

    if rename:
        df = rename_bar_columns(df, mapping=mapping)

    df.index.name = index_name

    if keep_time_col:
        out_col = output_time_col
        if out_col in df.columns:
            df = df.drop(columns=[out_col])
        df.insert(0, out_col, df.index)

    return df
