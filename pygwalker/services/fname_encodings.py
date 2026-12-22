from typing import Any, Iterable, List
from math import ceil
from collections import defaultdict


def base36encode(s: str) -> str:
    """Converts an string to a base36 string."""
    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    number = int.from_bytes(s.encode(), "big")

    if not isinstance(number, int):
        raise TypeError("number must be an integer")

    base36 = ""

    if 0 <= number < len(alphabet):
        return alphabet[number]

    while number != 0:
        number, i = divmod(number, len(alphabet))
        base36 = alphabet[i] + base36

    return base36


def base36decode(s: str) -> str:
    """Converts a base36 string to an string."""
    number = int(s, 36)
    return number.to_bytes(ceil(number.bit_length() / 8), "big").decode()


def fname_encode(fname: str) -> str:
    """Encode fname in base32

    Args:
        - fname (str): Suppose to be str

    Returns:
        str
    """
    return "GW_" + base36encode(fname)


def fname_decode(encode_fname: str) -> str:
    """Decode fname in base32"""
    return base36decode(encode_fname[3:])


def _normalize_column_name(col: Any) -> str:
    """Convert a column label (including MultiIndex tuples and non-strings) to a string."""
    if isinstance(col, str):
        return col
    if isinstance(col, tuple):
        parts = [_normalize_column_name(part) for part in col]
        non_empty = [part for part in parts if part != ""]
        return "_".join(non_empty) if non_empty else "_".join(parts)
    return str(col)


def rename_columns(columns: Iterable[Any]) -> List[str]:
    """Rename columns to strings and deduplicate colliding names."""
    column_map = defaultdict(int)
    used_columns = set()
    renamed_columns = []
    for col in columns:
        col = _normalize_column_name(col).replace("\\", "-")
        if col not in used_columns:
            new_col = col
        else:
            idx = max(column_map[col], 1)
            while f"{col}_{idx}" in used_columns:
                idx += 1
            new_col = f"{col}_{idx}"
            column_map[col] = idx
        column_map[col] += 1
        used_columns.add(new_col)
        renamed_columns.append(new_col)
    return renamed_columns
