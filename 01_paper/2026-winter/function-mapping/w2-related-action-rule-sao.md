# W2 Related 73건: 규칙 사전 매칭과 SAO 추출

> 2026-12-24. 대상은 1차 W2 Related 73건, 방법 C W2 `evidence` 인용 97개다.
> LLM은 쓰지 않았다. `W2_relation`은 교차표에만 쓰고 다시 매기지 않았다.
> 사전: `04_src/weeding_card/w2_action_lexicon.json`
> 실행: `04_src/weeding_card/run_w2_action_rule_sao.py`
> 원본: `05_data/agri/w1-w3-cpc/w2_action_phrase/rule_sao/`

읽는 칸은 아래와 같다.

| 칸 | 내용 |
|---|---|
| 규칙 라벨 | 인용에 동작 단어가 있으면 붙는 범주. 한 인용·한 특허에 여러 개 가능 |
| 한글 뜻 | 그 라벨이 가리키는 기술 동작 |
| 매칭 구절 | 그 라벨이 걸린 원문 단어 |
| SAO | spaCy가 뽑은 Subject–Action–Object. 주어가 없으면 Action–Object만 남김 |
| `W2_relation` | 방법 C의 Direct / Substitute / Partial |

특허 73건, 인용 97개. 사전 보완 후 미매칭 인용 0개.

## 1. 규칙 사전

예시에 있던 범주를 그대로 쓰지 않고, 이번 인용에 나온 말로 만들었다. `weeding`만 있는 문장은 범주를 붙이지 않는다.

| 라벨 | 한글 뜻 | 대표 키워드 | 사전 패턴 수 |
|---|---|---|---:|
| `COVER_FILL` | 흙을 덮거나 채움 | throw, topsoil, cover, fill, heap, earth up | 6 |
| `RIDGE_HILL` | 두둑을 만들거나 북을 줌 | ridging, ridge up, hilling, earth up | 6 |
| `BURY_PRESS` | 잡초를 묻거나 눌러 넣음 | bury, press, embed, roll weeds, compact, underground | 17 |
| `MIX_CRUSH` | 잡초를 섞거나 부숨 | mix, smash, crush, pulverize, flatten | 7 |
| `CUT_PULL` | 잡초를 자르거나 뽑음 | cut, chop, pull, pluck, hoe, remove weeds | 12 |
| `LOOSEN_TILL` | 흙을 풀거나 갊 | loosen, plough, tillage, turn over, dig, shovel | 20 |
| `DITCH_FURROW` | 고랑·도랑을 다루거나 그 자리를 말함 | ditch, furrow, ditching | 2 |
| `SHIFT_SOIL` | 흙을 옆으로 옮김 | shift, push, soil moves | 4 |

1차 실행 뒤 미매칭은 2개였다.

| 특허 | 인용 | 보완 |
|---|---|---|
| CN112586136A | the weed removing wheel removes weeds in the soil | `CUT_PULL`에 `removes weeds` 추가 |
| DE202024000532U1 | the top layer and the weed layer of the first and second rows are at the bottom | `BURY_PRESS`에 `weed layer ... at the bottom` 추가 |

같은 인용에서 보인 동의어 `rolling down`, `pokes`, `combating weeds`도 한 번에 넣었다.

## 2. 규칙 라벨 빈도

특허 단위는 그 특허의 모든 인용 라벨을 합친 값이다. 한 특허가 여러 라벨에 들어간다.

| 라벨 | 한글 뜻 | 특허 건수 | 인용 건수 |
|---|---|---:|---:|
| `COVER_FILL` | 흙을 덮거나 채움 | 12 | 12 |
| `RIDGE_HILL` | 두둑을 만들거나 북을 줌 | 7 | 8 |
| `BURY_PRESS` | 잡초를 묻거나 눌러 넣음 | 32 | 37 |
| `MIX_CRUSH` | 잡초를 섞거나 부숨 | 8 | 8 |
| `CUT_PULL` | 잡초를 자르거나 뽑음 | 15 | 15 |
| `LOOSEN_TILL` | 흙을 풀거나 갊 | 46 | 52 |
| `DITCH_FURROW` | 고랑·도랑을 다루거나 그 자리를 말함 | 8 | 10 |
| `SHIFT_SOIL` | 흙을 옆으로 옮김 | 5 | 5 |
| 미매칭 | 사전에 걸린 동작 단어가 없음 | 0 | 0 |

## 3. 규칙 라벨 × `W2_relation`

| 라벨 | 한글 뜻 | Direct | Substitute | Partial | 합 |
|---|---|---:|---:|---:|---:|
| `COVER_FILL` | 흙을 덮거나 채움 | 1 | 2 | 9 | 12 |
| `RIDGE_HILL` | 두둑을 만들거나 북을 줌 | 0 | 0 | 7 | 7 |
| `BURY_PRESS` | 잡초를 묻거나 눌러 넣음 | 0 | 18 | 14 | 32 |
| `MIX_CRUSH` | 잡초를 섞거나 부숨 | 0 | 5 | 3 | 8 |
| `CUT_PULL` | 잡초를 자르거나 뽑음 | 0 | 6 | 9 | 15 |
| `LOOSEN_TILL` | 흙을 풀거나 갊 | 0 | 7 | 39 | 46 |
| `DITCH_FURROW` | 고랑·도랑을 다루거나 그 자리를 말함 | 0 | 1 | 7 | 8 |
| `SHIFT_SOIL` | 흙을 옆으로 옮김 | 0 | 0 | 5 | 5 |
| `UNMATCHED` | 사전에 걸린 동작 단어가 없음 | 0 | 0 | 0 | 0 |

## 3.1 Partial을 `outcome_match`로 나눈 빈도

Partial 50건은 모두 `action_match=incomplete`이다. 그중 `outcome_match=yes` 13건, `outcome_match=unclear` 37건이다. 한 특허가 여러 라벨에 들어간다.

| 라벨 | 한글 뜻 | Partial 전체 | outcome yes | outcome unclear |
|---|---|---:|---:|---:|
| `COVER_FILL` | 흙을 덮거나 채움 | 9 | 3 | 6 |
| `RIDGE_HILL` | 두둑을 만들거나 북을 줌 | 7 | 0 | 7 |
| `BURY_PRESS` | 잡초를 묻거나 눌러 넣음 | 14 | 12 | 2 |
| `MIX_CRUSH` | 잡초를 섞거나 부숨 | 3 | 2 | 1 |
| `CUT_PULL` | 잡초를 자르거나 뽑음 | 9 | 3 | 6 |
| `LOOSEN_TILL` | 흙을 풀거나 갊 | 39 | 10 | 29 |
| `DITCH_FURROW` | 고랑·도랑을 다루거나 그 자리를 말함 | 7 | 0 | 7 |
| `SHIFT_SOIL` | 흙을 옆으로 옮김 | 5 | 1 | 4 |

## 4. 규칙 매칭 예시

| 특허 | `W2_relation` | 인용 | 라벨 | 한글 뜻 | 매칭 구절 |
|---|---|---|---|---|---|
| CN106688347A | `Direct` | [P0033] throw a suitable amount of topsoil into the seedlings of the crops to suppress the weeds in the seedlings | `COVER_FILL` | 흙을 덮거나 채움 | throw; topsoil |
| CN106717181A | `Substitute` | [P0030] weeds cut by the weeding knife are rolled and buried in the mud by the weeding pedal | `CUT_PULL`, `BURY_PRESS` | 자르거나 뽑음; 묻거나 눌러 넣음 | weeds cut; rolled and buried; buried |
| CN112534983A | `Substitute` | [P0016] the weeds are smashed and are mixed with the soil | `MIX_CRUSH` | 섞거나 부숨 | smashed; mixed |
| CN105145081A | `Partial` | [C1] adopt the Inter-tillage styles of loose surface layer soil to carry out surface tillage | `LOOSEN_TILL` | 흙을 풀거나 갊 | Inter-tillage; tillage; loose; tillage |
| CN105145081A | `Partial` | [C1] late growth stage combines intertillage to plant base portion hilling | `LOOSEN_TILL`, `RIDGE_HILL` | 흙을 풀거나 갊; 두둑·북주기 | intertillage; hilling |
| CN110972578A | `Partial` | [P0011] utilizes earthing up sword assembly to cover soil on the ridge | `COVER_FILL`, `RIDGE_HILL` | 흙을 덮거나 채움; 두둑·북주기 | earthing up; cover |
| CN110972578A | `Partial` | [P0014] can complete soil loosening, weeding, topdressing and ridging operation in a potato field | `LOOSEN_TILL`, `RIDGE_HILL` | 흙을 풀거나 갊; 두둑·북주기 | loosening; ridging |
| CN117678417A | `Partial` | [C1] three ditching knives (12) are arranged along the width direction | `DITCH_FURROW` | 고랑·도랑 | ditching |
| CN117678417A | `Partial` | [C1] The soil covering plate (13) corresponding to the ditching knife (12) | `COVER_FILL`, `DITCH_FURROW` | 흙을 덮거나 채움; 고랑·도랑 | covering; ditching |

## 5. 특허별 규칙 라벨

각 라벨 옆에 한글 뜻을 붙였다. 한 특허에 라벨이 여러 개면 인용에 그 동작 단어가 함께 나온 것이다.

### Direct 1건

| 특허 | 규칙 라벨 | 인용 수 |
|---|---|---:|
| [CN106688347A](https://patents.google.com/patent/CN106688347A) | `COVER_FILL` 흙덮기·채움 | 1 |

### Substitute 22건

| 특허 | 규칙 라벨 | 인용 수 |
|---|---|---:|
| [CN105659955A](https://patents.google.com/patent/CN105659955A) | `LOOSEN_TILL` 흙풀기·갈기, `MIX_CRUSH` 섞기·부수기 | 1 |
| [CN106717181A](https://patents.google.com/patent/CN106717181A) | `CUT_PULL` 자르기·뽑기, `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN107173021A](https://patents.google.com/patent/CN107173021A) | `BURY_PRESS` 묻기·눌러넣기, `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN107896522A](https://patents.google.com/patent/CN107896522A) | `MIX_CRUSH` 섞기·부수기, `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN108293762A](https://patents.google.com/patent/CN108293762A) | `CUT_PULL` 자르기·뽑기, `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN109287257A](https://patents.google.com/patent/CN109287257A) | `CUT_PULL` 자르기·뽑기, `BURY_PRESS` 묻기·눌러넣기 | 2 |
| [CN110741803A](https://patents.google.com/patent/CN110741803A) | `MIX_CRUSH` 섞기·부수기, `CUT_PULL` 자르기·뽑기, `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 2 |
| [CN111345128A](https://patents.google.com/patent/CN111345128A) | `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN111418295A](https://patents.google.com/patent/CN111418295A) | `BURY_PRESS` 묻기·눌러넣기, `DITCH_FURROW` 고랑·도랑, `COVER_FILL` 흙덮기·채움, `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN112088865A](https://patents.google.com/patent/CN112088865A) | `BURY_PRESS` 묻기·눌러넣기, `CUT_PULL` 자르기·뽑기 | 1 |
| [CN112293392A](https://patents.google.com/patent/CN112293392A) | `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN112470563A](https://patents.google.com/patent/CN112470563A) | `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN112534983A](https://patents.google.com/patent/CN112534983A) | `MIX_CRUSH` 섞기·부수기 | 1 |
| [CN114097322A](https://patents.google.com/patent/CN114097322A) | `MIX_CRUSH` 섞기·부수기 | 1 |
| [CN115251029A](https://patents.google.com/patent/CN115251029A) | `LOOSEN_TILL` 흙풀기·갈기, `COVER_FILL` 흙덮기·채움 | 1 |
| [CN119032701B](https://patents.google.com/patent/CN119032701B) | `BURY_PRESS` 묻기·눌러넣기 | 2 |
| [CN119121848A](https://patents.google.com/patent/CN119121848A) | `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN120266622A](https://patents.google.com/patent/CN120266622A) | `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN120345408A](https://patents.google.com/patent/CN120345408A) | `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [KR20220035603A](https://patents.google.com/patent/KR20220035603A) | `BURY_PRESS` 묻기·눌러넣기 | 2 |
| [US20230021925A1](https://patents.google.com/patent/US20230021925A1) | `BURY_PRESS` 묻기·눌러넣기, `CUT_PULL` 자르기·뽑기 | 1 |
| [WO2022132975A1](https://patents.google.com/patent/WO2022132975A1) | `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 1 |

### Partial 50건

| 특허 | 규칙 라벨 | 인용 수 |
|---|---|---:|
| [CN105145081A](https://patents.google.com/patent/CN105145081A) | `LOOSEN_TILL` 흙풀기·갈기, `RIDGE_HILL` 두둑·북주기 | 2 |
| [CN105453728A](https://patents.google.com/patent/CN105453728A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN105746481A](https://patents.google.com/patent/CN105746481A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN105874931A](https://patents.google.com/patent/CN105874931A) | `CUT_PULL` 자르기·뽑기 | 1 |
| [CN106717420A](https://patents.google.com/patent/CN106717420A) | `BURY_PRESS` 묻기·눌러넣기, `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN106912202A](https://patents.google.com/patent/CN106912202A) | `LOOSEN_TILL` 흙풀기·갈기, `COVER_FILL` 흙덮기·채움 | 1 |
| [CN106954431A](https://patents.google.com/patent/CN106954431A) | `CUT_PULL` 자르기·뽑기, `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 2 |
| [CN107079623A](https://patents.google.com/patent/CN107079623A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN107182995A](https://patents.google.com/patent/CN107182995A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN107318405A](https://patents.google.com/patent/CN107318405A) | `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN107493894A](https://patents.google.com/patent/CN107493894A) | `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN107667577A](https://patents.google.com/patent/CN107667577A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN108012598A](https://patents.google.com/patent/CN108012598A) | `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 2 |
| [CN108496420A](https://patents.google.com/patent/CN108496420A) | `CUT_PULL` 자르기·뽑기, `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN108650900A](https://patents.google.com/patent/CN108650900A) | `LOOSEN_TILL` 흙풀기·갈기, `DITCH_FURROW` 고랑·도랑, `CUT_PULL` 자르기·뽑기 | 1 |
| [CN108925152A](https://patents.google.com/patent/CN108925152A) | `LOOSEN_TILL` 흙풀기·갈기, `DITCH_FURROW` 고랑·도랑 | 2 |
| [CN109257960A](https://patents.google.com/patent/CN109257960A) | `LOOSEN_TILL` 흙풀기·갈기, `RIDGE_HILL` 두둑·북주기 | 1 |
| [CN109511291A](https://patents.google.com/patent/CN109511291A) | `LOOSEN_TILL` 흙풀기·갈기, `SHIFT_SOIL` 흙옮기기 | 1 |
| [CN109644706A](https://patents.google.com/patent/CN109644706A) | `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN110140459A](https://patents.google.com/patent/CN110140459A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN110214660A](https://patents.google.com/patent/CN110214660A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN110972578A](https://patents.google.com/patent/CN110972578A) | `COVER_FILL` 흙덮기·채움, `RIDGE_HILL` 두둑·북주기, `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN111802202A](https://patents.google.com/patent/CN111802202A) | `MIX_CRUSH` 섞기·부수기, `BURY_PRESS` 묻기·눌러넣기, `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN111990143A](https://patents.google.com/patent/CN111990143A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN112335495A](https://patents.google.com/patent/CN112335495A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN112586136A](https://patents.google.com/patent/CN112586136A) | `CUT_PULL` 자르기·뽑기, `RIDGE_HILL` 두둑·북주기 | 2 |
| [CN113243268A](https://patents.google.com/patent/CN113243268A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN113303046A](https://patents.google.com/patent/CN113303046A) | `LOOSEN_TILL` 흙풀기·갈기, `BURY_PRESS` 묻기·눌러넣기 | 2 |
| [CN113597996A](https://patents.google.com/patent/CN113597996A) | `LOOSEN_TILL` 흙풀기·갈기, `RIDGE_HILL` 두둑·북주기 | 1 |
| [CN113647240A](https://patents.google.com/patent/CN113647240A) | `COVER_FILL` 흙덮기·채움, `BURY_PRESS` 묻기·눌러넣기, `MIX_CRUSH` 섞기·부수기, `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN114793499A](https://patents.google.com/patent/CN114793499A) | `DITCH_FURROW` 고랑·도랑, `LOOSEN_TILL` 흙풀기·갈기, `SHIFT_SOIL` 흙옮기기 | 2 |
| [CN114846925A](https://patents.google.com/patent/CN114846925A) | `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN115316054A](https://patents.google.com/patent/CN115316054A) | `COVER_FILL` 흙덮기·채움, `DITCH_FURROW` 고랑·도랑 | 1 |
| [CN116472800A](https://patents.google.com/patent/CN116472800A) | `CUT_PULL` 자르기·뽑기, `BURY_PRESS` 묻기·눌러넣기 | 2 |
| [CN117501865A](https://patents.google.com/patent/CN117501865A) | `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN117501874A](https://patents.google.com/patent/CN117501874A) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [CN117678417A](https://patents.google.com/patent/CN117678417A) | `DITCH_FURROW` 고랑·도랑, `COVER_FILL` 흙덮기·채움 | 2 |
| [CN118120452A](https://patents.google.com/patent/CN118120452A) | `COVER_FILL` 흙덮기·채움 | 1 |
| [CN118525714A](https://patents.google.com/patent/CN118525714A) | `LOOSEN_TILL` 흙풀기·갈기, `MIX_CRUSH` 섞기·부수기 | 1 |
| [CN118661487A](https://patents.google.com/patent/CN118661487A) | `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN120694013A](https://patents.google.com/patent/CN120694013A) | `DITCH_FURROW` 고랑·도랑, `COVER_FILL` 흙덮기·채움, `BURY_PRESS` 묻기·눌러넣기 | 1 |
| [CN121795165A](https://patents.google.com/patent/CN121795165A) | `CUT_PULL` 자르기·뽑기, `BURY_PRESS` 묻기·눌러넣기, `LOOSEN_TILL` 흙풀기·갈기 | 2 |
| [CN122477806A](https://patents.google.com/patent/CN122477806A) | `COVER_FILL` 흙덮기·채움, `RIDGE_HILL` 두둑·북주기 | 1 |
| [CZ36480U1](https://patents.google.com/patent/CZ36480U1) | `LOOSEN_TILL` 흙풀기·갈기, `CUT_PULL` 자르기·뽑기, `DITCH_FURROW` 고랑·도랑 | 2 |
| [DE202024000532U1](https://patents.google.com/patent/DE202024000532U1) | `BURY_PRESS` 묻기·눌러넣기, `SHIFT_SOIL` 흙옮기기, `COVER_FILL` 흙덮기·채움 | 2 |
| [RU182865U1](https://patents.google.com/patent/RU182865U1) | `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [RU2612440C1](https://patents.google.com/patent/RU2612440C1) | `SHIFT_SOIL` 흙옮기기, `RIDGE_HILL` 두둑·북주기 | 1 |
| [RU2731983C1](https://patents.google.com/patent/RU2731983C1) | `LOOSEN_TILL` 흙풀기·갈기, `CUT_PULL` 자르기·뽑기 | 1 |
| [RU2734082C1](https://patents.google.com/patent/RU2734082C1) | `BURY_PRESS` 묻기·눌러넣기, `LOOSEN_TILL` 흙풀기·갈기 | 1 |
| [RU2758517C1](https://patents.google.com/patent/RU2758517C1) | `SHIFT_SOIL` 흙옮기기 | 1 |

## 6. SAO 추출

MOT·특허 분석에서 쓰는 Subject–Action–Object로 뽑았다. 모형은 `en_core_web_sm`이다.
목적어가 있는 Action–Object 상위는 아래와 같다.

| 횟수 | Action | Object |
|---:|---|---|
| 3 | `bury` | the weeds |
| 3 | `loosen` | soil |
| 3 | `turn` | soil |
| 2 | `loosen` | the soil |
| 2 | `remove` | weeds |
| 2 | `cover` | soil |
| 1 | `throw` | a suitable amount of topsoil |
| 1 | `suppress` | the weeds |
| 1 | `admix` | broken soil rotary tillage device 4 real tillage and by pulverize after stalk root stubble |
| 1 | `admix` | weeds |
| 1 | `roll` | weeds cut by the weeding knife |
| 1 | `plough` | weeds and dry branches and fallen leaves |
| 1 | `bury` | the weeds pulled up |
| 1 | `nuzzle` | The weeds cut |
| 1 | `mix` | the cut |
| 1 | `remove` | weeds with the turned soil in the farmland |
| 1 | `roll` | the weeds between the rows |
| 1 | `bury` | weed |
| 1 | `fill` | the dug soil and the peripheral surface soil |
| 1 | `press` | teeth |
| 1 | `press` | the pulled grass |
| 1 | `press` | the weeds |
| 1 | `weed` | wheel assembly pokes buries and rolls weeds in the seedling field row |
| 1 | `roll` | weeds |
| 1 | `smash` | the weeds |
| 1 | `crush` | the weeds between the transverse plants |
| 1 | `cover` | the accumulated spartina alterniflora |
| 1 | `imbe` | root stubble and straw grass pressing mechanism |
| 1 | `bury` | root stubble and straw |
| 1 | `bury` | the spartina alterniflora plants and root systems |

주어·동작·대상이 비교적 닫힌 예는 아래와 같다.

| 특허 | 인용 | SAO |
|---|---|---|
| CN106688347A | throw a suitable amount of topsoil into the seedlings of the crops to suppress the weeds in the seedlings | (- | throw | a suitable amount of topsoil | into the seedlings of the crops) |
| CN112293392A | the weeding roller presses the weeds into the mud | (the weeding roller | press | the weeds | into the mud) |
| CN111345128A | the weeding cage 2 rolls the weeds between the rows into the soil | (the weeding cage 2 | roll | the weeds between the rows | into the soil) |
| CN115251029A | the dug-out deep soil covers the accumulated spartina alterniflora | (the dug out deep soil | cover | the accumulated spartina alterniflora | -) |
| RU2758517C1 | top layer of soil is shifted from the surface of the row | (top layer of soil | shift | top layer of soil | from the surface of the row) |

동사를 하나도 못 뽑은 인용: 4개.

| 특허 | 인용 |
|---|---|
| CN113647240A | [C1] the first plough body (304) is located behind the second plough body (305) for deep ploughing |
| CN117501874A | [C1] rotary shaft is rotatably arranged in the cultivation shell, and a plurality of scarifiers |
| CN117678417A | [C1] three ditching knives (12) are arranged along the width direction |
| DE202024000532U1 | [P0002] the top layer and the weed layer of the first and second rows are at the bottom |

## 7. 읽을 때 주의할 점

- `soil covering plate`, `soil covering mechanism`의 `covering`은 `COVER_FILL`(흙덮기·채움)에 걸린다. 부품 이름이다.
- `pressing mechanism`의 `pressing`은 `BURY_PRESS`(묻기·눌러넣기)에 걸린다.
- `ridge body`는 동작이 아니라서 `RIDGE_HILL`(두둑·북주기)에 넣지 않았다. `ridging`, `ridge up`, `hilling`만 넣었다.
- SAO는 기계번역이 깨진 인용에서 목적어가 비거나 동사 원형이 틀릴 수 있다. 예: `imbed` → `imbe`.
- 규칙 라벨은 단어 출현이고, SAO는 문법 관계다. 둘을 같은 결과로 보지 않는다.
