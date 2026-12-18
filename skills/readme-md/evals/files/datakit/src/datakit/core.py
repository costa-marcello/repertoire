"""Format conversion. process() was renamed to transform() in 2.0."""

import csv
import json
from pathlib import Path

FORMATS = ("csv", "json", "parquet")


def _read(path: Path) -> list[dict]:
    if path.suffix == ".csv":
        with path.open(newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    import pyarrow.parquet

    return pyarrow.parquet.read_table(path).to_pylist()


def transform(source: str, output_format: str = "json", output: str | None = None) -> Path:
    """Convert source to output_format and return the path written."""
    if output_format not in FORMATS:
        raise ValueError(f"output_format must be one of {FORMATS}")
    target = Path(output) if output else Path(source).with_suffix(f".{output_format}")
    rows = _read(Path(source))
    if output_format == "json":
        target.write_text(json.dumps(rows), encoding="utf-8")
    elif output_format == "csv":
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else [])
            writer.writeheader()
            writer.writerows(rows)
    else:
        import pyarrow
        import pyarrow.parquet

        pyarrow.parquet.write_table(pyarrow.Table.from_pylist(rows), target)
    return target
