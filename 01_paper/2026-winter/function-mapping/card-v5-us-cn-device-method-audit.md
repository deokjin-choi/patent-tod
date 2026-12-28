# 카드 v5 미국·중국 장치·방법 특허 감사

> 2026-12-27. 같은 카드 프롬프트로 이미 만들어진 특허 카드 10건을, 저장된 Google Patents 원문과 1:1로 대조했다.
> 새 카드 추론은 하지 않았다. 원본 카드와 fulltext는 수정하지 않았다.
> 앞선 중국 카드 5건 감사에서 `means`의 할루시네이션과 `MT_NOISE`가 약 40%였고, 그 원인이 방법 특허와 기계번역 입력인지 보려고 장치·방법, 미국·중국을 나눠 다시 봤다.

## 1. 카드 추출 프롬프트

카드는 `gemma4:31b-it-q4_K_M`, 프롬프트 `v5`다. 원문은 `04_src/fv_harvest_mapping/prompts/v5/card_pass.md`이고, 스키마는 `card_v5.schema.json`이다. 입력은 `patent_text.render_patent(..., max_chars=13000, with_claims=True)`로 만든 영어 본문이다. 독립항만 넣고, 종속항은 넣지 않는다. 13,000자를 넘으면 본문 뒤를 자른다.

이번 감사와 직접 관련된 규칙은 아래와 같다.

```
- `means`: the part that performs the action, at most 8 words. Write "by hand" for a person working without a tool.
- `claim`: the tag of the independent claim that recites this `means` or this action, for example `[C1]`. Write `none` if no independent claim recites it, for example a part of the host machine, a person's action, or an optional part found only in the description.
- Each `evidence` list holds one quote. `loc` is the tag of the claim or paragraph, for example `[C1]` or `[P0023]`. `quote` is a phrase of 5 to 20 words copied word for word from that claim or paragraph. Do not join parts of different sentences, do not add, drop or change words, and do not use "...".
- Every function, problem and effect needs a quote that states it. If no sentence states it, leave the entry out.
- Use only what the text states, not general knowledge.
- The description may end with `[TRUNCATED]`. Code what is given.
```

`means`는 반드시 채우게 되어 있고, 도구 없이 사람이 하면 `"by hand"`라고 쓰라고 한다. 동시에 원문에 없는 내용은 쓰지 말라고 한다. 방법 특허가 동작만 적고 도구를 말하지 않으면 이 두 지시가 충돌한다.

## 2. 검증 프롬프트

아래는 카드와 원문을 대조할 때 쓴 감사 지시다. 처음에는 중국 특허 5건에 적용했고, 이번 10건에도 같은 항목을 적용했다.

```
너는 특허 데이터 품질 감사(Audit) 전문가야.
로컬에 저장된 특허 원문(Google Patents 전문 및 청구항 포함)과 LLM으로 추출한 JSON 특허 카드를 1:1로 대조해서, 추출 카드의 신뢰도를 검증하고 요약 리포트를 작성해 줘.

### 검증 대상 항목 (각 특허의 functions 항목별 전수 검사)
1. 원문 근거 실존 및 위치 정확성 (evidence_check)
   - evidence.quote가 실제 특허 원문에 존재하는가? (단순 번역투 차이는 인정하되, 아예 없는 문장이면 오류)
   - claim 필드에 적힌 번호(예: [C1])와 evidence.loc이 실제 청구항/단락 위치와 일치하는가?
   - 특이 패턴 체크:
     - EXACT_CLAIM: 청구항에 동작과 근거가 모두 실제로 있음
     - SPEC_FALLBACK_CORRECT: 청구항에 없어서 본문에서 가져왔고, claim: "none"으로 정확히 구분함
     - MISATTRIBUTED_CLAIM: 실제 근거는 종속항(예: [C5])이나 명세서 본문에 있는데 claim에 [C1]로 잘못 태깅함
     - HALLUCINATED: 원문 전체 어디에도 없는 내용을 지어냄

2. 수단(means)의 원문 근거 및 적절성 (means_check)
   - means에 적힌 수단이 evidence.quote 안에 직접 명시되어 있는가?
   - quote에 없다면, 실제 원문 전체(종속항·본문 포함)의 다른 곳에 존재하는가?
   - 특이 패턴 체크:
     - SUPPORTED_IN_QUOTE: 인용구 안에 수단이 있음
     - SUPPORTED_ELSEWHERE: 인용구엔 없지만 다른 청구항/본문에 있음 (위치 기록 필수)
     - UNSUPPORTED_HALLUCINATION: 원문 전체 어디에도 없음 (예: "by hand"처럼 임의 추론)
     - MT_NOISE: 기계번역 오역/비문이 그대로 means에 들어감

3. 기능 전개 및 역할 분류 적절성 (role_check)
   - verb → object가 원문의 물리적 동작을 적절히 요약했는가? (오역으로 의미가 왜곡되지 않았는가?)
   - role(main vs auxiliary) 분류가 적절한가? (예: 실시예상 수확량/핵심 효과가 가장 큰 핵심 공정이 auxiliary로 강등되지 않았는가?)

4. 누락 및 절단 영향 (truncation_impact)
   - input_meta.truncated == true일 때, 독립청구항의 핵심 단계나 주요 부품이 functions 또는 components에서 누락되었는가?

### 출력 형식
1. 개별 특허 감사 표
   | 특허ID | 기능ID | 원문근거 판정 | 수단(means) 판정 | 역할(role) 적절성 | 문제 요약 및 실제 원문 위치 |

2. 전체 샘플 종합 신뢰도 요약 (정량 지표 + 패턴)
   - 검사한 총 특허 수 / 총 기능(function) 수
   - 원문근거 판정 비율: EXACT_CLAIM / SPEC_FALLBACK_CORRECT / MISATTRIBUTED_CLAIM / HALLUCINATED 각 건수 및 비율(%)
   - 수단 판정 비율: SUPPORTED_IN_QUOTE / SUPPORTED_ELSEWHERE / UNSUPPORTED_HALLUCINATION / MT_NOISE 각 건수 및 비율(%)
   - 반복 발견된 주요 오류 패턴 Top 3 (예시 특허 ID 포함)
   - 현재 카드를 그대로 분석 파이프라인(클러스터링 등)에 써도 될지에 대한 판정 (그대로 사용 가능 / 후처리 필터링 필요 / 재추출 필요)
```

이번 10건에서는 인용문이 원문 취지는 있으나 글자가 다른 경우를 `인용 비정확`으로 따로 적었다. 수단을 `not_specified`로 둔 경우도 네 가지 수단 판정에 넣지 않고 따로 적었다.

## 3. 표본

완료 카드 중 `status=ok`, 스키마 오류 없음, fulltext에 청구항이 있는 미국·중국 특허만 봤다. 카드 `subject.type`과 독립항·제목 판정이 둘 다 `apparatus`이거나 둘 다 `method`인 경우만 남겼다. `apparatus_and_method`, `system`은 빼었다.

요청은 미국·중국 특허 10건, 장치 5건과 방법 5건이었다. 그래서 미국 5건, 중국 5건으로 나누고, 장치 5건, 방법 5건이 되게 골랐다. 칸별로는 미국 장치 3, 미국 방법 2, 중국 장치 2, 중국 방법 3이다. 시드는 `20261227`이다.

미국 방법 완료 카드는 적고, 제조·지문·기타 특허가 섞여 있었다. 무작위 1건 `US10844528B2`는 방초 시트 제조 방법이어서, 농작업 방법만 남긴 뒤 다시 뽑았다.

| 구분 | 특허 | 묶음 | 제목 | 기능 수 | 절단 | 카드 | 원문 |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- |
| 미국 장치 | US20050262761A1 | pilot | Mobile field scorching apparatus | 5 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/pilot_sample/card_v5/gemma4_31b-it-q4_K_M/US20050262761A1.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/US20050262761A1.json) |
| 미국 장치 | US20130000932A1 | pilot | V-shaped Weed Cutting Garden Tool and Edge Trimmer | 3 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/pilot_sample/card_v5/gemma4_31b-it-q4_K_M/US20130000932A1.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/US20130000932A1.json) |
| 미국 장치 | US20170105329A1 | pilot | Crabgrass & Weed EXtractor Drill Bit | 4 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/pilot_sample/card_v5/gemma4_31b-it-q4_K_M/US20170105329A1.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/US20170105329A1.json) |
| 미국 방법 | US10219449B2 | pilot | System and method for plant dislodgement | 5 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/pilot_sample/card_v5/gemma4_31b-it-q4_K_M/US10219449B2.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/US10219449B2.json) |
| 미국 방법 | US12185655B2 | pilot | Method for micro-ridge mixed-sowing cultivation of dryland crops | 7 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/pilot_sample/card_v5/gemma4_31b-it-q4_K_M/US12185655B2.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/US12185655B2.json) |
| 중국 장치 | CN108124520A | expand | A kind of dual vertical deep ploughing machine | 2 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/expand/card_v5/gemma4_31b-it-q4_K_M/CN108124520A.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/CN108124520A.json) |
| 중국 장치 | CN110800500A | pilot | Vertical planting device for vegetable planting in agricultural greenhouse | 5 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/pilot_sample/card_v5/gemma4_31b-it-q4_K_M/CN110800500A.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/CN110800500A.json) |
| 중국 방법 | CN104472151A | expand | Method for planting honeysuckle | 6 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/expand/card_v5/gemma4_31b-it-q4_K_M/CN104472151A.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/CN104472151A.json) |
| 중국 방법 | CN104996207A | expand | Prevention and control method for pseudo-ginseng thrips | 7 | 예 | [카드](../../../05_data/agri/w1-w3-cpc/expand/card_v5/gemma4_31b-it-q4_K_M/CN104996207A.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/CN104996207A.json) |
| 중국 방법 | CN106576843A | expand | Vine hanging method for greenhouse cultivation of high-yield hispid bottle gourds | 5 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/expand/card_v5/gemma4_31b-it-q4_K_M/CN106576843A.json) | [원문](../../../05_data/agri/w1-w3-cpc/fulltext/CN106576843A.json) |

저장 원문은 Google Patents `/en` 영어다. 중국 특허는 기계번역 영어이고, 일부 본문은 중국어와 영어가 한 덩어리로 붙어 있으며 단락 번호가 없다.

## 4. 개별 특허 감사

| 특허ID | 기능ID | 원문근거 판정 | 수단 판정 | 역할 | 문제 요약 및 실제 원문 위치 |
| :--- | :---: | :--- | :--- | :---: | :--- |
| US20050262761A1 | 1 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `brush bar` |
| US20050262761A1 | 2 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `flame blower` |
| US20050262761A1 | 3 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `water discharge apparatus` |
| US20050262761A1 | 4 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0020]` `tow arm`, `claim: none` |
| US20050262761A1 | 5 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0023]` 유압 지지팔. 종속항 `[C4]`/`[C7]`에도 있음 |
| US20130000932A1 | 1 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 `[P0003]`, `claim`은 `[C1]`. `blade head`는 `[C1]` |
| US20130000932A1 | 2 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 `[P0016]`, `claim`은 `[C13]`. `elongated blade member`는 `[C13]`/`[P0027]` |
| US20130000932A1 | 3 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_ELSEWHERE` | 적절 | `[P0013]` 뿌리 파기. 수단은 같은 단락의 `extension blade attachment` |
| US20170105329A1 | 1 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0014]` 축 회전. `[C1]`은 부품만 적음 |
| US20170105329A1 | 2 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0014]` `prongs`가 구멍을 냄 |
| US20170105329A1 | 3 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_ELSEWHERE` | 적절 | `[P0014]` 잡초 인발. `prongs`는 같은 단락 |
| US20170105329A1 | 4 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_ELSEWHERE` | 느슨 | `[P0014]` 구멍 메우기. 수단 `prongs`는 같은 단락 |
| US10219449B2 | 1 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | `[C1]` 식물 식별. `camera`는 같은 `[C1]` |
| US10219449B2 | 2 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | `[C1]` 접합부 식별. `camera`는 같은 `[C1]` |
| US10219449B2 | 3 | `EXACT_CLAIM` | 수단 미명시 | 적절 | `[C1]` 거리 계산. `means`가 `not_specified` |
| US10219449B2 | 4 | `EXACT_CLAIM` | 수단 미명시 | 적절 | `[C1]` 분사 시간. `means`가 `not_specified` |
| US10219449B2 | 5 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | `[C1]` 분사. 수단 전체 이름은 같은 `[C1]` |
| US12185655B2 | 1 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 느슨 | `[C1]` S1. 수단 `cleaning ditches`는 동작 자체 |
| US12185655B2 | 2 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 느슨 | `[C1]` S2 `smashing` |
| US12185655B2 | 3 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 느슨 | `[C1]` S2 `spreading` |
| US12185655B2 | 4 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 느슨 | `[C1]` S3 `trenching`. 핵심 공정인데 `auxiliary` |
| US12185655B2 | 5 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` S4 `molding` |
| US12185655B2 | 6 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `falling`. 청구항 영어를 그대로 옮김 |
| US12185655B2 | 7 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` 파종 후 관개 |
| CN108124520A | 1 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 번호 없는 본문. 카드 `loc` `[P0013]`은 없음. 커터는 `[C1]` |
| CN108124520A | 2 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 느슨 | `[C1]` 인용 `rotation side To on the contrary`는 기계번역 비문. 수단은 `[C1]`의 변속기·분동 |
| CN110800500A | 1 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 느슨 | `[C1]` 인용은 부품 나열. `planting unit`은 같은 `[C1]` |
| CN110800500A | 2 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 번호 없는 본문. 카드 `loc` `[P0027]`은 없음. `harvesting mechanism`은 본문 |
| CN110800500A | 3 | 인용 비정확 | `SUPPORTED_ELSEWHERE` | 적절 | 원문은 `The soil in the inner cavity of the planting unit is loosened`. 카드 인용에 `将`이 섞임. `strong spring`은 본문 |
| CN110800500A | 4 | 인용 비정확 | `SUPPORTED_ELSEWHERE` | 적절 | 원문은 `the remaining vegetable roots can also be crushed`. 카드 인용은 이를 고쳐 씀 |
| CN110800500A | 5 | 인용 비정확 | `SUPPORTED_ELSEWHERE` | 적절 | 원문은 `placed directly on the storage hood. Inside, it mainly enters`. 카드가 두 문장을 붙임. `material storage cover`는 도면 설명 |
| CN104472151A | 1 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 이식. `by hand`는 원문 전체에 없음 |
| CN104472151A | 2 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 시비. `by hand` 없음 |
| CN104472151A | 3 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 제초. 인용 `weeds are with seeing with removing`는 기계번역. `by hand` 없음 |
| CN104472151A | 4 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 전정. `by hand` 없음 |
| CN104472151A | 5 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 적심. 인용 `spray bar`는 기계번역. `by hand` 없음 |
| CN104472151A | 6 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | `[C1]` 인용은 약제 일부만 적음. `biologic product and chemical pesticide`는 같은 `[C1]` |
| CN104996207A | 1 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | 인용은 `[P0030]`, `claim`은 `[C1]`. `[C1]`에도 미생물 비료 단계가 있음 |
| CN104996207A | 2 | `EXACT_CLAIM` | `MT_NOISE` | 적절 | `[C1]` 수단 `field of draining`은 `排水良好`의 기계번역 |
| CN104996207A | 3 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `Imidacloprid soluble concentrates` |
| CN104996207A | 4 | `EXACT_CLAIM` | `MT_NOISE` | 적절 | `[C1]` `plant extractss`는 청구항 오탈자를 그대로 옮김 |
| CN104996207A | 5 | `EXACT_CLAIM` | `MT_NOISE` | 적절 | `[C1]` `hunt stinkbug predation`은 천적 이름의 기계번역 |
| CN104996207A | 6 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 제초. `by hand` 없음 |
| CN104996207A | 7 | `EXACT_CLAIM` | `MT_NOISE` | 적절 | `[C1]` `deltamethrin milk oil`은 `乳油`의 기계번역 |
| CN106576843A | 1 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `growth inhibitor` |
| CN106576843A | 2 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | `[C1]` 유인. `horizontal nylon rope`는 같은 `[C1]` |
| CN106576843A | 3 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `horizontal nylon rope`에 묶음 |
| CN106576843A | 4 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 느슨 | `[C1]` `every 2 leaf stays 1 melon`은 적과. `by hand` 없음 |
| CN106576843A | 5 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 관비. 인용 `pour Fill`은 기계번역. `by hand` 없음 |

## 5. 절단 영향

독립항은 입력에 남아 있는 경우가 많다. 빠진 단계는 절단보다 카드가 `[C1]`을 다 옮기지 않은 쪽에 가깝다.

- `US12185655B2`: `[C1]`의 수확, 정지, 파종이 기능에서 빠짐. 입력에는 `[C1]`이 있음.
- `CN104472151A`: `[C1]`의 정형·선반 설치가 빠짐. 입력에는 `[C1]`이 있음.
- `CN104996207A`: `[C1]`의 윤작, 균형 시비, 거미·개구리 포식이 빠짐. 기능 상한 8개 중 7개를 씀.
- `CN108124520A`, `CN110800500A`: 본문 단락 번호가 없어 카드가 `[P0013]`, `[P0027]`, `[P0028]`을 붙임. 실제 원문에는 그 번호가 없음.
- `US10219449B2`: `[C16]` 이후가 잘렸지만, 기능 5개는 모두 `[C1]`에서 나옴.

## 6. 종합

검사한 특허는 10건, 기능은 49개다.

### 원문근거

| 판정 | 건수 | 비율 |
| :--- | ---: | ---: |
| `EXACT_CLAIM` | 34 | 69.4% |
| `SPEC_FALLBACK_CORRECT` | 8 | 16.3% |
| `MISATTRIBUTED_CLAIM` | 4 | 8.2% |
| `HALLUCINATED` | 0 | 0% |
| 인용 비정확 | 3 | 6.1% |

인용 비정확 3건은 `CN110800500A` 기능 3–5다. 동작 자체는 본문에 있으나, 카드 인용이 원문과 글자 그대로 같지 않다.

### 수단

| 판정 | 건수 | 비율 |
| :--- | ---: | ---: |
| `SUPPORTED_IN_QUOTE` | 18 | 36.7% |
| `SUPPORTED_ELSEWHERE` | 17 | 34.7% |
| `UNSUPPORTED_HALLUCINATION` | 8 | 16.3% |
| `MT_NOISE` | 4 | 8.2% |
| 수단 미명시 `not_specified` | 2 | 4.1% |

할루시네이션과 `MT_NOISE`를 합하면 12/49, 24.5%다. 8건은 모두 `by hand`이고, 4건은 중국 기계번역 문구다.

| 묶음 | 기능 수 | `by hand` 할루시네이션 | `MT_NOISE` | 합 |
| :--- | ---: | ---: | ---: | ---: |
| 미국 장치 | 12 | 0 | 0 | 0% |
| 미국 방법 | 12 | 0 | 0 | 0% |
| 중국 장치 | 7 | 0 | 0 | 0% |
| 중국 방법 | 18 | 8 | 4 | 66.7% |
| 미국 전체 | 24 | 0 | 0 | 0% |
| 중국 전체 | 25 | 8 | 4 | 48.0% |
| 장치 전체 | 19 | 0 | 0 | 0% |
| 방법 전체 | 30 | 8 | 4 | 40.0% |

같은 프롬프트인데도 `by hand`는 중국 방법 특허에서만 나왔다. 미국 방법 `US10219449B2`는 수단이 없으면 `not_specified`를 썼고, `US12185655B2`는 청구항의 동작어를 수단으로 옮겼다. 중국 장치 카드의 `means`는 부품 이름이 원문에 있었다. 다만 중국 장치 인용은 기계번역 비문과 단락 번호 오류가 있다.

역할이 느슨하거나 어긋난 기능은 8/49다. `US12185655B2`의 핵심 정지 작업을 `auxiliary`로 둔 경우, `CN106576843A` 기능 4의 적과를 `remove melon`으로 요약한 경우가 여기에 들어간다.

### 반복 패턴

1. 중국 방법 특허에서 도구가 없으면 `by hand`를 채움. 예: `CN104472151A` 기능 1–5, `CN106576843A` 기능 4–5.
2. 중국 기계번역 문구를 `means`에 그대로 복사함. 예: `CN104996207A`의 `field of draining`, `plant extractss`, `hunt stinkbug predation`, `deltamethrin milk oil`.
3. 인용 위치와 청구항 번호가 어긋나거나, 번호 없는 중국 본문에 가짜 `[P]`를 붙임. 예: `US20130000932A1`, `CN108124520A`, `CN110800500A`.

### 파이프라인 판정

**후처리 필터링 필요.**

인용문이 원문에 글자 그대로 있는 기능만 클러스터링에 쓰는 편이 안전하다. `means`는 미국 장치 카드에서는 쓸 수 있으나, 중국 방법 카드의 `by hand`와 기계번역 수단은 그대로 쓰면 안 된다.

앞선 중국 카드 5건, 기능 26개의 `means` 할루시네이션+`MT_NOISE` 42.3%는 그 표본이 방법 특허 4건, 장치 특허 1건이었기 때문에 크게 나온 값이다. 이번 10건에서는 같은 오류가 중국 방법 18개 기능의 66.7%에 모였고, 미국 장치·방법과 중국 장치에서는 0건이었다.

## 7. 사용 결론과 필터

중국 특허 전체를 한 번에 버리기보다, 관할·발명 유형·카드 칸을 나눠 쓴다.

### 7.1 무엇이 막히는가

1. **중국 방법 특허의 `means`는 바로 쓰기 어렵다.** 이번 10건의 `by hand` 8건과 `MT_NOISE` 4건은 모두 중국 방법 기능 18개에서 나왔다. 방법 특허라는 이유만으로 막히지는 않는다. 미국 방법 12개 기능에서는 두 오류가 0건이었다.
2. **중국 특허의 기계번역은 장치·방법 모두에 있다.** 저장 원문이 Google Patents 영어 번역이라서 `rotation side To on the contrary`, `field of draining`, 중영 혼합 본문처럼 문장이 깨진다. 사람이 읽고 의미를 판단하는 용도로는 중국 장치·방법 모두 후처리가 필요하다.
3. **중국 장치 특허의 `means`는 이번 표본에서 부품 이름이 원문 번역문에 있었다.** 기계번역이 어색해도, 장치 카드의 수단 칸은 방법 카드와 같이 무너지지 않았다.
4. **인용문은 번역 품질과 별개로 대조할 수 있다.** 앞선 중국 5건의 원문근거 `EXACT_CLAIM`은 84.6%였다. 현재 군집화가 카드 `evidence.quote`를 쓴다면, 저장된 영어와 글자가 같은 인용만 남기는 필터가 가능하다.

| 쓰임 | 바로 쓸 수 있는 범위 | 후처리가 필요한 범위 |
| :--- | :--- | :--- |
| `means` | 미국 장치·방법, 중국 장치 | 중국 방법의 `by hand`와 기계번역 수단 |
| `evidence.quote` | 원문과 글자가 같은 인용 | 중국 본문처럼 단락 번호가 없거나, 인용을 고쳐 쓴 경우 |
| 사람이 읽는 의미 | 미국 원문 | 중국 기계번역 영어 전반 |

### 7.2 필터

분석에 넣기 전에 아래 순서로 거른다.

1. **관할과 발명 유형을 나눈다.** 카드 `subject.type`이 `method`이고 특허번호가 `CN`으로 시작하면 방법 칸으로 보낸다. `apparatus`이면 장치 칸으로 보낸다. `apparatus_and_method`와 `system`은 이번 표본 밖이므로 따로 본다.
2. **인용 필터.** `evidence.quote`가 저장된 fulltext의 청구항 또는 본문에 글자 그대로 있는 기능만 군집화에 넣는다. 중국 본문에 `[P0001]` 번호가 없으면 카드 `loc`를 믿지 않고, 인용 문장으로 다시 찾는다. 인용을 고치거나 두 문장을 붙인 기능은 뺀다.
3. **중국 방법 `means` 필터.** `means`가 `by hand`이면, 원문 번역문에 `by hand`, `manually`, `manual`이 실제로 있을 때만 남긴다. 원문에 그 말이 없으면 수단 값을 비우거나 `not_specified`로 보고, 군집 입력에는 넣지 않는다.
4. **기계번역 `means` 필터.** 중국 방법 카드에서 `means`가 인용문 또는 청구항의 깨진 영어를 그대로 옮긴 경우, 그 수단 문자열은 구현 수단 통계에 넣지 않는다. 예: `field of draining`, `plant extractss`, `hunt stinkbug predation`, `deltamethrin milk oil`.
5. **중국 장치 `means`.** 수단 문자열이 저장된 청구항 또는 본문에 있으면 유지한다. 인용 안에 없어도 다른 청구항·본문에 있으면 `SUPPORTED_ELSEWHERE`로 보고 위치만 기록한다.
6. **의미 해석.** 중국 특허를 사람이 읽거나 효과를 판단할 때는 저장 영어만으로 확정하지 않는다. 필요하면 중국어 원문 또는 다시 받은 번역을 본다. 미국 특허는 저장 영어를 기준으로 본다.

이 필터를 거친 뒤에도 중국 방법 카드의 `means`는 구현 수단의 대표값으로 쓰지 않는다. 군집의 중심은 인용문에서 뽑은 동작 구절로 두고, 수단은 원문에 이름이 있는 경우만 보조로 붙인다.
