"""
고용 지표 모듈

ECOS 통계표 ``901Y027``(경제활동인구)에서 실업률과 고용률을 조회합니다.
2-축 구조(항목 × 계열)이므로 계열을 원계열/계절조정 중 하나로 고정해 단일
시계열을 반환합니다.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from ..client import get_client
from ..constants import (
    ITEM_EMPLOYMENT_RATE,
    ITEM_LABOR_ORIGINAL,
    ITEM_LABOR_SEASONAL,
    ITEM_UNEMPLOYMENT_RATE,
    PERIOD_ANNUAL,
    PERIOD_MONTHLY,
    PERIOD_QUARTERLY,
    STAT_LABOR_FORCE,
)
from ..parser import normalize_stat_result, parse_response
from ._dates import default_annual, default_monthly, default_quarterly
from ._frequency import normalize_frequency

if TYPE_CHECKING:
    import pandas as pd


def _get_labor_rate(
    item_code: str,
    *,
    func_name: str,
    start_date: str | None,
    end_date: str | None,
    seasonal_adj: bool,
    frequency: str,
) -> pd.DataFrame:
    """901Y027의 비율 항목 하나를 단일 시계열로 조회한다."""
    frequency = normalize_frequency(
        frequency,
        allowed=("monthly", "quarterly", "annual"),
        func_name=func_name,
    )
    if seasonal_adj and frequency == "annual":
        raise ValueError(
            f"{func_name}(): 계절조정 계열은 연간(annual)으로 제공되지 않습니다. "
            "seasonal_adj=False 또는 frequency='monthly'/'quarterly'를 사용하세요."
        )
    period = {
        "monthly": PERIOD_MONTHLY,
        "quarterly": PERIOD_QUARTERLY,
        "annual": PERIOD_ANNUAL,
    }[frequency]

    if start_date is None or end_date is None:
        if frequency == "monthly":
            default_start, default_end = default_monthly(24)
        elif frequency == "quarterly":
            default_start, default_end = default_quarterly(5)
        else:
            default_start, default_end = default_annual(10)
        start_date = start_date or default_start
        end_date = end_date or default_end

    client = get_client()
    response = client.get_statistic_search(
        stat_code=STAT_LABOR_FORCE,
        period=period,
        start_date=start_date,
        end_date=end_date,
        item_code1=item_code,
        item_code2=ITEM_LABOR_SEASONAL if seasonal_adj else ITEM_LABOR_ORIGINAL,
    )

    df = parse_response(response)
    return normalize_stat_result(df)


def get_unemployment_rate(
    *,
    start_date: str | None = None,
    end_date: str | None = None,
    seasonal_adj: bool = False,
    frequency: Literal["monthly", "quarterly", "annual"] = "monthly",
) -> pd.DataFrame:
    """실업률을 조회합니다.

    ECOS 통계표 ``901Y027``(경제활동인구)의 실업률입니다. 실업률은 경제활동인구
    대비 실업자의 비율입니다.

    Parameters
    ----------
    start_date : str, optional
        조회 시작 시점. ``frequency`` 에 맞는 형식
        (월 ``YYYYMM`` / 분기 ``YYYYQn`` / 연 ``YYYY``). 기본값: 주기별 기본 범위.
    end_date : str, optional
        조회 종료 시점. (형식은 ``start_date`` 와 동일)
    seasonal_adj : bool, default False
        ``True`` 면 계절조정 계열, ``False`` 면 원계열(기본).
    frequency : str
        조회 주기. ``'monthly'``(기본)/``'quarterly'``/``'annual'``.

    Returns
    -------
    pd.DataFrame
        컬럼: ``date``, ``value``, ``unit``. ``value`` 는 실업률(%).

    Raises
    ------
    ValueError
        지원하지 않는 ``frequency`` 이거나, ``seasonal_adj=True`` 와
        ``frequency='annual'`` 을 함께 지정했을 때.

    Examples
    --------
    >>> import ecos
    >>> df = ecos.get_unemployment_rate()                    # 원계열(월)
    >>> df = ecos.get_unemployment_rate(seasonal_adj=True)   # 계절조정
    >>> df = ecos.get_unemployment_rate(frequency="annual")
    """
    return _get_labor_rate(
        ITEM_UNEMPLOYMENT_RATE,
        func_name="get_unemployment_rate",
        start_date=start_date,
        end_date=end_date,
        seasonal_adj=seasonal_adj,
        frequency=frequency,
    )


def get_employment_rate(
    *,
    start_date: str | None = None,
    end_date: str | None = None,
    seasonal_adj: bool = False,
    frequency: Literal["monthly", "quarterly", "annual"] = "monthly",
) -> pd.DataFrame:
    """고용률을 조회합니다.

    ECOS 통계표 ``901Y027``(경제활동인구)의 고용률입니다. 고용률은 15세 이상 인구
    대비 취업자의 비율입니다. OECD 비교에 쓰는 15~64세 고용률과는 다릅니다.

    Parameters
    ----------
    start_date : str, optional
        조회 시작 시점. ``frequency`` 에 맞는 형식
        (월 ``YYYYMM`` / 분기 ``YYYYQn`` / 연 ``YYYY``). 기본값: 주기별 기본 범위.
    end_date : str, optional
        조회 종료 시점. (형식은 ``start_date`` 와 동일)
    seasonal_adj : bool, default False
        ``True`` 면 계절조정 계열, ``False`` 면 원계열(기본).
    frequency : str
        조회 주기. ``'monthly'``(기본)/``'quarterly'``/``'annual'``.

    Returns
    -------
    pd.DataFrame
        컬럼: ``date``, ``value``, ``unit``. ``value`` 는 고용률(%).

    Raises
    ------
    ValueError
        지원하지 않는 ``frequency`` 이거나, ``seasonal_adj=True`` 와
        ``frequency='annual'`` 을 함께 지정했을 때.

    Examples
    --------
    >>> import ecos
    >>> df = ecos.get_employment_rate()                    # 원계열(월)
    >>> df = ecos.get_employment_rate(seasonal_adj=True)   # 계절조정
    >>> df = ecos.get_employment_rate(frequency="annual")
    """
    return _get_labor_rate(
        ITEM_EMPLOYMENT_RATE,
        func_name="get_employment_rate",
        start_date=start_date,
        end_date=end_date,
        seasonal_adj=seasonal_adj,
        frequency=frequency,
    )
