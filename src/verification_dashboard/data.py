"""CSV data loading helpers for the verification dashboard."""

from __future__ import annotations

from csv import DictReader
from pathlib import Path
from typing import Dict, List


Dataset = Dict[str, List[dict]]


DATA_FILES = {
    "requirements": "requirements.csv",
    "verification_cases": "verification_cases.csv",
    "evidence": "evidence.csv",
}


def load_dataset(data_dir: Path | str) -> Dataset:
    """Load all CSV source files into a dictionary of row lists."""
    base_path = Path(data_dir)
    dataset: Dataset = {}
    for key, filename in DATA_FILES.items():
        with (base_path / filename).open("r", encoding="utf-8", newline="") as handle:
            dataset[key] = list(DictReader(handle))
    return dataset

