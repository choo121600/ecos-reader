"""scripts/snapshot_item_units.py의 pandas NaN/None 정규화 단위 테스트."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import pandas as pd


def _load_snapshot_module() -> Any:
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "snapshot_item_units.py"
    spec = importlib.util.spec_from_file_location("snapshot_item_units", script_path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


snapshot_item_units = _load_snapshot_module()


def test_extract_normalizes_none_and_nan_units_to_none_string() -> None:
    """혼합 unit 컬럼의 None/NaN/pd.NA가 'nan'이 아닌 'None'으로 직렬화된다."""
    df = pd.DataFrame(
        {
            "item_code": ["A", "A", "B", "C"],
            "unit": ["%", None, float("nan"), pd.NA],
            "cycle": ["M", "Q", "M", "A"],
        }
    )

    catalog, cycles = snapshot_item_units._extract_item_units_and_cycles(df)

    assert catalog == {
        "A": ["%", "None"],
        "B": ["None"],
        "C": ["None"],
    }
    assert cycles == ["A", "M", "Q"]


def test_extract_handles_pandas3_string_dtype_with_nan_na_value() -> None:
    """pandas StringDtype(na_value=nan) 형태에서도 누락 단위를 'None'으로 유지한다."""
    nan = float("nan")
    df = pd.DataFrame(
        {
            "item_code": pd.Series(["X", "Y"], dtype=pd.StringDtype()),
            "unit": pd.Series(["십억원", nan], dtype=object),
            "cycle": pd.Series(["M", nan], dtype=object),
        }
    )
    try:
        str_nan_dtype = pd.StringDtype(na_value=nan)
        df["unit"] = pd.Series(["십억원", None], dtype=str_nan_dtype)
        df["cycle"] = pd.Series(["M", None], dtype=str_nan_dtype)
    except TypeError:
        pass

    catalog, cycles = snapshot_item_units._extract_item_units_and_cycles(df)

    assert catalog == {"X": ["십억원"], "Y": ["None"]}
    assert cycles == ["M"]


def test_extract_handles_missing_unit_column() -> None:
    """unit 컬럼이 아예 없는 표(예: 511Y002)도 'None'으로 직렬화된다."""
    df = pd.DataFrame(
        {
            "item_code": ["CSI01", "CSI02"],
            "cycle": ["M", "M"],
        }
    )

    catalog, cycles = snapshot_item_units._extract_item_units_and_cycles(df)

    assert catalog == {
        "CSI01": ["None"],
        "CSI02": ["None"],
    }
    assert cycles == ["M"]


def test_extract_omits_missing_and_empty_cycles() -> None:
    """cycle의 None/NaN/pd.NA/빈 문자열은 cycles 목록에 포함되지 않는다."""
    df = pd.DataFrame(
        {
            "item_code": ["I1", "I2", "I3", "I4", "I5"],
            "unit": ["%", "%", "%", "%", "%"],
            "cycle": [None, float("nan"), pd.NA, "", "Q"],
        }
    )

    catalog, cycles = snapshot_item_units._extract_item_units_and_cycles(df)

    assert catalog == {f"I{i}": ["%"] for i in range(1, 6)}
    assert cycles == ["Q"]


def test_extract_empty_dataframe() -> None:
    """빈 DataFrame은 빈 dict와 빈 list를 반환한다."""
    df = pd.DataFrame()

    catalog, cycles = snapshot_item_units._extract_item_units_and_cycles(df)

    assert catalog == {}
    assert cycles == []
