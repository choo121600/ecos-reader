# 재정 지표

한국 정부의 재정 수지 등 재정 관련 지표를 조회하는 방법을 설명합니다.

## 통합재정수지

정부의 통합재정수지 데이터를 조회합니다. 통합재정수지는 중앙정부와 지방정부를 합친 재정수지로, 국가의 재정 건전성을 나타내는 핵심 지표입니다.

### 기본 사용법

```python
import ecos

# 통합재정수지 조회
df = ecos.get_fiscal_balance()
print(df.tail())
```

### 기간 지정

```python
# 2020년 1월부터 2024년 12월까지
df = ecos.get_fiscal_balance(
    start_date="202001",
    end_date="202412"
)
```

!!! info "날짜 형식"
    재정수지는 월간 데이터이므로 `YYYYMM` 형식을 사용합니다.

### 반환 데이터 구조

| 컬럼 | 타입 | 설명 |
|------|------|------|
| `date` | datetime | 조회 월 |
| `value` | float | 해당 연도 1월부터의 누계 재정수지 (십억원) |
| `unit` | str | 단위 (십억원) |

!!! warning "값은 연초부터의 누계입니다"
    `value`는 그 해 1월부터 해당 월까지의 누계입니다. **월별 값을 더하면 안 됩니다.**
    연간 수지는 12월 값이고, 당월 수지는 같은 해 직전 월과의 차이입니다.

    ```python
    df = ecos.get_fiscal_balance(start_date="202001")
    df["monthly"] = df.groupby(df["date"].dt.year)["value"].diff().fillna(df["value"])
    ```

    위 계산은 조회를 1월부터 시작해야 맞습니다.

### 시각화

```python
import ecos
import matplotlib.pyplot as plt

# 통합재정수지 추이 (연초부터의 누계)
df = ecos.get_fiscal_balance(start_date="202001")

# 조원 단위로 변환
df['value_trillion'] = df['value'] / 1000

# 그래프
df.set_index('date')['value_trillion'].plot(
    kind='bar',
    title='통합재정수지 추이 (연초 누계)',
    ylabel='재정수지 (조원)',
    figsize=(14, 6),
    grid=True,
    color=['red' if x < 0 else 'blue' for x in df['value_trillion']]
)
plt.axhline(y=0, color='black', linestyle='-', linewidth=1)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

## 실전 활용 예제

### 연간 재정수지

12월 누계가 그 해의 연간 수지입니다.

```python
import ecos
import matplotlib.pyplot as plt

df = ecos.get_fiscal_balance(start_date="202001")

# 12월 값만 선택하고 조원 단위로 변환
december = df[df['date'].dt.month == 12]
annual = (december.set_index(december['date'].dt.year)['value'] / 1000).rename_axis('연도')

print("연간 통합재정수지 (조원):")
print(annual)

annual.plot(
    kind='bar',
    title='연간 통합재정수지',
    ylabel='재정수지 (조원)',
    figsize=(10, 6),
    grid=True,
    color=['red' if x < 0 else 'blue' for x in annual]
)
plt.axhline(y=0, color='black', linestyle='-', linewidth=1)
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()
```

### 당월 수지와 계절성 분석

```python
import ecos
import matplotlib.pyplot as plt

# 당월 수지를 구하려면 1월부터 조회해야 함
df = ecos.get_fiscal_balance(start_date="201001")

# 누계 → 당월 수지 (조원). 1월은 누계가 곧 당월 값
df['monthly'] = df.groupby(df['date'].dt.year)['value'].diff().fillna(df['value']) / 1000

monthly_avg = df.groupby(df['date'].dt.month)['monthly'].mean().rename_axis('월')

print("월별 평균 재정수지 (조원):")
print(monthly_avg)

monthly_avg.plot(
    kind='bar',
    title='월별 평균 재정수지 (계절성)',
    ylabel='평균 재정수지 (조원)',
    figsize=(12, 6),
    grid=True,
    color=['red' if x < 0 else 'blue' for x in monthly_avg]
)
plt.axhline(y=0, color='black', linestyle='-', linewidth=1)
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()
```

### GDP 대비 재정수지

```python
import ecos

fiscal = ecos.get_fiscal_balance(start_date="202001", end_date="202412")
gdp = ecos.get_gdp(frequency="annual", basis="nominal", start_date="2020", end_date="2024")

# 둘 다 십억원 단위. 재정수지는 12월 누계가 연간 값
december = fiscal[fiscal['date'].dt.month == 12]
balance = december.set_index(december['date'].dt.year)['value']
nominal_gdp = gdp.set_index(gdp['date'].dt.year)['value']

ratio = (balance / nominal_gdp * 100).round(2).rename_axis('연도')
print("명목 GDP 대비 통합재정수지 (%):")
print(ratio)
```

## 다음 단계

- [금융시장 지표](financial-markets.md) - 주식, 채권 등 금융시장 지표
- [성장 지표](growth.md) - GDP 등 경제성장 지표
- [예제: 거시경제 대시보드](../examples/dashboard.md) - 재정과 다른 지표를 결합한 대시보드
