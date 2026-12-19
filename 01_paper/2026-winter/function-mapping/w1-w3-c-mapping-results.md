# W1–W3 기능 매핑 결과 (1차 종합)

> 2026-12-15. 연구 결과 정리. 43,808 전수 추론이 아니다.
> 본 매핑 절차: **특허카드 생성 → 팩트 추출 → 통합 추론**(카드와 팩트를 함께 읽고 대상·행위·결과·청구를 채운 뒤 관계 이름 부여).
> 기능 정의: [weeding-fulfillment.md](weeding-fulfillment.md). 원 검색: [weeding-w1w2w3-search.md](weeding-w1w2w3-search.md). CPC 공급 지도: [w1-w3-cpc-supply-map.md](w1-w3-cpc-supply-map.md).
> 세 절차 비교: [mapping-methods.png](mapping-methods.png). Gemma vs 프론티어: [c-vs-human/gemma-vs-frontier-cursor-auto-report.md](c-vs-human/gemma-vs-frontier-cursor-auto-report.md). W2 연구자 검토: [c-vs-human/w2-human-error-analysis.md](c-vs-human/w2-human-error-analysis.md).

---

## 1. 원 코퍼스 43,808건

**출처:** Lens · **단위:** simple family(Grouped by Simple Families) · **패밀리당 대표 문헌 1건**  
**기간:** 최우선일 `2004-01-01` ~ `2026-11-23`  
**파일:** `05_data/agri/w1-w3-cpc.csv` (화면 44,108 → 받은 파일 **43,808행**)

검색은 CPC 분류 문 안에서, **세부 CPC이거나** 제목·초록·청구항의 **제초·두둑·포기사이 키워드**인 문헌이다. 손·보행형 단어는 넣지 않았다. 식 기록: [`05_data/agri/w1-w3-cpc.txt`](../../../05_data/agri/w1-w3-cpc.txt) · [weeding-w1w2w3-search.md](weeding-w1w2w3-search.md) 3절.

### Lens에 넣은 CPC 검색 식 (그대로)

```
earliest_priority_claim_date:[2004-01-01 TO 2026-11-23] AND class_cpc.symbol:(A01* OR G05B* OR G05D* OR G06K* OR G06N* OR G06T* OR G06V* OR B23K* OR B25J* OR B64C* OR B64U* OR H04W*) AND (class_cpc.symbol:A01B39* OR class_cpc.symbol:A01M21* OR class_cpc.symbol:A01B1\/16* OR class_cpc.symbol:A01B1\/06* OR class_cpc.symbol:A01B13\/02* OR title:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding") OR abstract:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding") OR claim:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding"))
```

Lens가 읽은 구조는 **분류 문 AND (세부 CPC OR 제목 OR 초록 OR 청구항)** 이다.

---

## 2. W1·W2·W3 기능 정의

판정 질문: 특허에 적힌 기술적 기능이, 현장 작업을 **직접 수행하거나 다른 원리로 대체**할 수 있는가. (단순 “관련 여부”가 아님)

| 작업 | 대상 | 행위 | 결과 |
|---|---|---|---|
| **W1** 표면 제초 | 두둑 표면의 잡초 | 흙을 긁고 뿌리를 절단 | 잡초 생육 억제 |
| **W2** Banking | 깎인 두둑 위의 작은 잡초, 노출된 뿌리, 고랑의 흙과 분해 유기물 | 흙을 두둑 위와 옆으로 이동 | 작은 잡초 피복, 뿌리 복토, 유기물 환원 |
| **W3** 포기 사이 제초 | 작물 사이의 잔존 잡초 | 선택적으로 제거 | 작물 손상 없는 제초 |

관계 이름: Direct / Substitute / Partial / Uncertain / None. Related = Direct+Substitute+Partial.  
경지·동력·손도구는 이 판정에 넣지 않는다.

W2 현장 프로세스: [weeding_operations.md](../social-needs/weeding_operations.md) 「W2의 프로세스와 효과」. 아래 1차 매핑의 W2 Related는 세 효과를 나누지 않고 잡초 매몰을 결과로 본 수치다.

---

## 3. 매핑 절차 세 가지와, 통합 추론을 고른 이유

세 절차의 흐름은 아래 그림과 같다. ([mapping-methods.png](mapping-methods.png))

![특허 기능 매핑 세 절차: A 카드만 LLM 판단, B 팩트+규칙, C 카드+팩트 통합 추론](mapping-methods.png)

| 이름(그림) | 한눈에 보는 흐름 | 칸(대상·행위·결과·청구)을 채우는 주체 |
|---|---|---|
| **A** LLM Only (기존) | 특허카드 → LLM 종합 판단 → Relation | 카드만 보고 LLM이 한 번에 채움 |
| **B** LLM Fact + Rule (실험) | 특허카드 → LLM 팩트 추출 → Python 규칙 → Relation | 확인된 팩트만 규칙으로 칸에 넣음 |
| **C** LLM Fact + LLM Reasoning (**채택**) | 특허카드 → LLM 팩트 추출 → **카드+팩트 통합 추론**(O-A-R-C) → Relation | 카드 맥락과 팩트를 함께 읽고 LLM이 채움 |

세 절차 모두 마지막 Relation 이름은 같은 규칙(`derive_relation`, 128조합)이 붙인다. 차이는 **그 앞 칸을 누가 채우느냐**다.

### 왜 통합 추론(채택 절차)인가

1. **A(카드만):** 맥락 판단은 가능하나, 작업별 yes/no 근거가 팩트로 분리되지 않아 추적·재사용이 약하다.  
2. **B(팩트 + 규칙):** 팩트 자체는 잘 뽑히지만, 미리 정한 규칙으로 대상·행위·결과를 **조합·함의**하기 어렵다. 근거가 조금만 비어도 칸이 비고, 빈 칸은 대부분 Uncertain이 된다. (공통 3,328건에서 A→B로 가면 판단 가능률이 W1 −52.3%p, W2 −84.7%p 등으로 크게 떨어짐. [transition-abc/report.md](transition-abc/report.md))  
   즉 **팩트 추출은 되고, 규칙만으로는 기능 수행 관계가 잘 표현되지 않는다.**  
3. **통합 추론(채택):** 팩트의 인용 근거는 유지하면서, 개별 팩트를 체크리스트로 기계 조합하지 않고 **카드 전체 맥락과 함께** 대상·행위·결과·청구를 판단한다. TF-IDF·CPC보다 기능 정보를 세밀히 적을 수 있다는 점이 선택 근거다. (설계안 `llm_patent_mapping_robust.docx` · [c-robust-next-plan.md](c-robust-next-plan.md). 승률을 정확도로 읽지는 않는다.)

이후 절의 “매핑”·“유효 n건”은 모두 **특허카드 생성 → 팩트 추출 → 통합 추론** 결과다.

---

## 4. 작업별 CPC 공급 지도 (코퍼스 43,808 기준)

CPC 기술 정의로 묶은 **후보 자리**다. 통합 추론 결과가 아니다. W1·W3는 겹치는 코드가 많다.  
**굵게·★**는 이전 CPC 정의·공급 지도 초안에서 **현장 작업에 더 가깝다고 본 핵심 코드**다 ([w1-w3-cpc-supply-map.md](w1-w3-cpc-supply-map.md), [w1-w3-cpc-a01b-a01m.md](w1-w3-cpc-a01b-a01m.md)). (GitHub 표에서 밑줄 `<u>`가 안 보여 ★·굵게로 표기.)

### W1. 표토 긁기·잡초 뿌리 절단

| 기술 영역 | CPC | 기술 내용 | 건수 |
|---|---|---|---:|
| 기계 제초 | **★ `A01B39/18`** | 작물 사이 기계 제초 | 1,451 |
| 기계 제초 | **★ `A01M21/02`** | 기계적 잡초 제거 | 1,060 |
| 수동 제초 | **★ `A01B1/16*`** | 잡초 제거용 손도구 | 369 |
| 수동 제초 | **★ `A01B1/06*`** | 괭이·손중경 도구 | 312 |
| 토양 작업 | `A01B39/08*` | 회전식 토양 작업 | 533 |
| 토양 작업 | `A01B39/02` | 비회전식 토양 작업 | 183 |
| 토양 작업 | `A01B33/028` | 보행형 회전 경운 | 46 |
| 전기적 제초 | `A01M21/046` | 전기 제초 | 304 |
| 열 제초 | `A01M15` | 화염 방사 | 67 |
| 화학적 제초 | `A01M21/043` | 약제 제초 | 1,197 |
| 복합 작업 | `A01B49/04` | 토양 작업과 기타 작업의 결합 | 1,024 |
| 화학적 제초 | `A01P13` | 제초 활성 물질 | 1,782 |

합집합(표 코드 하나라도): **5,457** family.  
핵심 CPC 선정이유: 정의상 표면을 긁고 자르는 도구·기계 자리(`A01B1/06*`, `A01B1/16*`, `A01B39/18`, `A01M21/02`)가 W1(흙 긁기·뿌리 절단)에 가장 가깝다. 약제·열·전기·복합·방법 특허는 대체·인접 후보로 넓힌 칸이다.

### W2. 고랑 흙 이동·잡초 매몰·두둑 보강

| 기술 영역 | CPC | 기술 내용 | 건수 |
|---|---|---|---:|
| 두둑 형성 | **★ `A01B13/02*`** | 두둑 형성 및 작업 | 453 |
| 두둑 관리 | **★ `A01B39/14`** | 작물 생육 중 두둑·고랑 작업 | 139 |
| 회전 토양 작업 | `A01B39/08*` | 회전식 토양 작업 | 533 |
| 비회전 토양 작업 | `A01B39/02` | 비회전식 토양 작업 | 183 |
| 수동 토양 작업 | `A01B1/06*` | 괭이·손중경 도구 | 312 |
| 견인형 토양 작업 | `A01B39/04` | 축력·트랙터 견인 작업 | 51 |
| 자주식 토양 작업 | `A01B39/06` | 자주식 토양 작업 | 34 |
| 회전 토양 작업 | `A01B33/028` | 보행형 회전 경운 | 46 |
| 복합 작업 | `A01B49/04` | 토양 작업과 기타 작업의 결합 | 1,024 |
| 재배 방법 | `A01B79/02` | 시비·파종 등과 결합한 토양 작업 | 2,531 |

합집합: **4,990** family.  
핵심 CPC 선정이유: 정의상 두둑을 만들고 생육 중 두둑·고랑을 다루는 자리(`A01B13/02*`, `A01B39/14`)가 W2(고랑 흙→두둑·매몰)에 가장 가깝다. `A01B79/02` 등은 건수는 크지만 방법·복합 특허가 많아 핵심으로 두지 않았다. (이후 기능 매핑에서는 이 핵심 CPC만으로는 Related가 거의 안 나왔다.)

### W3. 작물 포기 사이 선택 제초

| 기술 영역 | CPC | 기술 내용 | 건수 |
|---|---|---|---:|
| 기계 제초 | **★ `A01B39/18`** | 작물 사이 기계 제초 | 1,451 |
| 기계 제초 | **★ `A01M21/02`** | 기계적 잡초 제거 | 1,060 |
| 작물 보호 | **★ `A01B39/26`** | 작물 보호용 펜더 | 128 |
| 보호 살포 | **★ `A01M7/0064`** | 보호 덮개를 이용한 살포 | 40 |
| 수동 제초 | `A01B1/16*` | 잡초 제거용 손도구 | 369 |
| 수동 제초 | `A01B1/06*` | 괭이·손중경 도구 | 312 |
| 정밀 살포 | `A01M7/0089` | 살포량 조절 및 제어 | 566 |
| 조향·유도 | `A01B69` | 농기계 조향 및 유도 | 380 |
| 정밀농업 | `A01B79/005` | 정밀농업 방법 | 309 |
| 전기적 제초 | `A01M21/046` | 전기 제초 | 304 |
| 화학적 제초 | `A01M21/043` | 약제 제초 | 1,197 |
| 영상 인식 | `G06V` | 작물·잡초 인식 관련 후보 | 2,525 |
| 화학적 제초 | `A01P13` | 제초 활성 물질 | 1,782 |

합집합: **7,118** family.  
핵심 CPC 선정이유: 정의상 작물 옆·사이를 다루거나 작물을 가리는 자리(`A01B39/18`, `A01M21/02`, `A01B39/26`, `A01M7/0064`)가 W3(포기 사이 선택 제초)에 가장 가깝다. `G06V`·정밀·조향은 선택 제초 후보로 넓힌 칸이나, 인식·방법만으로는 포기 사이 수행을 말하지 않아 핵심에서 뺐다. W1과 공유 코드(`A01B39/18` 등)는 CPC만으로 W1/W3를 가르지 못한다.

---

## 5. 1차 매핑 집합(유효 3,797)의 CPC 보유 건수

파일럿 + W2 보완에서 통합 추론이 나온 **3,797건**이 각 CPC를 가진 건수다. (한 특허가 여러 CPC를 가질 수 있음)

| 기술 영역 | CPC | 기술 내용 | 건수 |
|---|---|---|---:|
| 기계 제초 | `A01B39/18` | 작물 사이 기계 제초 | 531 |
| 기계 제초 | `A01M21/02` | 기계적 잡초 제거 | 426 |
| 두둑 형성 | `A01B13/02*` | 두둑 형성 및 작업 | 424 |
| 토양 작업 | `A01B39/08*` | 회전식 토양 작업 | 312 |
| 복합 작업 | `A01B49/04` | 토양 작업과 기타 작업의 결합 | 303 |
| 화학적 제초 | `A01M21/043` | 약제 제초 | 278 |
| 재배 방법 | `A01B79/02` | 시비·파종 등과 결합한 토양 작업 | 262 |
| 수동 제초 | `A01B1/16*` | 잡초 제거용 손도구 | 237 |
| 수동 제초 | `A01B1/06*` | 괭이·손중경 도구 | 213 |
| 영상 인식 | `G06V` | 작물·잡초 인식 관련 후보 | 209 |
| 전기적 제초 | `A01M21/046` | 전기 제초 | 166 |
| 토양 작업 | `A01B39/02` | 비회전식 토양 작업 | 127 |
| 두둑 관리 | `A01B39/14` | 작물 생육 중 두둑·고랑 작업 | 127 |
| 정밀 살포 | `A01M7/0089` | 살포량 조절 및 제어 | 101 |
| 조향·유도 | `A01B69` | 농기계 조향 및 유도 | 87 |
| 정밀농업 | `A01B79/005` | 정밀농업 방법 | 79 |
| 작물 보호 | `A01B39/26` | 작물 보호용 펜더 | 76 |
| 화학적 제초 | `A01P13` | 제초 활성 물질 | 64 |
| 열 제초 | `A01M15` | 화염 방사 | 38 |
| 토양 작업 | `A01B33/028` | 보행형 회전 경운 | 33 |
| 견인형 토양 작업 | `A01B39/04` | 축력·트랙터 견인 작업 | 30 |
| 자주식 토양 작업 | `A01B39/06` | 자주식 토양 작업 | 23 |
| 보호 살포 | `A01M7/0064` | 보호 덮개를 이용한 살포 | 10 |

> **W2 보완.** 파일럿에서 W2 CPC(`A01B13/02*` 등)는 두둑·토양 작업이 많았으나 기능 W2 Related는 40/2,953에 그쳐, 원 코퍼스 43,808을 CPC·키워드로 다시 골라 **846건**을 같은 절차(카드→팩트→통합 추론)로 추가했다. ([w2-cpc-vs-llm-note.md](w2-cpc-vs-llm-note.md), [w2-enrichment-sample.md](w2-enrichment-sample.md))

---

## 6. 최종 매핑 결과 (통합 추론, 1차)

n = **3,797** (유효 통합 추론)

| 작업 | Direct | Substitute | Partial | Uncertain | None | **Related** | Related % |
|---|---:|---:|---:|---:|---:|---:|---:|
| **W1** | 56 | 295 | 686 | 1,311 | 1,449 | **1,037** | 27.3% |
| **W2** | 1 | 22 | 50 | 924 | 2,800 | **73** | 1.9% |
| **W3** | 89 | 14 | 2 | 1,646 | 2,046 | **105** | 2.8% |

- **W1:** Related가 가장 두껍다. 기계 제초·손도구·전기·열 층에서 많이 나옴.  
- **W2:** Related **1.9%**. 실질 공급은 두둑 CPC보다 **기계 제초 + 매몰·북주기·잡초 언어** 쪽. 특허별 방식·동력은 [w2-related-by-mechanism.md](w2-related-by-mechanism.md).  
- **W3:** Direct는 W1보다 많으나(89) Partial은 거의 없고 Uncertain이 크다(1,646).

모델: `gemma4:31b-it-q4_K_M`, 온도 0.

---

## 7. Gemma 통합추론 vs 프론티어 모델 (Related 성능)

§6의 Related를 **확정 공급량**이 아니라 **기술공급 후보**로 읽을지를 보기 위해, 3,797에서 작업당 20쌍(총 60, 비중복, 시드 `20261215`)을 층화 추출했다. Gemma 통합추론을 평가 대상으로, 프론티어 모델(Cursor - Auto)의 **가림 원문 판정**을 참조 기준으로 둔다. Related = Direct+Substitute+Partial (이진 평가에서 Uncertain·None은 Non-Related).  
상세: [c-vs-human/gemma-vs-frontier-cursor-auto-report.md](c-vs-human/gemma-vs-frontier-cursor-auto-report.md) · 계획: [c-vs-human-validation-plan.md](c-vs-human-validation-plan.md).

| 작업 | Precision | Recall | F1 | 요지 |
|---|---:|---:|---:|---|
| **W1** | 83.3% | 83.3% | 83.3% | 과대·누락이 균형. Related 식별 안정 |
| **W2** | **46.2%** | **100%** | 63.2% | 과대(FP) 뚜렷. 다만 프론티어 Related는 전부 Gemma도 Related |
| **W3** | 78.6% | 84.6% | 81.5% | Related 식별 양호. Uncertain에 잠재 Related 가능 |
| **전체** | **69.2%** | **87.1%** | **77.1%** | 정밀도보다 재현율 높음 (넓게 포착) |

- 본 연구는 분류 최적화보다 **관련 기술 식별·기술공급·TOD**가 목적이다. 조기 배제보다 후보를 넓게 남기는 편이 유리하다.  
- **W2:** Gemma는 프론티어 대비 Related를 과대하는 경향이 있으나 Recall 100%로 **관련·요소기술을 놓치지 않는다.** 확정 공급량으로 읽으면 안 되지만, **기술기회 후보군 발굴에는 더 적합**할 수 있다 (§8).  
- None→Related는 0건. Uncertain은 None과 합치지 않는다.  
- 60쌍 표본 기준(micro-average). 모집단 성능·공급 비율의 직접 추정은 아님.  
- (참고) 방법 선정용 A↔C 카드 비교: [transition-abc/report.md](transition-abc/report.md).

---

## 8. W2 판정 차이 종합 (Gemma · Cursor-Auto · 연구자)

W2 통합 불일치 11건을 연구자가 원문으로 다시 읽었다. ▲ = W2 **구성 기능**(두둑·토양 이동 또는 잡초 매몰) 중 하나라도 실질 관련. X = 핵심 구성 관련 미확인. ▲는 작업 전체 수행을 뜻하지 않는다.  
전문: [c-vs-human/w2-human-error-analysis.md](c-vs-human/w2-human-error-analysis.md).

### 8.1 사례표

| Sample | 특허 | Gemma | Cursor-Auto | 연구자 | 원문 요지 |
|---|---|---|---|---|---|
| S025 | CN105874931A | Partial | None | X | 잡초를 지표면에 배출 |
| S026 | CN107182995A | Partial | None | X | 잡초를 지표면에 배출 |
| S027 | CN107318405A | Partial | None | ▲ | 잡초를 토양에 매몰 |
| S028 | CN108496420A | Partial | None | X | 제초·송토 있으나 잡초 매몰 미확인 |
| S029 | CN110214660A | Partial | None | ▲ | 잡초를 토양에 매몰 |
| S030 | CN120694013A | Partial | None | X | 씨앗·호스 매설, 잡초는 수납통 수집 |
| S034 | CN112470563A | Substitute | None | ▲ | 잡초를 토양에 매몰 |
| S037 | CN105960845A | Uncertain | None | ▲ | 잡초를 토양에 매몰 |
| S038 | CN106961846A | Uncertain | None | ▲ | 두둑 형성, 매몰 미확인 |
| S039 | CN110024514A | Uncertain | None | ▲ | 두둑 형성, 매몰 미확인 |
| S040 | CN119183696A | Uncertain | None | ▲ | 두둑 형성, 매몰 미확인 |

### 8.2 집계

| Gemma 판정 | 건수 | ▲ | X | ▲ 비율 |
|---|---:|---:|---:|---:|
| Partial | 6 | 2 | 4 | 33.3% |
| Substitute | 1 | 1 | 0 | 100% |
| Uncertain | 4 | 4 | 0 | 100% |
| **합** | **11** | **7** | **4** | **63.6%** |

| 기술적 특징 | Partial | Substitute | Uncertain | 합 |
|---|---:|---:|---:|---:|
| 잡초 매몰 확인 | 2 | 1 | 1 | 4 |
| 두둑만 확인(매몰 미확인) | 0 | 0 | 3 | 3 |
| 핵심 구성 관련 미확인 | 4 | 0 | 0 | 4 |
| **합** | **6** | **1** | **4** | **11** |

### 8.3 왜 다른가 · 무슨 의미인가 · 어떻게 쓸까

**왜.** Cursor-Auto는 11건을 모두 None으로 두어, **두둑+매몰이 한 작업으로 완결**되는지에 가깝게 판정한 것으로 보인다. Gemma는 Related(또는 Uncertain)로 넓게 잡고, 그중 일부는 매몰·두둑 **요소기능**만 있어도 걸린다. 연구자 원문에서는 11건 중 7건이 ▲(구성 관련), 4건만 X(배출·수집·무관한 매설 등)였다. 교차검증의 FP 일부는 단순 오분류가 아니라 **완결성 vs 구성 기능** 기준 차이일 수 있다.

**의미.** W2는 복합 작업이라 “전체 수행 기술”과 “재조합 가능한 요소기술”이 갈린다. TOD에서는 둘 다 후보가 될 수 있다. Gemma의 과대(Precision↓)는 확정 공급량을 부풀리지만, **기회를 조기에 깎지 않는** 쪽이다.

**활용.**

- §6 W2 Related(73건, 1.9%)는 **확정 공급량이 아니라 후보군**.  
- Cursor-Auto식 엄격 None은 완결형 수행 기술을 좁힐 때 참고.  
- 연구자 ▲ 사례처럼 Partial·Uncertain 안의 **매몰·두둑 요소**는 CREATE 입력·재조합 후보로 따로 둘 수 있다.  
- Uncertain ≠ None. 정량 Precision/Recall(§7)은 재산출하지 않고 유지.
