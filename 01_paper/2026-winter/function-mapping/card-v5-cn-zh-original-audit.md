# 카드 v5 중국어 원문 재추출 감사

> 2026-12-28. 같은 카드 프롬프트·모델·입력 길이로, 입력만 Google Patents 영어 기계번역에서 중국어 원문(`/zh`)으로 바꿔 특허 카드 10건을 다시 만들었다.
> 기존 영어 fulltext와 영어 카드는 수정하지 않았다.
> 어제 감사 [card-v5-us-cn-device-method-audit.md](card-v5-us-cn-device-method-audit.md)의 중국 5건을 전후 비교에 넣고, W2에서 기존 `means`가 `by hand`인 중국 방법 5건을 더했다.

## 1. 카드 추출 조건

카드는 `gemma4:31b-it-q4_K_M`, 프롬프트 `v5`다. 원문은 `04_src/fv_harvest_mapping/prompts/v5/card_pass.md`이고, 스키마는 `card_v5.schema.json`이다. 입력은 `patent_text.render_patent(..., max_chars=13000, with_claims=True)`로 만든 중국어 본문이다. 독립항만 넣고, 종속항은 넣지 않는다.

중국어 원문은 `https://patents.google.com/patent/{gid}/zh`에서 받았다. 10건 모두 `gp_parse`로 청구항과 번호 문단이 나왔고, 본문 CJK 비율은 0.69–0.86이다. 실행 코드는 `04_src/weeding_card/pilot_cn_zh_card.py`다.

산출 위치:

- 중국어 원문: `05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/`
- 새 카드: `05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/`
- 카드 입력: `05_data/agri/w1-w3-cpc/cn_zh_card_pilot/llm_input/`

이번 검증과 직접 관련된 카드 규칙은 어제와 같다.

```
- `means`: the part that performs the action, at most 8 words. Write "by hand" for a person working without a tool.
- `quote` is a phrase of 5 to 20 words copied word for word from that claim or paragraph.
- Use only what the text states, not general knowledge.
```

중국어 입력에서는 10건 모두 13,000자 안에 들어가 절단이 없었다. 영어 기계번역 입력 때는 여러 건이 잘렸다. 배경기술 제목 목록이 영어만 있어 `背景技术`는 배경 축약 대상이 되지 않았다.

## 2. 검증 프롬프트

어제 감사와 같은 지시를 썼다. 대조 원문만 중국어 `/zh` 저장본이다.

```
너는 특허 데이터 품질 감사(Audit) 전문가야.
로컬에 저장된 특허 원문(Google Patents 전문 및 청구항 포함)과 LLM으로 추출한 JSON 특허 카드를 1:1로 대조해서, 추출 카드의 신뢰도를 검증하고 요약 리포트를 작성해 줘.

### 검증 대상 항목 (각 특허의 functions 항목별 전수 검사)
1. 원문 근거 실존 및 위치 정확성 (evidence_check)
   - evidence.quote가 실제 특허 원문에 존재하는가?
   - claim 필드에 적힌 번호와 evidence.loc이 실제 청구항/단락 위치와 일치하는가?
   - EXACT_CLAIM / SPEC_FALLBACK_CORRECT / MISATTRIBUTED_CLAIM / HALLUCINATED

2. 수단(means)의 원문 근거 및 적절성 (means_check)
   - SUPPORTED_IN_QUOTE / SUPPORTED_ELSEWHERE / UNSUPPORTED_HALLUCINATION / MT_NOISE

3. 기능 전개 및 역할 분류 적절성 (role_check)
4. 누락 및 절단 영향 (truncation_impact)
```

`by hand`는 중국어 원문에 `手工`, `人工`, `手动`, `用手`가 수단으로 있을 때만 지지된 것으로 봤다. `CN107173021A`의 `人工栽培`는 재배 대 야생의 구분이지 작업 수단이 아니다.

## 3. 표본

| 구분 | 특허 | 묶음 | 중국어 제목 | 새 기능 수 | 절단 | 새 카드 | 중국어 원문 |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- |
| 장치 | CN108124520A | 어제 감사 | 一种双立轴深耕机 | 5 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN108124520A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN108124520A.json) |
| 장치 | CN110800500A | 어제 감사 | 一种农业大棚蔬菜种植用纵向种植装置 | 5 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN110800500A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN110800500A.json) |
| 방법 | CN104472151A | 어제 감사 | 金银花的种植方法 | 7 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN104472151A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN104472151A.json) |
| 방법 | CN104996207A | 어제 감사 | 一种三七蓟马的防治方法 | 5 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN104996207A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN104996207A.json) |
| 방법 | CN106576843A | 어제 감사 | 一种大棚栽培瓠子高产的吊蔓方法 | 5 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN106576843A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN106576843A.json) |
| 방법 | CN106717420A | W2 by hand | 百香果树施肥方法 | 4 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN106717420A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN106717420A.json) |
| 방법 | CN107173021A | W2 by hand | 桑树林套种宁前胡的栽培方法 | 8 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN107173021A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN107173021A.json) |
| 방법 | CN109644706A | W2 by hand | 一种茶树的插育种植方法 | 5 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN109644706A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN109644706A.json) |
| 방법 | CN111802202A | W2 by hand | 一种韭菜露地栽培用蹲苗方法 | 6 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN111802202A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN111802202A.json) |
| 방법 | CN110301315A | W2 by hand | 一种粉葛组培苗的富硒栽培方法 | 8 | 아니오 | [카드](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/card_v5/gemma4_31b-it-q4_K_M/CN110301315A.json) | [원문](../../../05_data/agri/w1-w3-cpc/cn_zh_card_pilot/fulltext_zh/CN110301315A.json) |

구성은 장치 2, 방법 8이다.

## 4. 어제 중국 5건 전후 비교

| 특허 | 기존 기능 | 기존 `by hand` | 기존 `MT_NOISE` | 새 기능 | 새 `by hand` | 새 `MT_NOISE` | 수단 변화 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| CN108124520A | 2 | 0 | 0 | 5 | 0 | 0 | `旋切刀`, `螺旋绞龙`, `分动器`. 가짜 `[P0013]`이 실제 `[P0036]` 등으로 바뀜 |
| CN110800500A | 5 | 0 | 0 | 5 | 0 | 0 | `种植单元`, `收获单元`, `加料单元`, `强力弹簧`. 인용 고쳐쓰기와 중영 혼합이 사라짐 |
| CN104472151A | 6 | 5 | 0 | 7 | 3 | 0 | 이식·시비는 `穴栽`, `撒施`. 제초·전정·타정은 여전히 `by hand` |
| CN104996207A | 7 | 1 | 4 | 5 | 1 | 0 | `field of draining` 등은 `吡虫啉可溶液剂`, `植物提取物`, `小花春`, `华姖猎蝽`, `溴氰菊酯乳油`로 바뀜. 제초 `by hand`는 남음 |
| CN106576843A | 5 | 2 | 0 | 5 | 0 | 0 | 적과 기능은 빠지고, 관비 수단은 `浇水追肥` |

어제 중국 5건만 보면 `by hand`는 8건에서 4건으로 줄었고, `MT_NOISE` 4건은 0건이 됐다. 장치 카드의 가짜 단락 번호와 인용 비정확도 이번 새 카드에서는 보이지 않았다.

## 5. 개별 특허 감사

| 특허ID | 기능ID | 원문근거 판정 | 수단 판정 | 역할 | 문제 요약 및 실제 원문 위치 |
| :--- | :---: | :--- | :--- | :---: | :--- |
| CN108124520A | 1 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | 인용은 `[P0036]`, `claim`은 `[C1]`. `旋切刀`는 `[C1]`에도 있음 |
| CN108124520A | 2 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0036]` `螺旋绞龙` |
| CN108124520A | 3 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0014]` `旋切刀与螺旋绞龙组合` |
| CN108124520A | 4 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0035]` `分动器` |
| CN108124520A | 5 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 반대 방향 회전만 적음. `分动器`는 같은 `[P0035]` |
| CN110800500A | 1 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_ELSEWHERE` | 느슨 | 인용은 `[P0032]` 파종. `种植单元`은 `[C1]` |
| CN110800500A | 2 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | `[P0032]` 물·비료. `加料单元`은 `[C1]` |
| CN110800500A | 3 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | `[P0020]` 근부와 가식부 분리. `收获单元`은 `[C1]` |
| CN110800500A | 4 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0011]` `强力弹簧`. `[C1]`에는 없고 종속항 `[C2]`에 있음. `claim: none` |
| CN110800500A | 5 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0032]` `把手`, `操作盘` |
| CN104472151A | 1 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `穴栽`. 수단이 동작어 |
| CN104472151A | 2 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 `施撒`. `撒施`는 같은 `[C1]` 추비 단계 |
| CN104472151A | 3 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` `杂草随见随除`. `by hand`와 `手工`/`人工` 없음 |
| CN104472151A | 4 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `棚架` |
| CN104472151A | 5 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 전정. 원문은 `剪去`만 있고 도구·수작업 표현 없음 |
| CN104472151A | 6 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` `打顶`. `by hand` 없음 |
| CN104472151A | 7 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 방제만 적음. `生物制剂和低毒低残留化学农药`는 같은 `[C1]` |
| CN104996207A | 1 | `MISATTRIBUTED_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 `[P0030]`, `claim`은 `[C1]`. `沃益多微生物肥`는 `[C1]` |
| CN104996207A | 2 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 식물추출물 단계. `吡虫啉可溶液剂`는 같은 `[C1]` 앞 단계 |
| CN104996207A | 3 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `小花春`, `华姖猎蝽` |
| CN104996207A | 4 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` `清除田间杂草`. `by hand` 없음 |
| CN104996207A | 5 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `溴氰菊酯乳油` |
| CN106576843A | 1 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `生长抑制剂` |
| CN106576843A | 2 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `塑料丝带` |
| CN106576843A | 3 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 유인. `横向尼龙绳`은 같은 `[C1]` |
| CN106576843A | 4 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `蘸花处理`. 수단이 동작어 |
| CN106576843A | 5 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `浇水追肥`. 기존 `by hand`가 사라짐 |
| CN106717420A | 1 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 시비. `by hand` 없음 |
| CN106717420A | 2 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 느슨 | `[C1]` `杂草`. 카드 `means`는 영어 `weeds` |
| CN106717420A | 3 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 관수. `by hand` 없음 |
| CN106717420A | 4 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 겨울 경운. `by hand` 없음 |
| CN107173021A | 1 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `山坡桑树林`. 수단이라기보다 장소 |
| CN107173021A | 2 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `翻地`. 기존 7개 기능이 모두 `by hand`였음 |
| CN107173021A | 3 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `播种` |
| CN107173021A | 4 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 `松土及除草`. `中耕除草`는 같은 `[C1]` 단계 제목 |
| CN107173021A | 5 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `追肥` |
| CN107173021A | 6 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 관수·배수. `灌溉排水`는 같은 `[C1]` 단계 제목 |
| CN107173021A | 7 | `EXACT_CLAIM` | `SUPPORTED_ELSEWHERE` | 적절 | 인용은 타정·절간. `折枝打顶`은 같은 `[C1]` 단계 제목 |
| CN107173021A | 8 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `采收` |
| CN109644706A | 1 | 인용 비정확 | `UNSUPPORTED_HALLUCINATION` | 적절 | 원문은 `优选色泽好、枝干直、叶片鲜绿的嫩枝`. 카드가 `选择`으로 바꿈. `by hand` 없음 |
| CN109644706A | 2 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `植物生长调节剂` |
| CN109644706A | 3 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 번경매초. `by hand` 없음 |
| CN109644706A | 4 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 시비. `by hand` 없음 |
| CN109644706A | 5 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 삽식. `by hand` 없음 |
| CN111802202A | 1 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `蹲苗装置` |
| CN111802202A | 2 | `SPEC_FALLBACK_CORRECT` | `SUPPORTED_IN_QUOTE` | 적절 | `[P0055]` `滚压轴`. `[C1]`에는 없고 종속항 `[C8]`에 있음. `claim: none` |
| CN111802202A | 3 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `翻土` |
| CN111802202A | 4 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 시비. `by hand` 없음 |
| CN111802202A | 5 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 관수. `by hand` 없음 |
| CN111802202A | 6 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 제초. `by hand` 없음 |
| CN110301315A | 1 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 정식. 기존 수단은 `mound on the ridge surface`였음 |
| CN110301315A | 2 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `浅齿耙` |
| CN110301315A | 3 | `EXACT_CLAIM` | `SUPPORTED_IN_QUOTE` | 적절 | `[C1]` `杆` |
| CN110301315A | 4 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 정지만. 원문은 `剪除`. `by hand` 없음 |
| CN110301315A | 5 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 노근. `by hand` 없음 |
| CN110301315A | 6 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 느슨 | `[C1]` `喷施1次有机螯合硒叶面肥`. 기존 수단은 `foliar spraying` |
| CN110301315A | 7 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 적절 | `[C1]` 수확. `by hand` 없음 |
| CN110301315A | 8 | `EXACT_CLAIM` | `UNSUPPORTED_HALLUCINATION` | 느슨 | `[C1]` 무작위 추출 검사. 기존 수단은 `random sampling` |

## 6. 절단 영향

10건 모두 `truncated=false`다. 독립항은 입력에 남아 있다. 빠진 단계는 절단보다 기능 상한 8개와 카드가 `[C1]`을 다 옮기지 않은 쪽에 가깝다.

- `CN104996207A`: `[C1]`의 배수·윤작·거미·개구리 단계가 빠짐. 기능 5개.
- `CN106576843A`: `[C1]`의 `每2叶留1瓜`가 빠짐. 기존 카드의 적과 `by hand` 기능이 새 카드에는 없음.
- `CN106717420A`: `[C1]`의 겨울 매초·석회 살포가 빠짐.
- `CN104472151A`: 기존 카드에서 빠졌던 정형·선반 설치가 새 카드 기능 4에 들어감.

## 7. 종합

검사한 특허는 10건, 새 카드 기능은 58개다.

### 원문근거

| 판정 | 건수 | 비율 |
| :--- | ---: | ---: |
| `EXACT_CLAIM` | 45 | 77.6% |
| `SPEC_FALLBACK_CORRECT` | 2 | 3.4% |
| `MISATTRIBUTED_CLAIM` | 10 | 17.2% |
| `HALLUCINATED` | 0 | 0% |
| 인용 비정확 | 1 | 1.7% |

인용 비정확 1건은 `CN109644706A` 기능 1이다. 동작 자체는 `[C1]`에 있으나 `优选`을 `选择`으로 바꿨다. 기능 인용 57/58은 표시된 위치의 중국어와 글자가 같다. 어제 중국 장치 카드의 가짜 `[P0013]`, `[P0027]`, `[P0028]`는 이번 새 카드에서 실제 번호 문단으로 바뀌었다.

`MISATTRIBUTED_CLAIM` 10건은 인용이 본문 `[P]`에 있는데 `claim`을 `[C1]`로 둔 경우다. 장치 카드에서 부품은 `[C1]`에 있고 동작 문장은 본문에 있는 패턴이다. 인용 위치 자체는 맞다.

### 수단

| 판정 | 건수 | 비율 |
| :--- | ---: | ---: |
| `SUPPORTED_IN_QUOTE` | 26 | 44.8% |
| `SUPPORTED_ELSEWHERE` | 12 | 20.7% |
| `UNSUPPORTED_HALLUCINATION` | 20 | 34.5% |
| `MT_NOISE` | 0 | 0% |

할루시네이션 20건은 모두 `by hand`이고, 모두 방법 특허다. 장치 10개 기능에는 `by hand`가 없다. `MT_NOISE`는 0건이다.

| 묶음 | 기존 기능 | 기존 `by hand` | 새 기능 | 새 `by hand` |
| :--- | ---: | ---: | ---: | ---: |
| 어제 장치 2건 | 7 | 0 | 10 | 0 |
| 어제 방법 3건 | 18 | 8 | 17 | 4 |
| W2 방법 5건 | 28 | 22 | 31 | 16 |
| 10건 전체 | 53 | 30 | 58 | 20 |

같은 프롬프트인데도 중국어 원문을 넣으면 `by hand`가 30/53에서 20/58로 줄었다. 다만 사라지지는 않았다. `CN107173021A`는 7/7에서 0/8이 됐고, `CN110301315A`는 3/7에서 6/8로 늘었다. 후자는 기존에 `foliar spraying`, `random sampling`으로 쓰던 칸까지 `by hand`로 바꿨다.

역할이 느슨한 기능은 4/58이다. `CN110800500A` 기능 1의 `contain vegetables`, `CN106717420A` 기능 2의 수단 `weeds`, `CN110301315A` 기능 6·8의 살포·검사를 `by hand`로 둔 경우가 여기에 들어간다.

### 반복 패턴

1. 방법 특허에서 도구가 없으면 중국어 원문을 넣어도 `by hand`를 채움. 예: `CN104472151A` 기능 3·5·6, `CN109644706A` 기능 1·3–5, `CN110301315A` 기능 1·4–8.
2. 기계번역 비문이 `means`에 들어가던 문제는 사라짐. 예: `CN104996207A`의 `field of draining`, `plant extractss`, `hunt stinkbug predation`, `deltamethrin milk oil`가 중국어 원어로 바뀜.
3. 본문 인용인데 `claim`을 `[C1]`로 두는 장치 카드 패턴은 남음. 인용 `loc` 자체는 실제 문단 번호와 맞음.

### 파이프라인 판정

**후처리 필터링 필요.**

중국어 원문 전환만으로 기계번역 `means`와 가짜 단락 번호, 인용 고쳐쓰기는 거의 사라진다. `means`의 `by hand`는 남는다. 10건 중국어 원문 어디에도 작업 수단으로서의 `手工`/`手动`/`用手`가 없고, 카드 프롬프트는 도구 없는 사람 작업에 `"by hand"`를 쓰라고 한다. 어제 미국 방법 `US10219449B2`는 같은 상황에서 `not_specified`를 썼다.

## 8. 검증 결론

입력만 중국어 원문으로 바꾸면 아래는 해소되거나 크게 줄어든다.

1. **기계번역 `means`.** 이번 58개 기능에서 `MT_NOISE` 0건.
2. **중국 장치 인용의 가짜 단락 번호와 비문.** 새 장치 카드 인용은 번호 문단과 글자가 같다.
3. **`by hand`의 일부.** 어제 중국 방법 8건은 4건으로, W2 5건 22건은 16건으로 줄었다. `CN107173021A`와 `CN106576843A`에서는 기존 `by hand`가 없어졌다.

아래는 원문 전환만으로 사라지지 않는다.

1. **방법 특허의 `by hand` 할루시네이션.** 새 카드 20/58, 34.5%. 원인은 기계번역 입력만이 아니라, 도구를 말하지 않는 방법 청구항과 `Write "by hand"` 지시의 충돌이다.
2. **수단 칸에 동작어를 넣는 습관.** `穴栽`, `撒施`, `翻地`, `播种`, `浇水追肥`처럼 원문 동작어를 수단으로 옮긴 경우가 있다. 어제 미국 방법 `US12185655B2`와 같은 패턴이다.
3. **카드 출력 언어 혼합.** `verb`는 영어 목록을 따르고, `object`와 `means`는 중국어인 칸과 영어인 칸이 섞인다.

따라서 중국 특허 카드를 다시 만들 때 중국어 원문을 쓰는 것은 기계번역 오류를 줄이는 데 효과가 있다. `means`를 구현 수단 통계에 쓰려면, 원문 전환과 별도로 `by hand` 필터 또는 프롬프트의 `by hand` 규칙을 손봐야 한다.
