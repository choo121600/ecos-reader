"""
ecos-reader: 한국은행 ECOS Open API Python 클라이언트

한국은행 ECOS Open API를 Python에서 쉽고 일관된 방식으로 사용할 수 있는 라이브러리입니다.

Examples
--------
>>> import ecos
>>> ecos.set_api_key("your_api_key")

# 기준금리 조회
>>> df = ecos.get_base_rate()
>>> df.head()
        date  value unit
0 2024-01-01   3.50    %

# 소비자물가지수 조회
>>> df = ecos.get_cpi(start_date="202301", end_date="202312")
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    # 버전의 단일 출처는 git 태그 → 패키지 메타데이터 (hatch-vcs)
    __version__ = version("ecos-reader")
except PackageNotFoundError:  # 설치되지 않은 소스 트리에서 직접 import한 경우
    __version__ = "0.0.0+unknown"
__author__ = "yeonguk"

# 범용 조회 API (#100, #104)
from .access import get_series, list_items

# Config API
# Cache API
from .cache import DiskCache, clear_cache, disable_cache, enable_cache, get_disk_cache

# 카탈로그 탐색 API (#103)
from .catalog import get_table_tree, list_tables, load_catalog, search_tables

# Client
from .client import EcosClient, get_client, reset_client, set_client
from .config import clear_api_key, get_api_key, load_env, set_api_key

# Exceptions
from .exceptions import (
    EcosAPIError,
    EcosConfigError,
    EcosDeprecationWarning,
    EcosError,
    EcosNetworkError,
    EcosRateLimitError,
    EcosServerError,
    EcosValidationError,
)

# Indicator APIs
from .indicators import (
    INDICATORS,
    IndicatorSpec,
    # 국제수지 지표
    get_balance_of_payments,
    get_bank_deposit_rate,
    get_bank_lending,
    get_bank_lending_rate,
    # 금리 지표
    get_base_rate,
    # 채권시장 지표
    get_bond_market,
    get_borrower_loan,
    # 심리 지표
    get_business_sentiment,
    # 실물경기 지표 (#127 경기종합지수 포함)
    get_composite_index,
    get_consumer_sentiment,
    get_core_cpi,
    # 물가 지표
    get_cpi,
    get_cpi_by_category,
    get_cpi_monthly,
    # 고용 지표
    get_employment_rate,
    # 환율 지표
    get_exchange_rate,
    get_facility_investment,
    # 재정 지표
    get_fiscal_balance,
    # 성장 지표
    get_gdp,
    get_gdp_by_expenditure,
    get_gdp_by_industry,
    get_gdp_deflator,
    get_gdp_deflator_by_industry,
    get_gdp_growth_rate,
    get_household_credit,
    get_household_lending_detail,
    # 선언적 레지스트리 (#16)
    get_indicator,
    get_industrial_production,
    get_investor_trading,
    get_m1_variants,
    get_m2_by_holder,
    get_m2_variants,
    # 통화 지표
    get_money_supply,
    get_ppi,
    get_retail_sales,
    # 주식시장 지표
    get_stock_index,
    # 무역 지표
    get_trade,
    get_treasury_yield,
    get_unemployment_rate,
    get_yield_spread,
    list_indicators,
)

# Logging API
from .logging import setup_logging

# Metrics API
from .metrics import get_metrics_summary, reset_metrics

# 파서 헬퍼 (#100): 범용 조회 결과를 직접 가공할 때 사용
from .parser import normalize_stat_result, parse_response

# Rate limiter (#102)
from .ratelimit import RateLimiter, get_rate_limiter

__all__ = [
    # Version
    "__version__",
    # Config
    "set_api_key",
    "get_api_key",
    "clear_api_key",
    "load_env",
    # Cache
    "clear_cache",
    "disable_cache",
    "enable_cache",
    "DiskCache",
    "get_disk_cache",
    # Rate limiter (#102)
    "RateLimiter",
    "get_rate_limiter",
    # Client
    "EcosClient",
    "get_client",
    "set_client",
    "reset_client",
    # 범용 조회 API (#100, #104)
    "get_series",
    "list_items",
    "parse_response",
    "normalize_stat_result",
    # 카탈로그 탐색 API (#103)
    "search_tables",
    "list_tables",
    "get_table_tree",
    "load_catalog",
    # Exceptions
    "EcosError",
    "EcosAPIError",
    "EcosConfigError",
    "EcosNetworkError",
    "EcosRateLimitError",
    "EcosServerError",
    "EcosValidationError",
    "EcosDeprecationWarning",
    # 재정 지표
    "get_fiscal_balance",
    # 환율 지표
    "get_exchange_rate",
    # 국제수지 지표
    "get_balance_of_payments",
    # 심리 지표
    "get_business_sentiment",
    "get_consumer_sentiment",
    # 실물경기 지표
    "get_industrial_production",
    "get_facility_investment",
    "get_composite_index",
    "get_retail_sales",
    # 고용 지표
    "get_unemployment_rate",
    "get_employment_rate",
    # 무역 지표
    "get_trade",
    # 주식시장 지표
    "get_stock_index",
    "get_investor_trading",
    # 채권시장 지표
    "get_bond_market",
    # 금리 지표
    "get_base_rate",
    "get_treasury_yield",
    "get_yield_spread",
    "get_bank_deposit_rate",
    "get_bank_lending_rate",
    # 물가 지표
    "get_cpi",
    "get_core_cpi",
    "get_ppi",
    "get_cpi_monthly",
    "get_cpi_by_category",
    # 성장 지표
    "get_gdp",
    "get_gdp_deflator",
    "get_gdp_growth_rate",
    "get_gdp_by_industry",
    "get_gdp_by_expenditure",
    "get_gdp_deflator_by_industry",
    # 통화 지표
    "get_money_supply",
    "get_bank_lending",
    "get_m1_variants",
    "get_m2_variants",
    "get_m2_by_holder",
    "get_household_credit",
    "get_household_lending_detail",
    "get_borrower_loan",
    # 선언적 레지스트리 (#16)
    "get_indicator",
    "list_indicators",
    "INDICATORS",
    "IndicatorSpec",
    # Metrics
    "get_metrics_summary",
    "reset_metrics",
    # Logging
    "setup_logging",
]
