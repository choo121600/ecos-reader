# 고용 지표

실업률과 고용률을 조회하는 방법을 설명합니다. 두 지표 모두 ECOS 통계표 `901Y027`(경제활동인구)을 사용합니다.

## 실업률

경제활동인구 대비 실업자의 비율(%)입니다.

```python
import ecos

# 원계열, 월별 (기본값)
df = ecos.get_unemployment_rate()
print(df.tail())

# 계절조정 계열, 기간 지정
df = ecos.get_unemployment_rate(seasonal_adj=True, start_date="202001", end_date="202412")
```

## 고용률

15세 이상 인구 대비 취업자의 비율(%)입니다.

```python
import ecos

df = ecos.get_employment_rate()

# 분기, 연간 주기
df = ecos.get_employment_rate(frequency="quarterly", start_date="2020Q1", end_date="2024Q4")
df = ecos.get_employment_rate(frequency="annual", start_date="2015", end_date="2024")
```

!!! note "15~64세 고용률과 다릅니다"
    OECD 국가 비교에는 보통 15~64세 고용률을 씁니다. 이 함수는 15세 이상 전체 인구를
    기준으로 하므로 값이 더 낮습니다.

## 인자

두 함수의 인자는 같습니다. 모두 키워드로 전달합니다.

| 인자 | 기본값 | 설명 |
|------|--------|------|
| `start_date`, `end_date` | 주기별 기본 범위 | 월 `YYYYMM` / 분기 `YYYYQn` / 연 `YYYY` |
| `seasonal_adj` | `False` | `True`면 계절조정, `False`면 원계열 |
| `frequency` | `"monthly"` | `"monthly"` / `"quarterly"` / `"annual"` |

반환 컬럼은 `date`, `value`(%), `unit`입니다.

!!! warning "계절조정 + 연간 조합 불가"
    ECOS는 계절조정 연간 값을 제공하지 않습니다. `seasonal_adj=True`와 `frequency="annual"`을
    함께 쓰면 `ValueError`가 발생합니다.

!!! tip "전월과 비교할 때는 계절조정 계열"
    고용 지표는 계절에 따라 크게 움직입니다. 원계열은 전년 같은 달과, 계절조정 계열은 전월과
    비교하세요.

## 취업자 수 등 다른 항목

취업자, 실업자, 산업별 취업자 등은 `get_series()`로 조회합니다.

```python
import ecos

# 취업자 수 (천명, 원계열)
df = ecos.get_series(
    "901Y027", "M", item_code=["I61BA", "I28A"], start_date="202401", end_date="202412"
)

# 전체 항목 코드 확인
items = ecos.list_items("901Y027")
```

## 다음 단계

- [실물경기 지표](real-economy.md) - 생산·투자·경기종합지수
- [심리 지표](sentiment.md) - 기업·소비자 심리지수
- [성장 지표](growth.md) - GDP 등 경제성장 지표
