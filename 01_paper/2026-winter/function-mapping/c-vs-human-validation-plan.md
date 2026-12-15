# 통합 추론(C) vs 원문 사람 판정 — 실험 계획

> 2026-12-15. §6의 1차 매핑(n=3,797)이 적절한지 보려면, 기존 §7(A↔C·카드 승자)이 아니라 **C 결과 vs 원문을 읽은 사람(Cursor) 판정**이 필요하다.
> 판정 정의: [weeding-fulfillment.md](weeding-fulfillment.md). 모집단 분포: [w1-w3-c-mapping-results.md](w1-w3-c-mapping-results.md) §6.
> 더 큰 층화(작업×5관계 ≈145쌍) 설계는 [c-robust-next-plan.md](c-robust-next-plan.md)에 있다. 본 문서는 그 **축소 1차 파일럿**이다.

---

## 1. 질문이 무엇인가

| | 기존 §7 | 이번 실험 |
|---|---|---|
| 비교 | 카드만(A) vs 카드+팩트(C) | **C(Gemma) vs 사람(원문)** |
| 입력 | 카드 | 사람: 청구항·명세서(로컬 fulltext). C 라벨은 가림 |
| 답하는 것 | 두 LLM 절차 중 어느 쪽이 카드와 맞나 | **통합 추론이 현장 기능 정의에 맞는가** |

§6의 Related 비율(W1 27% / W2 2% / W3 3%)이 “기술 공급”으로 읽힐 수 있는지 판단하려면, 특히 **Related·Uncertain·None 각각에서 C가 과대/과소인지**를 원문으로 확인해야 한다.

---

## 2. 왜 작업당 ~20건 + 층화가 필요한가

- W1 Related 1,037 vs W2 73 / W3 105 → **Related만 20건씩** 뽑으면 W1은 과신·W2/W3는 희소층만 보게 된다.
- 단순 무작위 20건/작업이면 W2·W3는 거의 전부 None·Uncertain만 나와 **Related 오류를 거의 못 본다.**
- 따라서 작업당 **약 20쌍**을 목표로 하되, **C 관계 층에서 할당**한다. 총 ≈ **60쌍**(특허–작업).

작업 간 **특허 ID 중복 없음**(한 특허는 한 작업만). 같은 특허를 W1·W3에 두 번 읽지 않는다.

---

## 3. 표본 설계 (1차, 고정 시드)

모집단: 통합 추론 유효 **3,797**건 × 작업별 C 라벨.  
단위: **특허–작업 쌍**. 시드: `20261215` (추출 전 코드에 고정).

### 3.1 작업당 목표 20쌍 — 층 할당

Related = Direct+Substitute+Partial. 희소 층은 **전수 또는 상한까지**.

| 작업 | Direct | Substitute | Partial | Uncertain | None | **합** |
|---|---:|---:|---:|---:|---:|---:|
| **W1** | 4 | 4 | 4 | 4 | 4 | **20** |
| **W2** | 전수(1) | 6 | 6 | 4 | 3 | **20** |
| **W3** | 6 | 전수(≤14→6) | 전수(2) | 4 | 2 | **20** |

W2·W3 조정 규칙:

- 층 모집단 < 할당 → **그 층 전수**, 부족분은 같은 작업의 Related 안(또는 Uncertain)에서 보충. 보충 우선순위: Partial → Substitute → Direct → Uncertain.
- W3 Partial은 모집단 2건뿐 → 전수 2, 남는 2는 Direct에서 채움(위 표의 Direct 6에 포함).

이 배분의 의도:

- **Related 쪽**을 작업당 ~12건 → “많다/적다” 결론의 핵심을 본다.
- **Uncertain·None**을 작업당 ~6–8건 → 과대 Related·누락(Uncertain 속 Direct)을 같이 본다.
- W1은 Related가 크므로 D/S/P를 **균등**에 가깝게 쪼갠다. W2는 Related가 작아 Related 비중을 더 높인다.

### 3.2 추출 절차

1. 작업별로 C 맵에서 층 리스트를 만든다.  
2. 층 내 **무작위** 추출(시드 고정).  
3. 이미 다른 작업 표본에 들어간 Lens ID는 제외하고 다시 뽑는다(비중복).  
4. 산출: `c_vs_human_sample.csv` — lens_id, task, c_relation, stratum_n, draw_prob, fulltext_path.

---

## 4. 사람(Cursor) 판정 프로토콜

검증 **시작 전에** 이 절을 잠근다. C 라벨은 판정표에 넣지 않는다.

| 항목 | 내용 |
|---|---|
| 입력 | 작업 정의(W1/W2/W3) + 원문(독립항·관련 명세). 카드는 **찾기 보조만**, 근거 인용은 원문 |
| 가림 | Gemma C 관계·OAR은 보지 않음. 판정 후 일괄 병합 |
| 기록 | Object / Action / Result / Claim(또는 근거 유무) + 관계 이름 + 원문 인용 1줄 |
| 관계 이름 | Direct / Substitute / Partial / Uncertain / None — `derive_relation`과 동일 정의 |
| Uncertain | 증거 부족. None과 합치지 않음 |
| 산출 | `c_vs_human_judgments.csv` + 짧은 md 로그 |

W별 한 줄 경계(기존 정의와 동일):

- **W1 Direct:** 흙을 긁·파며 뿌리를 자름. 약·열·파쇄·전기 → 대개 Substitute.  
- **W2 Direct:** 흙을 옮겨 잡초를 **묻거나 덮음**. 흙만 풂·잡초만 벰 → None 또는 다른 작업.  
- **W3 Direct:** 포기 사이 위치 + 옆 작물이 남음. 둘 중 하나만이면 Partial/Uncertain.

---

## 5. 비교·집계 (C가 적절한지)

판정이 끝난 뒤에만 C를 붙인다.

1. **작업별 혼동표 (간단):** 행=C, 열=사람. 5×5가 이상적이나, 1차는 통합 3칸으로도 본다 — Related / Uncertain / None.  
2. **지표 (미리 고정):**
   - Related 정밀도: 사람 Related | C=Related  
   - Related 재현율: C Related | 사람=Related (층 가중; 단순 표본 비율은 보조)  
   - Uncertain→Related 비율: C가 유보한 곳에서 사람이 Related인 비율(누락 위험)  
   - None→Related 비율: C가 기각한 곳에서 사람이 Related인 비율  
3. **해석 규칙 (미리 고정):**
   - W1: Related 정밀도가 낮으면 §6의 27%는 **과대** 후보.  
   - W2/W3: Related 정밀도가 낮으면 희소 Related가 **잡음**; 재현율이 낮고 Uncertain→Related가 크면 **과소·유보 과다**.  
   - 작업 간 “W1만 두껍다”는 **사람 Related 추정**이 같은 방향일 때만 §6 메시지로 유지.

1차 60쌍은 **오류 방향 탐색**용이다. 모집단 보정·신뢰구간은 [c-robust-next-plan.md](c-robust-next-plan.md)의 확대 층화로 넘긴다. 1차에서 한 층의 오류가 TOD 순위를 뒤집을 만하면 그 층만 10–15쌍 추가.

---

## 6. §7 문서와의 관계

| 문서 절 | 역할 |
|---|---|
| 결과 md **§7 (현행)** | A↔C·카드 승자. **방법 선정 예비**. C 정확도로 읽지 않음 |
| **본 실험** | C vs 원문 사람. **§6 숫자 해석의 근거** |
| 결과 md 갱신 | 실험 후 §7을 “C 적절성(원문 표본)”으로 바꾸거나, §7을 예비로 두고 §8에 본 결과를 넣음 |

---

## 7. 실행 순서 (체크리스트)

1. 본 계획의 층 할당·시드·비중복 규칙을 확정(수정 있으면 날짜와 함께 위에 기록).  
2. 표본 CSV 추출 → 판정표에서 `c_relation` 열 제거한 버전 생성.  
3. Cursor가 작업별로 원문 판정(목표: 작업당 20, 하루 단위로 W2→W3→W1 순도 가능 — 희소 작업 먼저).  
4. C 병합 → 혼동표·위 지표 → 한 페이지 요약 md.  
5. §6 해석 유지/수정 여부만 결론에 적고, 전수 재추론은 하지 않음.

---

## 8. 기대 산출물

| 파일 | 내용 |
|---|---|
| `c_vs_human_sample.csv` | 60쌍 표본 |
| `c_vs_human_judgments.csv` | 사람 판정 |
| `gemma-vs-frontier-cursor-auto-report.md` | Gemma vs 프론티어(Cursor-Auto) Related 성능·오류 방향·§6 해석 |
