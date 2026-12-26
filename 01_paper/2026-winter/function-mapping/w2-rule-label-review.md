# W2 규칙 라벨: 현재 로직, 기술분석 관행, 농업 용어원

> 2026-12-24. 대상은 1차 W2 Related 73건, 방법 C W2 `evidence.quote` 97개다.
> 이 문서는 현재 규칙 라벨이 어떻게 만들어졌는지, 기술분석에서 사전·라벨을 보통 어떻게 만드는지, 특허 인용 밖에서 W2 관련 용어를 어디서 가져올 수 있는지를 정리한다.
> 사전을 다시 만들거나 73건을 다시 매칭하지는 않았다.
> 현재 결과: [w2-related-action-rule-sao.md](w2-related-action-rule-sao.md)
> 사전 구축 계획: [w2-rule-lexicon-tfsc-plan.md](w2-rule-lexicon-tfsc-plan.md)

이후 기본 순서는 이렇게 둔다.

1. 규칙 라벨로 전체 분포를 본다.
2. 분포에서 더 읽어야 하는 칸만 Gemma 등 LLM으로 상세를 본다.

## 1. 현재 규칙 라벨이 만들어진 방식

현재 사전은 `04_src/weeding_card/w2_action_lexicon.json` (version `2026-12-24-v1`)이다. 실행 코드는 `04_src/weeding_card/run_w2_action_rule_sao.py`다.

### 1.1 입력과 단위

| 항목 | 현재 값 |
|---|---|
| 입력 | 방법 C W2 `evidence.loc`, `evidence.quote` |
| 쓰지 않는 칸 | `reason`, 카드 본문, 팩트, Gemma/Mistral 동작 구절 |
| 매칭 단위 | 인용 1개 |
| 특허 단위 | 그 특허의 모든 인용 라벨을 합친 값 |
| 라벨 수 | 한 인용·한 특허에 여러 개 가능 |
| `W2_relation` | 교차표에만 사용. 라벨을 붙일 때는 보지 않음 |

### 1.2 범주를 정한 순서

범주 8개는 W2 정의나 AGROVOC에서 먼저 가져온 목록이 아니다. 97개 인용을 읽은 뒤, 인용에 반복해서 나온 동작 말을 묶어 만들었다.

| 순서 | 한 일 | 결과 |
|---|---|---|
| 1 | 97개 인용에서 동작으로 보이는 영어 단어를 모음 | throw, bury, loosen, ridging 등 |
| 2 | 비슷한 동작을 8개 이름으로 묶음 | `COVER_FILL` … `SHIFT_SOIL` |
| 3 | `weeding`만 있는 문장은 범주를 붙이지 않기로 함 | 제초 일반어는 라벨이 아님 |
| 4 | 각 범주에 정규식 패턴을 적음 | 단수·복수·분사형을 포함 |
| 5 | 1차 실행 | 미매칭 인용 2개 |
| 6 | 미매칭 인용과 같은 인용의 동의어를 사전에 추가 | `removes weeds`, `weed layer ... at the bottom`, `rolling down`, `pokes`, `combating weeds` |
| 7 | 2차 실행 | 미매칭 인용 0개 |

이 순서는 사전을 분석 대상 인용에 맞춰 닫은 것이다. 같은 73건의 분포를 다시 그 사전으로 세면, 사전이 그 73건을 설명하도록 만들어진 셈이 된다.

### 1.3 한 인용에 라벨이 붙는 규칙

코드가 하는 일은 아래뿐이다.

1. 인용 문자열에 범주별 정규식을 대소문자 구분 없이 적용한다.
2. 매칭 위치 앞 단어 최대 3개 안에 `not`, `without`, `instead of`, `no`가 있으면 그 매칭을 버린다.
3. 남은 매칭의 범주를 그 인용의 라벨로 모은다. 같은 범주가 여러 번 걸려도 라벨은 한 번만 남긴다.
4. 걸린 원문 단어는 `spans`에 `라벨:구절`로 남긴다.

문법 관계, 주어, 목적어, 흙이 어디로 가는지는 보지 않는다. `cover`가 동작인지 부품 이름인지도 보지 않는다.

예:

| 인용 | 걸린 라벨 | 이유 |
|---|---|---|
| throw a suitable amount of topsoil into the seedlings of the crops | `COVER_FILL` | `throw`, `topsoil` |
| The soil covering plate (13) corresponding to the ditching knife (12) | `COVER_FILL`, `DITCH_FURROW` | `covering`, `ditching`. 부품 배치 문장 |
| ridge body | 라벨 없음 | `ridge body`는 사전에 없음. `ridging`, `hilling`만 있음 |

### 1.4 현재 8개 라벨

| 라벨 | 한글 뜻 | 사전에 넣은 말의 성격 | 패턴 수 |
|---|---|---|---:|
| `COVER_FILL` | 흙을 덮거나 채움 | 동작(`throw`, `cover`, `fill`)과 재료(`topsoil`)가 섞임 | 6 |
| `RIDGE_HILL` | 두둑을 만들거나 북을 줌 | 동작(`ridging`, `hilling`, `earth up`) | 6 |
| `BURY_PRESS` | 잡초를 묻거나 눌러 넣음 | 동작(`bury`, `press`)과 위치(`underground`)가 섞임 | 17 |
| `MIX_CRUSH` | 잡초를 섞거나 부숨 | 동작 | 7 |
| `CUT_PULL` | 잡초를 자르거나 뽑음 | 동작. `hoe`는 도구 동작 | 12 |
| `LOOSEN_TILL` | 흙을 풀거나 갊 | 동작과 도구(`scarifiers`, `colters`, `planer`)가 섞임 | 20 |
| `DITCH_FURROW` | 고랑·도랑 | 장소 명사. 동작이 아닐 수 있음 | 2 |
| `SHIFT_SOIL` | 흙을 옆으로 옮김 | 동작 | 4 |

`earth up`은 `COVER_FILL`과 `RIDGE_HILL`에 같이 들어 있다.

### 1.5 현재 방식이 분포를 보여 준 것과, 아직 밝히지 못한 것

보여 준 것:

- 73건에서 어떤 동작 단어가 자주 나오는지
- Partial `outcome_match=yes` 13건에 `BURY_PRESS`가 12건 붙는지
- Partial `outcome_match=unclear` 쪽에 `LOOSEN_TILL`, `RIDGE_HILL`, `DITCH_FURROW`가 많은지

아직 밝히지 못한 것:

- 범주 이름이 어디서 왔는지. 현재는 인용을 읽은 연구자 판단이다.
- 같은 규칙을 다른 사람이 다시 적용할 수 있는지
- `covering plate`처럼 부품 이름이 동작으로 잡히는 비율
- 사전에 없는 동작이 73건 밖에 얼마나 있는지

## 2. 기술분석에서 키워드·사전·라벨을 보통 만드는 방식

TFSC와 그 주변 문헌에서 반복되는 방식은 한 가지가 아니다. 목적에 따라 네 갈래로 나뉜다.

### 2.1 형태분석용 기술 사전

Yoon and Park (2005, TFSC)의 키워드 형태분석은 다음 순서다.

1. 대상 기술 분야의 특허를 모은다.
2. 텍스트 마이닝으로 대표 키워드를 뽑아 기술 사전(technology dictionary)을 만든다.
3. 전문가가 형태 구조, 곧 차원·하위 차원·값을 정한다.
4. 기존 특허의 키워드를 그 형태 행렬에 대응시켜 이미 있는 조합을 표시한다.
5. 비어 있는 조합을 기회 후보로 본다.

여기서 사전은 특허에서 뽑은 키워드 목록이고, 분석의 뼈대는 전문가가 정한 형태 차원이다. 키워드를 자동으로 묶는 일과, 기술을 어떤 축으로 나눌지를 정하는 일이 분리되어 있다.

Guo et al. (2016, TFSC)은 이 형태 구조를 키워드 공기만으로 만들면 전문가 의존이 크고 단어 사이 관계가 빠진다고 보고, SAO를 형태 구조 작성에 보탰다. 키워드 사전과 SAO는 대체 관계가 아니라, 형태 축을 정하는 단계와 문장 관계를 확인하는 단계로 같이 쓰인다.

### 2.2 자동 기술 키워드 선정

Joung and Kim (2017, TFSC)은 신기술 모니터링을 위해 특허에서 기술 키워드를 자동으로 고른다.

1. 초록·청구항 등에서 키워드 후보를 추출한다.
2. 원형 복원과 중심 명사로 표기를 맞춘다.
3. TF-IDF로 흔하지 않으면서 그 집합에서 중요한 말을 고른다.
4. 키워드 공기와 유사도로 특허를 군집한다.

이 방식은 “이 분야의 중요한 말이 무엇인가”를 데이터에서 고른다. “이 특허가 흙을 두둑으로 옮기는가”처럼 미리 정한 작업 범주를 붙이지는 않는다.

### 2.3 용어 정리와 시소러스

Porter and Zhang의 term clumping은 특허·논문에서 나온 수만 개의 구를 분석 가능한 목록으로 줄이는 절차다. 불용어 제거, 퍼지 매칭, 시소러스 적용, 고빈도·저빈도 절단, 전문가 확인이 들어간다. 목적은 같은 개념의 다른 표기를 한곳으로 모으는 것이다.

특허 텍스트마이닝용 사전 구축 연구(Andersson et al. 계열의 broad-coverage patent lexicon)도 일반 영어 사전, 시소러스, 트리뱅크, 특허 텍스트를 합치고, 사람은 대응 규칙·애매한 사례·빠진 항목·오류만 고친다.

이 갈래는 표기를 정리한다. 범주의 정의는 별도로 필요하다.

### 2.4 코드북에 의한 규칙 코딩

규칙 라벨은 자동 군집보다 내용분석의 코드북에 가깝다. Neuendorf의 내용분석 절차는 다음을 요구한다.

- 코딩 단위를 먼저 정한다.
- 각 범주의 정의, 포함 예, 제외 예를 코드북에 적는다.
- 코드북은 소수 전문가만이 아니라 다른 코더도 쓸 수 있어야 한다.
- 파일럿 코딩으로 코드북을 고친 뒤 본코딩을 한다.
- 사람 코딩이면 코더 간 신뢰도를 보고한다.
- 컴퓨터 코딩이면 신뢰도는 재현되지만, 타당도는 따로 검사한다.

규칙 라벨을 논문에 쓰려면, 현재처럼 “인용을 보고 정규식을 적었다”에서 멈추지 않고, 코드북·파일럿·타당도 검사가 있어야 한다.

### 2.5 네 갈래를 이번 작업에 대응시키면

| 알고 싶은 것 | 가까운 관행 | 이번 73건에서의 위치 |
|---|---|---|
| W2 Related가 어떤 동작 묶음으로 나뉘는가 | 형태분석의 차원 + 코드북 규칙 코딩 | 규칙 라벨의 본래 자리 |
| 같은 동작의 다른 영어 표기를 모을 수 있는가 | term clumping, 시소러스 | 사전 항목을 채우는 단계 |
| 이 집합에서 중요한 말이 무엇인가 | TF-IDF 기술 키워드 | 사전 후보를 찾는 보조 단계 |
| 그 동작이 문장에서 누구의 무슨 행동인가 | SAO | 라벨이 동작인지 부품명인지 확인할 때 |
| 한 특허의 구체 동작 문장 | LLM 동작 구절 | 분포를 본 뒤 상세가 필요할 때 |

자동 키워드 군집만으로 8개 라벨을 대체하면, W2의 작업 정의와 라벨이 다시 떨어진다. 반대로 현재처럼 인용만 보고 범주를 만들면, 형태분석에서 전문가가 차원을 먼저 정하는 단계가 빠진다.

## 3. 특허 인용 밖에서 W2 관련 용어를 가져올 수 있는가

가능하다. 다만 가져올 수 있는 것은 “W2 Banking 그 자체”가 아니라, W2를 이루는 주변 작업의 공식 용어다. W2의 현장 정의는 고랑의 흙을 깎인 두둑 위와 옆으로 옮겨, 작은 잡초를 덮고 뿌리를 다시 덮는 작업이다. 이 한 덩어리 이름은 아래 용어원에서 확인되지 않았다.

### 3.1 이 저장소에 이미 고정된 정의

| 출처 | 쓸 수 있는 말 | 한계 |
|---|---|---|
| [weeding_operations.md](../social-needs/weeding_operations.md) W2 Banking | 고랑의 흙을 두둑 위와 옆으로 이동, 작은 잡초 피복, 뿌리 복토 | 현장 작업 정의. 특허 영어 동의어 목록은 아님 |
| [weeding-fulfillment.md](weeding-fulfillment.md) | W2 행위: 흙을 두둑 위와 옆으로 이동 | 판정 정의 |
| 방법 C 프롬프트 `fulfillment_c.md` | action yes: furrow, ditch, row-side soil moved onto ridge, crop row, or plant base | 판정용 영어. 사전으로 쓰려면 포함·제외를 다시 적어야 함 |
| [weeding-three-domains.md](weeding-three-domains.md) | 중경 때 흙을 줄 안으로 던져 작은 잡초를 묻음 | W2와 겹치는 기계 제초 서술 |

기능공간 방법 노트([method.md](../method.md) 4.2절)는 특허를 기능공간 작성에 쓰지 않는다고 적어 두었다. 같은 이유로, 규칙 사전의 범주 정의도 특허 인용만으로 닫으면 이후 대응이 순환한다.

### 3.2 FAO AGROVOC

AGROVOC는 FAO의 농업 통제 어휘다. 개념마다 URI, 우선어, 동의어(entry term), 상위·하위 개념이 있다. W2와 맞닿는 개념은 확인되었다.

| 개념 | URI | 정의 또는 관계 | 현재 라벨과의 거리 |
|---|---|---|---|
| hilling | [c_3616](https://agrovoc.fao.org/browse/agrovoc/en/page/c_3616) | 식물 주위에 흙을 쌓는 작업. 동의어 `earthing up`. 과정으로 `ridging`을 씀. 한국어 우선어는 `복토` | `RIDGE_HILL`과 가장 가깝다. 정의의 목적은 분얼·괴경이지 잡초 매몰이 아님 |
| ridging | [c_6603](https://agrovoc.fao.org/browse/agrovoc/en/page/c_6603) | cultivation의 하위. hilling과 ridge tillage의 과정. 도구는 ridgers. 한국어 `작휴` | 두둑 만들기 |
| ridge tillage | [c_25818](https://agrovoc.fao.org/browse/agrovoc/en/page/c_25818) | 이랑을 만들어 줄뿌림하는 경운. ridging을 씀 | 재배 체계. 한 번의 흙 이동과 같지 않음 |
| tillage | [c_7771](https://agrovoc.fao.org/browse/agrovoc/en/page/c_7771) | 흙을 물리적으로 푸는 작업. ploughing, harrowing, rotary cultivation 등 | `LOOSEN_TILL`의 상위 개념. 너무 넓음 |
| ploughing | [c_6021](https://agrovoc.fao.org/browse/agrovoc/en/page/c_6021) | 쟁기로 20–30 cm 가는 작업 | 반전과 매몰이 따라올 수 있으나 W2의 고랑→두둑 이동은 아님 |
| hoeing | [c_3642](https://agrovoc.fao.org/browse/agrovoc/en/page/c_3642) | weeding의 과정. 도구는 hoes. 한국어 `김매기` | W1에 더 가깝다 |
| mechanical weed control | [c_24200](https://agrovoc.fao.org/browse/agrovoc/en/page/c_24200) | weed control의 하위, weeding의 과정 | 기계 제초 전체. W2만 가리키지 않음 |
| weeding | [c_8346](https://agrovoc.fao.org/browse/agrovoc/en/page/c_8346) | weed control의 과정 | 현재 규칙도 `weeding`만으로는 라벨을 붙이지 않음 |
| mulching | [c_4978](https://agrovoc.fao.org/browse/agrovoc/en/page/c_4978) | 유기·무기 재료로 토양 표면을 덮음 | 흙으로 덮는 W2와 재료가 다름 |
| weed control equipment | [c_15296](https://agrovoc.fao.org/browse/agrovoc/en/page/c_15296) | weeders, weeding hoes | 장비 이름. 동작 라벨이 아님 |
| tillage equipment | [c_25768](https://agrovoc.fao.org/browse/agrovoc/en/page/c_25768) | cultivators, hoes, ridgers 쪽 장비. 동의어 soil loosening equipment | 장비 축. 동작 축과 분리해야 함 |

AGROVOC에서 확인하지 못한 것:

- Banking이라는 현장 작업명
- “고랑 흙을 두둑으로 옮겨 잡초를 묻는다”는 한 개념
- bury / burial을 우선어로 하는 W2 전용 개념. SPARQL에서 bury를 우선어로 갖는 재배 개념은 이번 조회에서 나오지 않았다.

따라서 AGROVOC는 상위 작업명과 동의어(`hilling`=`earthing up`, `weeding`의 하위 과정)를 주는 출처이고, W2 동작 사전의 완성본은 아니다.

### 3.3 다른 농업 통제 어휘

| 출처 | 확인한 항목 | 용도 |
|---|---|---|
| USDA NAL Agricultural Thesaurus | [hilling](https://lod.nal.usda.gov/nalt/en/page/35119) 동의어 earthing up, [ridging](https://lod.nal.usda.gov/nalt/en/page/61569), [mechanical weed control](https://lod.nal.usda.gov/nalt/en/page/51009) 동의어 machine weeding, mechanical weeding | AGROVOC와 같은 개념의 영어 동의어 보강 |
| CABI Thesaurus | AGROVOC와 개념을 공유하는 농업 시소러스 | 영문 색인어 확인용. 이번엔 개별 개념 페이지까지는 열지 않음 |

### 3.4 농기계 용어 표준

| 출처 | 확인한 내용 | 용도 |
|---|---|---|
| ASAE/ASABE S414.1 *Terminology and Definitions for Agricultural Tillage Implements* ([PDF](https://efotg.sc.egov.usda.gov/references/public/ME/tillage_implements.pdf)) | primary tillage는 식물 재료를 묻거나 섞음. secondary tillage는 잡초를 제거함. cultivating tillage는 파종 후 흙을 풀거나 원치 않는 식생을 기계적으로 제거함. 목록에 Ridger, Row crop cultivators, Rotary hoes가 있음. moldboard plow는 흙을 뒤집어 표면 재료를 묻는다고 정의 | 동작과 작업기를 나누는 기준. Ridger는 장비, ridging은 동작 |
| ASABE EP291 *Terminology and Definitions for Soil Tillage and Soil-Tool Relationships* | 경운과 흙-도구 관계 용어. 본문 유료 | 흙이 이동·반전·혼합되는 방식을 적을 때 |
| ISO 12934:2021 *Tractors and machinery for agriculture and forestry — Basic types — Vocabulary* | 농작업 장비의 기본 유형 용어. 본문 유료 | 장비 유형 이름 |
| PNS/BAFS 411:2025 | bedding/ridging/listing = 두둑과 고랑을 만듦. middlebreaking의 인정어 hilling-up. off barring = 식물 밑에서 흙을 밖으로 옮김 | hilling의 반대 동작까지 구분할 때 |

표준은 작업기 이름과 경운 종류를 준다. `soil covering plate`를 동작으로 세지 않으려면, 이런 장비 용어를 동작 사전과 다른 목록에 두는 편이 맞다.

### 3.5 FAO·농업 지도 문서의 작업 서술

통제 어휘보다 문장이 구체적이다. 사전 항목의 정의와 포함 예를 적을 때 쓴다.

| 출처 | 확인한 문장 | W2와의 관계 |
|---|---|---|
| FAO *Save and Grow* 잠비아 기술 안내 | mechanical control using tillage to either bury weeds or uproot and expose them | 매몰과 뽑기를 다른 방법으로 적음 |
| FAO *Manual on integrated soil management and conservation practices* ([PDF](https://www.fao.org/4/x4799e/x4799e.pdf)) | field cultivators that uproot the weeds and leave them on the soil surface rather than ploughing them in. disc harrows partially invert the soil, burying the weeds | 표면에 남김과 묻음을 구분 |
| SARE *Manage Weeds On Your Farm*, Mechanical weed management ([웹](https://www.sare.org/publications/manage-weeds-on-your-farm/mechanical-physical-weed-management/)) | burying shoots; inter-row cultivation에서 soil is usually thrown into the row to bury weed seedlings; ridge tillage에서 soil is piled up around the base of the crop, which buries small weeds | W2의 “흙을 옮겨 작은 잡초를 덮음”과 가장 가까운 영어 작업 서술 |
| Le Danvic (2009), 이 저장소 W2 정의의 출처 | 고랑의 흙을 두둑 위와 옆으로 이동 | 현장 작업의 기준 문장 |

SARE 문장의 `throw`, `bury`, `into the row`, `around the base of the crop`는 현재 사전의 `COVER_FILL`, `BURY_PRESS`와 겹친다. 다만 SARE는 그 동작을 “줄 사이 중경의 한 효과”로 적고, 이 연구의 W2는 고랑 흙을 깎인 두둑으로 옮기는 Banking이다. 두 서술을 같은 라벨로 합칠지는 코드북에서 정해야 한다.

### 3.6 출처별로 사전에 넣을 수 있는 것

| 사전에 필요한 것 | 우선 출처 | 특허 인용의 역할 |
|---|---|---|
| 범주가 무엇을 뜻하는지 | W2 정의, 방법 C action 정의, AGROVOC hilling/ridging, SARE burial 서술 | 정의의 출처가 아님. 정의가 인용을 덮는지 검사하는 대상 |
| 영어 동의어 | AGROVOC entry term, NALT synonym, ASABE 용어 | 기계번역 특허에만 나오는 깨진 표현을 추가 |
| 장비 이름과 동작 이름의 분리 | ASABE S414, AGROVOC tillage equipment / ridgers | `covering plate`, `pressing mechanism` 같은 특허 부품명 |
| 포함·제외 예 | SARE, FAO, W2 정의 | 파일럿에서 틀린 인용을 예로 추가 |
| 현재 73건에만 있는 표현 | 없음 | `nuzzled`, `rolling down`, `weed layer at the bottom` 같은 인용 표현 |

## 4. 기본 작업 순서

규칙 라벨과 LLM의 역할은 아래처럼 나눈다.

| 단계 | 하는 일 | 산출 |
|---|---|---|
| 1 | 코드북에 따라 규칙 라벨을 붙인다 | 인용·특허별 라벨, 매칭 구절 |
| 2 | 라벨 빈도와 `W2_relation`, Partial의 `outcome_match` 교차표를 본다 | 전체 분포 |
| 3 | 분포에서 질문이 남은 칸만 고른다 | 예: `COVER_FILL`인데 부품명인 인용, `LOOSEN_TILL`만 있는 Partial |
| 4 | 그 칸의 `evidence.quote`를 Gemma 등으로 동작 구절로 읽는다 | 상세 문장 |
| 5 | 상세 문장은 분포 숫자를 바꾸지 않는다. 해석과 오류 확인에만 쓴다 | 주석 |

Gemma 구절은 이미 73건이 있다. 다음 사전을 만들 때 그 구절을 정답으로 쓰지 않는다. 구절은 인용을 읽기 쉽게 옮긴 값이고, 사전의 정의 출처가 아니다.

## 5. 현재 사전을 그대로 논문에 쓰기 어려운 이유

1. 범주와 패턴이 분석 대상 97개 인용에서 나왔다.
2. 미매칭 인용을 보고 사전을 고친 뒤, 같은 인용으로 미매칭 0을 보고했다.
3. 동작, 장소, 재료, 도구가 한 라벨 안에 섞여 있다.
4. 포함·제외 코드북이 없다.
5. 사람 코딩이나 별도 표본으로 라벨 타당도를 재지 않았다.

이 다섯 가지를 고치는 절차는 [w2-rule-lexicon-tfsc-plan.md](w2-rule-lexicon-tfsc-plan.md)에 적었다.

## 6. 참고

- Yoon, B. and Park, Y. (2005) Keyword-based morphology analysis. *Technological Forecasting and Social Change* 72(2), 145–160. https://doi.org/10.1016/j.techfore.2004.08.011
- Joung, J. and Kim, K. (2017) Technical keyword based analysis from patent data. *Technological Forecasting and Social Change* 114, 281–292. https://doi.org/10.1016/j.techfore.2016.08.020
- Guo, J., Wang, X., Li, Q. and Zhu, D. (2016) SAO-based morphology analysis. *Technological Forecasting and Social Change* 105, 27–40. https://doi.org/10.1016/j.techfore.2016.01.028
- Yoon, J. et al. (2015) Function-based TOD. *Technological Forecasting and Social Change* 100, 153–167. https://doi.org/10.1016/j.techfore.2015.04.012
- Porter, A. L. and Zhang, Y. (2012) Text Clumping for Technical Intelligence. IntechOpen. https://www.intechopen.com/chapters/37723
- Neuendorf, K. A. *The Content Analysis Guidebook*. 코드북, 파일럿, 신뢰도.
- FAO AGROVOC. https://agrovoc.fao.org/
- USDA NAL Agricultural Thesaurus. https://lod.nal.usda.gov/nalt/
- ASAE S414.1 Terminology and Definitions for Agricultural Tillage Implements.
- SARE, Mechanical and Other Physical Weed Management.
