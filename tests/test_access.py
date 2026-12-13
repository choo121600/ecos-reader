"""
범용 조회 API(get_series) 단위 테스트 (#100, ADR 0001).

실제 ECOS API를 호출하지 않고 mock 응답으로 검증한다.
"""

from __future__ import annotations

import warnings

import pandas as pd
import pytest

import ecos
from ecos.access import _is_empty_axis, _resolve_item_codes, normalize_period

from .conftest import make_empty_response, make_statistic_search_response


class _StubClient:
    """get_statistic_search 호출 인자를 기록하고 고정 응답을 반환하는 스텁."""

    def __init__(self, response: dict) -> None:
        self.response = response
        self.calls: list[dict] = []

    def get_statistic_search(self, **kwargs):
        self.calls.append(kwargs)
        return self.response


# ---------------------------------------------------------------------------
# period 어휘 정규화 (ADR §2.3)
# ---------------------------------------------------------------------------


class TestNormalizePeriod:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("daily", "D"),
            ("monthly", "M"),
            ("quarterly", "Q"),
            ("annual", "A"),
            ("semiannual", "S"),
            ("semimonthly", "SM"),
        ],
    )
    def test_canonical(self, value, expected):
        assert normalize_period(value) == expected

    @pytest.mark.parametrize(
        ("value", "expected"),
        [("D", "D"), ("M", "M"), ("Q", "Q"), ("A", "A"), ("S", "S"), ("SM", "SM")],
    )
    def test_raw_code_passthrough(self, value, expected):
        assert normalize_period(value) == expected

    @pytest.mark.parametrize("value", ["Daily", "MONTHLY", "sm", "Sm", " annual "])
    def test_case_insensitive_and_strip(self, value):
        # 대소문자/공백 무관하게 정규화된다.
        assert normalize_period(value) in {"D", "M", "Q", "A", "S", "SM"}

    @pytest.mark.parametrize("value", ["weekly", "yearly", "", "MM", "x"])
    def test_invalid_raises(self, value):
        with pytest.raises(ValueError, match="period"):
            normalize_period(value)


# ---------------------------------------------------------------------------
# item_code 선택자 매핑 (ADR §2.1)
# ---------------------------------------------------------------------------


class TestResolveItemCodes:
    def test_none_is_all_empty(self):
        assert _resolve_item_codes(None) == ["", "", "", ""]

    def test_single_string(self):
        assert _resolve_item_codes("0101000") == ["0101000", "", "", ""]

    def test_list_multi_axis(self):
        assert _resolve_item_codes(["A", "B"]) == ["A", "B", "", ""]

    def test_full_four_axes(self):
        assert _resolve_item_codes(["A", "B", "C", "D"]) == ["A", "B", "C", "D"]

    def test_too_many_raises(self):
        with pytest.raises(ValueError, match="최대 4"):
            _resolve_item_codes(["A", "B", "C", "D", "E"])


# ---------------------------------------------------------------------------
# get_series — tidy 출력 스키마 (ADR §2.2)
# ---------------------------------------------------------------------------


class TestGetSeriesSingleAxis:
    def test_single_axis_tidy(self):
        client = _StubClient(make_statistic_search_response())
        df = ecos.get_series(
            "722Y001",
            "monthly",
            start_date="202401",
            end_date="202403",
            item_code="0101000",
            client=client,
        )

        # date, value, unit, 비어있지 않은 item_code1/item_name1만 포함
        assert df.columns.tolist() == ["date", "value", "unit", "item_code1", "item_name1"]
        assert pd.api.types.is_datetime64_any_dtype(df["date"])
        assert len(df) == 3
        # 날짜 오름차순 정렬
        assert df["date"].is_monotonic_increasing

    def test_empty_axes_dropped(self):
        # item_code2~4가 빈 문자열인 응답 → 해당 축 컬럼 제외
        data = [
            {
                "STAT_CODE": "722Y001",
                "ITEM_CODE1": "0101000",
                "ITEM_NAME1": "기준금리",
                "ITEM_CODE2": "",
                "ITEM_NAME2": "",
                "TIME": "202401",
                "DATA_VALUE": "3.50",
                "UNIT_NAME": "%",
            }
        ]
        client = _StubClient(make_statistic_search_response(data=data))
        df = ecos.get_series("722Y001", "M", start_date="202401", end_date="202401", client=client)
        assert "item_code2" not in df.columns
        assert "item_code1" in df.columns

    def test_period_mapped_to_raw_code(self):
        client = _StubClient(make_statistic_search_response())
        ecos.get_series("722Y001", "monthly", start_date="202401", end_date="202403", client=client)
        assert client.calls[0]["period"] == "M"

    def test_item_code_mapped_to_axes(self):
        client = _StubClient(make_statistic_search_response())
        ecos.get_series(
            "200Y001",
            "Q",
            start_date="2024Q1",
            end_date="2024Q4",
            item_code=["10101", "10102"],
            client=client,
        )
        call = client.calls[0]
        assert call["item_code1"] == "10101"
        assert call["item_code2"] == "10102"
        assert call["item_code3"] == ""
        assert call["item_code4"] == ""


class TestGetSeriesMultiAxis:
    def test_multi_axis_long_format(self):
        # 2축 항목이 별도 행으로 보존되는 long-format
        data = [
            {
                "STAT_CODE": "200Y001",
                "ITEM_CODE1": "10101",
                "ITEM_NAME1": "항목A",
                "ITEM_CODE2": "20201",
                "ITEM_NAME2": "세부1",
                "TIME": "2024Q1",
                "DATA_VALUE": "100",
                "UNIT_NAME": "십억원",
            },
            {
                "STAT_CODE": "200Y001",
                "ITEM_CODE1": "10101",
                "ITEM_NAME1": "항목A",
                "ITEM_CODE2": "20202",
                "ITEM_NAME2": "세부2",
                "TIME": "2024Q1",
                "DATA_VALUE": "200",
                "UNIT_NAME": "십억원",
            },
        ]
        client = _StubClient(make_statistic_search_response(data=data))
        df = ecos.get_series(
            "200Y001",
            "quarterly",
            start_date="2024Q1",
            end_date="2024Q1",
            item_code=["10101"],
            client=client,
        )
        assert df.columns.tolist() == [
            "date",
            "value",
            "unit",
            "item_code1",
            "item_name1",
            "item_code2",
            "item_name2",
        ]
        # 두 항목조합이 별도 행으로 유지됨
        assert len(df) == 2
        assert set(df["item_code2"]) == {"20201", "20202"}


# ---------------------------------------------------------------------------
# get_series — tidy=False 이스케이프 해치 & 에러 의미 (ADR §2.2/§2.4)
# ---------------------------------------------------------------------------


class TestGetSeriesRawAndErrors:
    def test_tidy_false_returns_raw_columns(self):
        client = _StubClient(make_statistic_search_response())
        df = ecos.get_series(
            "722Y001",
            "M",
            start_date="202401",
            end_date="202403",
            tidy=False,
            client=client,
        )
        # parse_response의 원본 컬럼(snake_case) 그대로 — stat_name/time 포함
        assert "time" in df.columns
        assert "stat_name" in df.columns

    def test_empty_result_returns_empty_df(self):
        client = _StubClient(make_empty_response())
        df = ecos.get_series("722Y001", "M", start_date="202401", end_date="202403", client=client)
        assert df.empty

    def test_invalid_period_fails_before_network(self):
        client = _StubClient(make_statistic_search_response())
        with pytest.raises(ValueError, match="period"):
            ecos.get_series(
                "722Y001", "weekly", start_date="202401", end_date="202403", client=client
            )
        # 네트워크 호출이 일어나지 않아야 한다.
        assert client.calls == []

    def test_too_many_item_codes_fails_before_network(self):
        client = _StubClient(make_statistic_search_response())
        with pytest.raises(ValueError, match="최대 4"):
            ecos.get_series(
                "722Y001",
                "M",
                start_date="202401",
                end_date="202403",
                item_code=["a", "b", "c", "d", "e"],
                client=client,
            )
        assert client.calls == []


# ---------------------------------------------------------------------------
# get_series — 자동 페이지네이션 (#101)
# ---------------------------------------------------------------------------


class _PagedStubClient:
    """start/end 윈도우로 슬라이스해 list_total_count와 함께 반환하는 스텁."""

    def __init__(self, total: int) -> None:
        # 연도 TIME으로 고유 행 생성(tidy 변환 가능하도록 유효 시간 표기).
        self.all_rows = [
            {
                "STAT_CODE": "TESTPAGE",
                "ITEM_CODE1": "X",
                "ITEM_NAME1": "항목",
                "TIME": str(1500 + i),  # 1500.. 고유 연도
                "DATA_VALUE": str(i),
                "UNIT_NAME": "u",
            }
            for i in range(total)
        ]
        self.calls: list[tuple[int, int]] = []

    def get_statistic_search(self, *, start: int, end: int, **_kwargs):
        self.calls.append((start, end))
        page = self.all_rows[start - 1 : end]  # 1-based inclusive
        return {"StatisticSearch": {"list_total_count": len(self.all_rows), "row": page}}


class TestGetSeriesPagination:
    def test_single_page_when_within_window(self):
        client = _PagedStubClient(total=5)
        df = ecos.get_series(
            "TESTPAGE", "A", start_date="1500", end_date="3000", client=client, page_size=10
        )
        assert len(df) == 5
        assert client.calls == [(1, 10)]  # 한 번만 호출

    def test_multi_page_fetches_all(self):
        client = _PagedStubClient(total=25)
        df = ecos.get_series(
            "TESTPAGE", "A", start_date="1500", end_date="3000", client=client, page_size=10
        )
        assert len(df) == 25  # 전량 수신
        assert client.calls == [(1, 10), (11, 20), (21, 30)]

    def test_exact_multiple_stops_via_total(self):
        # 정확히 2페이지(20행)일 때 list_total_count로 종료(빈 3페이지 호출 안 함)
        client = _PagedStubClient(total=20)
        df = ecos.get_series(
            "TESTPAGE", "A", start_date="1500", end_date="3000", client=client, page_size=10
        )
        assert len(df) == 20
        assert client.calls == [(1, 10), (11, 20)]

    def test_max_rows_guard_truncates_and_warns(self):
        client = _PagedStubClient(total=25)
        with pytest.warns(UserWarning, match="max_rows"):
            df = ecos.get_series(
                "TESTPAGE",
                "A",
                start_date="1500",
                end_date="3000",
                client=client,
                page_size=10,
                max_rows=15,
            )
        assert len(df) == 15  # 가드까지만

    def test_invalid_pagination_params(self):
        client = _PagedStubClient(total=5)
        with pytest.raises(ValueError, match="max_rows와 page_size"):
            ecos.get_series(
                "TESTPAGE", "A", start_date="1500", end_date="3000", client=client, page_size=0
            )


# ---------------------------------------------------------------------------
# list_items — 항목 탐색 (#104)
# ---------------------------------------------------------------------------


class _ItemStubClient:
    """get_statistic_item_list 호출 인자를 기록하고 고정 응답을 반환하는 스텁."""

    def __init__(self, response: dict) -> None:
        self.response = response
        self.calls: list[dict] = []

    def get_statistic_item_list(self, **kwargs):
        self.calls.append(kwargs)
        return self.response


def _make_item_list_response(rows: list[dict]) -> dict:
    return {"StatisticItemList": {"row": rows}}


class TestListItems:
    def test_normalized_columns_and_empty_dropped(self):
        # p_item_code/p_item_name/weight가 전부 빈 응답 → 해당 컬럼 제외
        rows = [
            {
                "STAT_CODE": "722Y001",
                "STAT_NAME": "기준금리",
                "GRP_CODE": "Group1",
                "GRP_NAME": "계정항목",
                "ITEM_CODE": "0101000",
                "ITEM_NAME": "한국은행 기준금리",
                "P_ITEM_CODE": "",
                "P_ITEM_NAME": "",
                "CYCLE": "M",
                "START_TIME": "199905",
                "END_TIME": "202604",
                "DATA_CNT": "324",
                "UNIT_NAME": "연%",
                "WEIGHT": "",
            }
        ]
        client = _ItemStubClient(_make_item_list_response(rows))
        df = ecos.list_items("722Y001", client=client)

        # stat_code/stat_name은 입력 중복이라 제외
        assert "stat_code" not in df.columns
        assert "stat_name" not in df.columns
        # 핵심 항목 컬럼 포함
        for col in ("item_code", "item_name", "cycle", "start_time", "end_time", "unit"):
            assert col in df.columns
        # 전부 빈 컬럼 제거
        assert "p_item_code" not in df.columns
        assert "weight" not in df.columns
        # 컬럼 순서가 선호 순서를 따름
        assert df.columns.tolist()[0:3] == ["item_code", "item_name", "cycle"]
        assert df.iloc[0]["item_code"] == "0101000"

    def test_multiple_cycles_preserved(self):
        # 같은 항목이 주기(A/D/M)별로 별도 행
        rows = [
            {"ITEM_CODE": "0101000", "ITEM_NAME": "기준금리", "CYCLE": c, "UNIT_NAME": "연%"}
            for c in ("A", "D", "M")
        ]
        client = _ItemStubClient(_make_item_list_response(rows))
        df = ecos.list_items("722Y001", client=client)
        assert len(df) == 3
        assert set(df["cycle"]) == {"A", "D", "M"}

    def test_passes_stat_code_to_client(self):
        client = _ItemStubClient(_make_item_list_response([{"ITEM_CODE": "0", "CYCLE": "M"}]))
        ecos.list_items("901Y009", client=client)
        assert client.calls[0]["stat_code"] == "901Y009"

    def test_empty_result_returns_empty_df(self):
        client = _ItemStubClient(make_empty_response())
        df = ecos.list_items("722Y001", client=client)
        assert df.empty


class TestIsEmptyAxis:
    def test_all_nan_float64_no_warning(self):
        # pandas 3.x/4.x: float64 전량 결측 시리즈에 fillna("") 시 Pandas4Warning 방지
        series = pd.Series([float("nan"), float("nan")], dtype="float64")
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            assert _is_empty_axis(series) is True

    @pytest.mark.parametrize("dtype", ["float64", "object"])
    def test_empty_series_no_warning(self, dtype):
        series = pd.Series([], dtype=dtype)
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            assert _is_empty_axis(series) is True

    def test_whitespace_and_nulls_object_dtype_no_warning(self):
        series = pd.Series(["", "   ", None, float("nan"), pd.NA], dtype="object")
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            assert _is_empty_axis(series) is True

    def test_whitespace_and_nulls_default_string_dtype_no_warning(self):
        series = pd.Series(["", " \t ", None, float("nan")])
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            assert _is_empty_axis(series) is True

    def test_mixed_non_empty_string_returns_false(self):
        series = pd.Series(["0101000", None, ""])
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            assert _is_empty_axis(series) is False

    def test_non_empty_numeric_series_returns_false(self):
        series = pd.Series([1.5, float("nan")], dtype="float64")
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            assert _is_empty_axis(series) is False


def test_public_exports():
    # 공개 export 확인 (#100, #104)
    names = ("get_series", "list_items", "parse_response", "normalize_stat_result")
    for name in names:
        assert hasattr(ecos, name)
        assert name in ecos.__all__
