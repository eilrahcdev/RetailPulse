"""Reuse parsed local workbooks; uploads remain in memory."""

from hashlib import sha256
from datetime import date, datetime
import json
from numbers import Integral, Real
from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd


def encode_cell(value):
    if value is None:
        item = ["none"]
    elif value is pd.NA:
        item = ["na"]
    elif isinstance(value, str):
        item = ["str", value]
    elif isinstance(value, bool):
        item = ["bool", value]
    elif isinstance(value, Integral):
        item = ["int", int(value)]
    elif isinstance(value, Real):
        item = ["float", repr(float(value))]
    elif isinstance(value, (datetime, date)):
        item = [type(value).__name__, value.isoformat()]
    else:
        raise TypeError("Unsupported workbook cache cell")
    return json.dumps(item, ensure_ascii=False)


def decode_cell(value):
    item = json.loads(value)
    converters = {"str": str, "bool": bool, "int": int, "float": float,
                  "datetime": datetime.fromisoformat, "date": date.fromisoformat,
                  "Timestamp": pd.Timestamp}
    if item == ["none"]:
        return None
    if item == ["na"]:
        return pd.NA
    if len(item) != 2 or item[0] not in converters:
        raise ValueError("Invalid workbook cache cell")
    return converters[item[0]](item[1])


def read_cached_workbook(source, cache_dir, reader, required_columns):
    source = Path(source)
    cache_dir = Path(cache_dir)
    metadata = source.stat()
    parser = Path(__file__).with_name("data_processing.py").read_bytes() + Path(__file__).read_bytes()
    identity = f"{source.resolve()}|{metadata.st_size}|{metadata.st_mtime_ns}|{pd.__version__}".encode() + parser
    cached = cache_dir / f"workbook-{sha256(identity).hexdigest()[:24]}.parquet"
    try:
        if cached.exists():
            frame = pd.read_parquet(cached)
            for column in frame.attrs.pop("_rp_object_columns", []):
                frame[column] = pd.Series([decode_cell(value) for value in frame[column]], index=frame.index, dtype=object)
            if set(required_columns).issubset(frame.columns):
                return frame
    except (OSError, ValueError, TypeError, ImportError):
        pass

    frame = reader()
    temporary = None
    try:
        # A source edited during parsing must not seed the next startup's cache.
        current = source.stat()
        if (current.st_size, current.st_mtime_ns) != (metadata.st_size, metadata.st_mtime_ns):
            return frame
        cache_dir.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=cache_dir, suffix=".parquet", delete=False) as handle:
            temporary = Path(handle.name)
        stored = frame.copy(deep=False)
        object_columns = [column for column, dtype in frame.dtypes.items() if dtype == object]
        for column in object_columns:
            stored[column] = pd.Series([encode_cell(value) for value in frame[column]], index=frame.index, dtype="string")
        stored.attrs = {**frame.attrs, "_rp_object_columns": object_columns}
        stored.to_parquet(temporary, index=True)
        temporary.replace(cached)
    except (OSError, ValueError, TypeError, ImportError):
        # Cache availability does not determine whether a valid workbook can open.
        pass
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
    return frame
