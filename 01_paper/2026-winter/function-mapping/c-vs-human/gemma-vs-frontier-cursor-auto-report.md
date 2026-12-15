# Gemma 통합추론 vs 프론티어 모델(Cursor - Auto) — 1차 검증 결과

> 2026-12-15. n=60 (작업당 20). 시드 `20261215`. 작업 간 특허 비중복. fulltext 전원 존재.  
> 프론티어 모델의 원문 판정 시 Gemma 통합추론 결과를 가림. 계획: [c-vs-human-validation-plan.md](../c-vs-human-validation-plan.md).  
> 판정 에이전트: W1·W2·W3 각각 별도 Cursor - Auto 에이전트가 팩/원문 판정.

---

## 1. 표본 (Gemma 판정 기준 층화 추출)

| 작업 | Direct | Substitute | Partial | Uncertain | None | 합 |
|---|---:|---:|---:|---:|---:|---:|
| W1 | 4 | 4 | 4 | 4 | 4 | 20 |
| W2 | 1 | 6 | 6 | 4 | 3 | 20 |
| W3 | 6 | 6 | 2 | 4 | 2 | 20 |
| **전체** | **11** | **16** | **12** | **12** | **9** | **60** |

---

## 2. 프론티어 모델(Cursor - Auto) 원문 판정 분포

| 작업 | Direct | Substitute | Partial | Uncertain | None | Related |
|---|---:|---:|---:|---:|---:|---:|
| W1 | 8 | 4 | 0 | 2 | 6 | **12** |
| W2 | 2 | 4 | 0 | 0 | 14 | **6** |
| W3 | 6 | 3 | 4 | 1 | 6 | **13** |
| **전체** | **16** | **11** | **4** | **3** | **26** | **31** |

---

## 3. Related 판정 성능 (Precision / Recall)

본 연구의 목적은 특허 분류 자체의 정확도 향상보다는 작업별 관련 기술의 식별 및 기술공급 분석에 있다. 따라서 Direct, Substitute, Partial을 Related로 통합하고, 관련 기술의 과대 판정과 누락을 중심으로 평가한다.

Gemma 통합추론 결과를 평가 대상으로 설정하고, 프론티어 모델(Cursor - Auto)의 독립적인 원문 판정 결과를 참조 기준으로 활용한다.

이진 분류 성능 평가에서는 Related를 Positive, Uncertain과 None을 Negative로 처리한다. 이는 평가 지표 산출을 위한 조작적 정의이며, Uncertain이 실제로 비관련 기술임을 의미하지 않는다.

### 3.1 이진 혼동행렬 및 평가 지표 정의

| 구분 | 프론티어 모델 Related | 프론티어 모델 Non-Related |
|---|---|---|
| **Gemma Related** | TP (True Positive) | FP (False Positive) |
| **Gemma Non-Related** | FN (False Negative) | TN (True Negative) |

- **TP (True Positive):** 관련 기술을 관련 기술로 정확히 식별.
- **FP (False Positive):** 비관련 기술을 관련 기술로 과대 판정.
- **FN (False Negative):** 관련 기술을 식별하지 못함.
- **TN (True Negative):** 비관련 기술을 비관련 기술로 정확히 판정.

평가 지표는 다음과 같이 산출한다.

- **Precision(정밀도)** = TP / (TP + FP): Gemma가 Related로 판정한 특허 중 프론티어 모델의 원문 판정에서도 Related인 비율.
- **Recall(재현율)** = TP / (TP + FN): 프론티어 모델의 원문 판정에서 Related인 특허 중 Gemma가 Related로 식별한 비율.
- **F1-score** = 2 × Precision × Recall / (Precision + Recall): Precision과 Recall의 조화평균.

### 3.2 작업별 평가 결과

| 작업 | Gemma Related | 프론티어 모델 Related | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W1 | 12 | 12 | 10 | 2 | 2 | 6 | 83.3% | 83.3% | 83.3% |
| W2 | 13 | 6 | 6 | 7 | 0 | 7 | 46.2% | 100.0% | 63.2% |
| W3 | 14 | 13 | 11 | 3 | 2 | 4 | 78.6% | 84.6% | 81.5% |
| **전체** | **39** | **31** | **27** | **12** | **4** | **17** | **69.2%** | **87.1%** | **77.1%** |

전체 표본에서 Gemma 통합추론은 Precision 69.2%, Recall 87.1%를 나타냈다. 이는 Gemma가 관련 기술을 일부 과대 판정하지만, 프론티어 모델의 원문 판정에서 확인된 관련 기술의 대부분을 식별하는 성향이 있음을 보여준다.

특히 모든 작업에서 Recall이 83% 이상으로 나타났으며, W2에서는 낮은 Precision에도 불구하고 Recall 100%를 기록하였다.

전체 지표는 60건의 TP, FP, FN, TN을 합산하여 계산한 micro-average이며, 모집단 비중을 반영하지 않은 표본 기준 결과이다.

---

## 4. 통합 혼동행렬 (행=Gemma, 열=프론티어 모델)

### W1

| Gemma \ 프론티어 모델 | Related | Uncertain | None |
|---|---:|---:|---:|
| Related | 10 | 0 | 2 |
| Uncertain | 2 | 2 | 0 |
| None | 0 | 0 | 4 |

### W2

| Gemma \ 프론티어 모델 | Related | Uncertain | None |
|---|---:|---:|---:|
| Related | 6 | 0 | 7 |
| Uncertain | 0 | 0 | 4 |
| None | 0 | 0 | 3 |

### W3

| Gemma \ 프론티어 모델 | Related | Uncertain | None |
|---|---:|---:|---:|
| Related | 11 | 0 | 3 |
| Uncertain | 2 | 1 | 1 |
| None | 0 | 0 | 2 |

### 전체

| Gemma \ 프론티어 모델 | Related | Uncertain | None |
|---|---:|---:|---:|
| Related | 27 | 0 | 12 |
| Uncertain | 4 | 3 | 5 |
| None | 0 | 0 | 9 |

---

## 5. 보조 지표 및 오류 방향

### 5.1 판정 일치율

| 작업 | 상세 일치 (5개 유형) | 통합 일치 (Related/Uncertain/None) |
|---|---:|---:|
| W1 | 65.0% | 80.0% |
| W2 | 40.0% | 45.0% |
| W3 | 55.0% | 70.0% |
| **전체** | **53.3%** | **65.0%** |

### 5.2 Uncertain 및 None의 Related 전환

| 작업 | Uncertain→Related | None→Related |
|---|---|---|
| W1 | 50% (2/4) | 0% (0/4) |
| W2 | 0% (0/4) | 0% (0/3) |
| W3 | 50% (2/4) | 0% (0/2) |
| **전체** | **33.3% (4/12)** | **0% (0/9)** |

Gemma가 None으로 판정한 9건에서는 프론티어 모델의 원문 판정 기준 Related가 발견되지 않았다. 반면 Uncertain 12건 중 4건은 Related로 판정되었다.

따라서 Gemma 통합추론은 비관련 기술의 배제에 유용할 가능성이 있으나, Uncertain에는 잠재적인 관련 기술이 포함되어 있으므로 None과 동일하게 해석하기 어렵다.

---

## 6. 해석 및 최종 매핑 적용 방향

### W1

- Precision 83.3%, Recall 83.3%로 비교적 균형적인 성능을 나타냄.
- 과대 판정(FP) 2건, 누락(FN) 2건으로 특정 오류 방향에 크게 편중되지 않음.
- Related 식별은 비교적 안정적이나, Direct·Substitute·Partial 간 상세 유형 구분에는 불확실성이 남아 있음.

### W2

- Precision 46.2%, Recall 100%로 과대 판정 성향이 뚜렷함.
- Gemma가 Related로 판정한 13건 중 7건이 프론티어 모델의 원문 판정에서 None으로 분류됨.
- 다만 프론티어 모델이 Related로 판정한 6건은 모두 Gemma에서도 Related로 식별됨.
- 따라서 W2의 Gemma 통합추론 결과는 관련 기술을 넓게 포착하는 후보군 식별에 활용 가능하나, Related 규모를 확정적인 기술공급량으로 해석할 때는 주의가 필요함.
- **연구자 원문 후속 검토:** 불일치 11건을 사람이 다시 읽은 결과, 7건에서 W2 구성 기능(두둑·매몰) 관련성이 확인되었고 4건은 미확인. FP의 일부는 오분류가 아니라 **작업 완결성 vs 구성 기능** 판단 범위 차이일 수 있음. 정량 지표는 재산출하지 않음. → [w2-human-error-analysis.md](w2-human-error-analysis.md)

### W3

- Precision 78.6%, Recall 84.6%로 비교적 높은 Related 식별 성능을 나타냄.
- 과대 판정(FP) 3건, 누락(FN) 2건이 확인됨.
- Uncertain 4건 중 2건이 Related로 판정되어 잠재적인 기술공급 누락 가능성이 존재함.
- 최종 기술공급 분석에서 Uncertain의 규모와 영향을 별도로 고려할 필요가 있음.

### 종합 및 방법론 결정

기존 §7이 매핑 방법 간 비교였다면, 이번 검증은 Gemma 통합추론의 매핑 결과를 프론티어 모델(Cursor - Auto)의 독립적인 원문 판정과 비교하여 관련 기술의 식별 성능과 오류 방향을 확인하는 데 목적이 있다.

주요 결과는 다음과 같다.

- 전체 Precision 69.2%, Recall 87.1%로 정밀도보다 재현율이 높은 성향을 나타냄.
- 과대 판정(FP) 12건, 누락(FN) 4건으로 관련 기술을 누락하기보다는 넓게 포착하는 경향이 관찰됨.
- 모든 작업에서 Recall이 83% 이상으로 나타남.
- None에서 Related로 전환된 사례는 없었으나, Uncertain에서는 일부 관련 기술이 확인됨.

본 연구는 특허 분류 알고리즘의 성능 최적화보다는 사회적 수요에 대응하는 기술공급의 식별 및 기술기회 발굴을 목적으로 한다. 이러한 목적에서는 잠재적인 관련 기술을 조기에 배제하지 않는 것이 중요하다.

따라서 현재 Gemma 통합추론 방법론과 기존 5개 매핑 유형을 유지하고, 후속 기술공급 및 기술기회 분석을 진행한다.

다만 다음 사항을 최종 결과 해석에 반영한다.

- Related는 Gemma 통합추론이 식별한 기술공급 후보로 해석하며, 확정적인 기술공급량과 구분한다.
- W2의 Related 과대 판정 가능성을 고려한다.
- Uncertain은 비관련 기술로 확정하지 않고 별도의 불확실성 영역으로 유지한다.
- 필요시 Uncertain의 Related 전환에 따른 기술공급 분포의 민감도 분석을 수행한다.

본 검증은 Gemma 통합추론의 판정 결과를 가린 독립적인 LLM 기반 원문 교차검증이며, 전문가에 의한 정답 검증과는 구분된다. 프론티어 모델은 Cursor - Auto 환경에서 수행된 판정을 지칭하며, 실제 사용된 개별 모델의 명칭 및 버전은 본 검증 기록에서 특정하지 않는다.

또한 60건의 층화표본을 대상으로 한 초기 검증이므로, 모집단 전체의 분류 성능이나 작업별 기술공급 비율을 직접 추정하는 근거로 사용하지 않는다.

---

## 7. 통합 불일치 목록

총 **21** / 60

| sample | id | task | Gemma 통합추론 | 프론티어 모델(Cursor - Auto) |
|---|---|---|---|---|
| S009 | CN113243197A | W1 | partial | none |
| S013 | CN104982261A | W1 | substitute | none |
| S019 | CN116250523A | W1 | uncertain | substitute |
| S020 | RU200717U1 | W1 | uncertain | direct |
| S025 | CN105874931A | W2 | partial | none |
| S026 | CN107182995A | W2 | partial | none |
| S027 | CN107318405A | W2 | partial | none |
| S028 | CN108496420A | W2 | partial | none |
| S029 | CN110214660A | W2 | partial | none |
| S030 | CN120694013A | W2 | partial | none |
| S034 | CN112470563A | W2 | substitute | none |
| S037 | CN105960845A | W2 | uncertain | none |
| S038 | CN106961846A | W2 | uncertain | none |
| S039 | CN110024514A | W2 | uncertain | none |
| S040 | CN119183696A | W2 | uncertain | none |
| S043 | CN119837104B | W3 | direct | none |
| S050 | CN112243825A | W3 | partial | none |
| S056 | WO2025006467A2 | W3 | substitute | none |
| S058 | CN110149817A | W3 | uncertain | partial |
| S059 | CN111247889A | W3 | uncertain | none |
| S060 | CN114375626A | W3 | uncertain | partial |

---

## 파일

- `c_vs_human_sample.csv` — 표본 및 Gemma 통합추론 결과
- `judgments_W1.csv` · `W2` · `W3` · `judgments_all.csv`
- `c_vs_human_merged.csv`
- `packs/` — 가림 판정용 원문 팩
- [w2-human-error-analysis.md](w2-human-error-analysis.md) — W2 불일치 11건 **연구자 직접** 원문 검토
