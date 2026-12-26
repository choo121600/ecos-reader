"""고용 지표(실업률/고용률) 모듈 테스트"""

from __future__ import annotations

import re

import pytest
import responses

import ecos
from ecos.indicators.labor import get_employment_rate, get_unemployment_rate

_RESPONSE = {
    "StatisticSearch": {
        "row": [
            {"STAT_CODE": "901Y027", "TIME": "202401", "DATA_VALUE": "3.7", "UNIT_NAME": "%"},
            {"STAT_CODE": "901Y027", "TIME": "202402", "DATA_VALUE": "3.2", "UNIT_NAME": "%"},
        ]
    }
}

BOTH = pytest.mark.parametrize(
    ("func", "item"), [(get_unemployment_rate, "I61BC"), (get_employment_rate, "I61E")]
)


@pytest.mark.usefixtures("set_api_key")
class TestLaborRates:
    @BOTH
    @pytest.mark.parametrize(("seasonal_adj", "series"), [(False, "I28A"), (True, "I28B")])
    @responses.activate
    def test_requests_rate_item_and_series(self, func, item, seasonal_adj, series):
        responses.add(responses.GET, re.compile(r".*"), json=_RESPONSE, status=200)
        df = func(start_date="202401", end_date="202402", seasonal_adj=seasonal_adj)
        assert df.columns.tolist() == ["date", "value", "unit"]
        assert df["value"].tolist() == [3.7, 3.2]
        url = responses.calls[0].request.url.rstrip("/")
        assert url.endswith(f"/901Y027/M/202401/202402/{item}/{series}")

    @BOTH
    @pytest.mark.parametrize(
        ("frequency", "period"), [("monthly", "M"), ("quarterly", "Q"), ("annual", "A")]
    )
    @responses.activate
    def test_default_dates_follow_frequency(self, func, item, frequency, period):
        responses.add(responses.GET, re.compile(r".*"), json=_RESPONSE, status=200)
        func(frequency=frequency)
        date = {"M": r"\d{6}", "Q": r"\d{4}Q[1-4]", "A": r"\d{4}"}[period]
        assert re.search(
            rf"/901Y027/{period}/{date}/{date}/{item}/", responses.calls[0].request.url
        )

    @BOTH
    def test_invalid_frequency_raises(self, func, item):  # noqa: ARG002
        with pytest.raises(ValueError, match="frequency"):
            func(frequency="daily")

    @BOTH
    def test_seasonal_annual_raises(self, func, item):  # noqa: ARG002
        """ECOS는 계절조정 연간 값을 null로 준다 → 결측 대신 명확한 ValueError."""
        with pytest.raises(ValueError, match="계절조정"):
            func(seasonal_adj=True, frequency="annual")


def test_public_exports():
    assert {"get_unemployment_rate", "get_employment_rate"} <= set(ecos.__all__)
