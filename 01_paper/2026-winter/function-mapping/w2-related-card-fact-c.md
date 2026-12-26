# W2 Related 73건: 카드·팩트·방법 C

> 2026-12-24. 대상은 1차 통합 추론 유효 3,797건 중 W2 Related 73건이다. Direct 1, Substitute 22, Partial 50.
> 새 추론은 없다. 아래 값은 이미 저장된 세 층만 읽은 것이다.
>
> - 방법 C: `05_data/agri/w1-w3-cpc/pilot_sample/fulfillment_c/gemma4_31b-it-q4_K_M/` 와 `w2_enrichment/fulfillment_c/gemma4_31b-it-q4_K_M/`. 관계 이름은 같은 폴더의 `pilot_c_map.csv`에 있는 `W2_relation`이다.
> - 팩트: 같은 표본의 `fulfillment_facts/gemma4_31b-it-q4_K_M/`.
> - 카드: 같은 표본의 `card_v5/gemma4_31b-it-q4_K_M/`.
>
> M1–M4와 G1–G4는 넣지 않았다. 그 값은 이 세 층의 저장 칸이 아니다.

읽는 칸은 아래와 같다.

| 층 | 저장 칸 | 이 문서에서 쓰는 값 |
|---|---|---|
| 방법 C | `W2_relation` | `direct`, `substitute`, `partial` |
| 방법 C | `object_match` | 대상. `yes` / `no` / `incomplete` / `unclear` |
| 방법 C | `action_match` | 행위. `yes` / `no` / `incomplete` / `unclear` |
| 방법 C | `outcome_match` | 결과. `yes` / `no` / `incomplete` / `unclear` |
| 방법 C | `claim_match` | 청구. 이 73건은 모두 `yes` |
| 방법 C | `evidence.loc`, `evidence.quote` | W2 인용 |
| 팩트 | `W2_weed` | 카드가 다루는 잡초·풀·그루터기 |
| 팩트 | `W2_soil_moves_to_ridge` | 고랑·도랑·줄 옆의 흙이 두둑·작물 줄·포기 밑으로 감 |
| 팩트 | `W2_soil_displaced` | 흙이 움직이거나 뒤집히거나 밀림. 그 흙이 두둑으로 간다는 문장은 없음 |
| 팩트 | `W2_other_burial_principle` | 고랑 흙을 두둑으로 옮기는 것 말고, 구체적인 다른 매몰 원리 |
| 팩트 | `W2_weed_in_soil` | 잡초가 흙에 덮이거나 눌리거나 묻힘. 결과이지 원리가 아님 |
| 카드 | `subject.type` | `apparatus` / `method` / `apparatus_and_method` |
| 카드 | `form_factor` | 장치 형태 |
| 카드 | `power_source` | 동력 |
| 카드 | `target_objects` | 작물·대상 이름. 자유 문구 |
| 카드 | `operating_environment` | 작동 환경 |

방법 C의 W2 정의는 결과 `outcome_match=yes`를 잡초가 흙에 덮이거나 눌리거나 묻히는 것으로 본다. 현장 Banking의 세 효과(작은 잡초 피복, 뿌리 복토, 유기물 환원)는 이 1차 판정에서 나누지 않았다.

---

## 1. 수행

방법 C의 `W2_relation`과 `object_match`, `action_match`, `outcome_match`를 센 표다. 73건 모두 `claim_match=yes`다.

| `W2_relation` | 관계 | 건수 | 대상 `object_match` | 행위 `action_match` | 결과 `outcome_match` |
|---|---|---:|---|---|---|
| `direct` | Direct | 1 | yes | yes | yes |
| `substitute` | Substitute | 22 | yes | no | yes |
| `partial` | Partial | 13 | yes | incomplete | yes |
| `partial` | Partial | 37 | yes | incomplete | unclear |

Partial 50건은 행위가 모두 `incomplete`이고, 결과만 `yes` 13건과 `unclear` 37건으로 갈린다.

---

## 2. 근거

팩트 묶음 A–E는 저장된 칸 이름이 아니다. 아래 규칙으로 팩트 `answer`만 보고 나눈 것이다. 한 특허는 한 묶음에만 들어간다. 규칙은 위에서부터 먼저 맞는 줄을 쓴다.

| 팩트 묶음 | 나누는 규칙 | 원래 표의 말 | 건수 | Direct | Substitute | Partial |
|---|---|---|---:|---:|---:|---:|
| A | `W2_soil_moves_to_ridge=yes` | 고랑 흙이 두둑으로 감 | 1 | 1 | 0 | 0 |
| B | A가 아니고 `W2_other_burial_principle=yes` 이며 `W2_weed_in_soil=yes` | 다른 매몰 원리가 있고 잡초가 흙 속에 있음 | 22 | 0 | 17 | 5 |
| C | A·B가 아니고 `W2_weed_in_soil=yes` | 잡초는 흙 속에 있으나 매몰 원리 문장이 없음 | 12 | 0 | 5 | 7 |
| D | A·B·C가 아니고 `W2_soil_displaced=yes` | 흙은 움직이나 매몰 결과가 닫히지 않음 | 37 | 0 | 0 | 37 |
| E | 나머지 | 나머지 | 1 | 0 | 0 | 1 |

팩트 `answer=yes` 건수는 아래와 같다.

| 팩트 칸 | `yes` 건수 | `no` 건수 |
|---|---:|---:|
| `W2_weed` | 72 | 1 |
| `W2_soil_moves_to_ridge` | 1 | 72 |
| `W2_soil_displaced` | 56 | 17 |
| `W2_other_burial_principle` | 22 | 51 |
| `W2_weed_in_soil` | 34 | 39 |

`W2_weed`가 `yes`가 아닌 건은 CN111802202A이다. `W2_soil_moves_to_ridge=yes`는 Direct CN106688347A 하나다.

B 22건은 `W2_other_burial_principle=yes`인 22건과 같다. 이 22건은 모두 `W2_weed_in_soil=yes`다.

D 행의 원래 말은 「흙은 움직이나 매몰 결과가 닫히지 않음」이다. 이 말은 저장 칸 하나와 대응하지 않는다. 3절에서 팩트 묶음 D 37건과 방법 C `outcome_match=unclear` 37건을 나눠 적었다.

---

## 3. 묶음 D 37건

원래 표의 D 설명은 「흙은 움직이나 매몰 결과가 닫히지 않음」이었다. 저장된 칸으로 다시 보면, 건수 37은 두 집합에서 각각 나오지만 두 집합은 같지 않다.

| 집합 | 저장 칸으로 쓴 규칙 | 건수 |
|---|---|---:|
| 팩트 묶음 D | `W2_soil_moves_to_ridge=no` 이고 `W2_weed_in_soil=no` 이며 `W2_soil_displaced=yes` | 37 |
| 방법 C 결과 미닫힘 | `W2_relation=partial` 이고 `outcome_match=unclear` | 37 |
| 두 집합의 공통 | 위 두 규칙을 모두 만족 | 36 |
| 팩트 묶음 D에만 있음 | 팩트 D이나 `outcome_match=yes` | 1 |
| 방법 C 결과 미닫힘에만 있음 | `outcome_match=unclear`이나 `W2_soil_displaced=no` | 1 |

그래서 「흙은 움직이나」는 팩트 `W2_soil_displaced`의 말이고, 「매몰 결과가 닫히지 않음」은 방법 C `outcome_match=unclear`의 말이다. 원래 D 설명은 이 두 칸을 한 문장에 붙였다. 그 문장 그대로는 37건 전체를 가리키지 못한다.

이 문서의 묶음 D는 팩트 규칙만 쓴다. D의 저장 칸 설명은 다음이다.

- `W2_soil_moves_to_ridge=no`
- `W2_weed_in_soil=no`
- `W2_soil_displaced=yes`
- `W2_relation`은 37건 모두 `partial`

### 3.1 방법 C `outcome_match=unclear` 37건의 팩트

37건의 팩트 조합은 두 가지다.

| `W2_soil_moves_to_ridge` | `W2_soil_displaced` | `W2_other_burial_principle` | `W2_weed_in_soil` | `W2_weed` | 건수 | 팩트 묶음 |
|---|---|---|---|---|---:|---|
| no | yes | no | no | yes | 36 | D |
| no | no | no | no | yes | 1 | E |

`outcome_match=unclear` 37건 가운데 36건만 `W2_soil_displaced=yes`다. 나머지 1건 CN105746481A는 `W2_soil_displaced=no`이므로 팩트 묶음 E다.

### 3.2 팩트 묶음 D 37건의 방법 C

| `W2_relation` | `object_match` | `action_match` | `outcome_match` | 건수 |
|---|---|---|---|---:|
| partial | yes | incomplete | unclear | 36 |
| partial | yes | incomplete | yes | 1 |

팩트 묶음 D 37건 가운데 36건만 `outcome_match=unclear`다. 나머지 1건 CN111802202A는 `outcome_match=yes`다.

### 3.3 두 집합이 갈리는 2건

아래 값은 카드·팩트·방법 C에 저장된 그대로다.

#### CN111802202A

| 층 | 칸 | 저장 값 |
|---|---|---|
| 방법 C | `W2_relation` | `partial` |
| 방법 C | `object_match` | `yes` |
| 방법 C | `action_match` | `incomplete` |
| 방법 C | `outcome_match` | `yes` |
| 방법 C | `claim_match` | `yes` |
| 방법 C | `reason` | The card mentions doping miscellaneous leaves into soil and compacting, and turning soil, but does not specify the furrow-to-ridge movement. |
| 방법 C | `evidence` | [P0007] doping the miscellaneous leaves into soil and compacting |
| 방법 C | `evidence` | [C1] soil is turned at a depth of 2-3 cm |
| 팩트 | `W2_weed` | `no` |
| 팩트 | `W2_soil_moves_to_ridge` | `no` |
| 팩트 | `W2_soil_displaced` | `yes`; [C1] soil is turned at a depth of 2-3 cm |
| 팩트 | `W2_other_burial_principle` | `no` |
| 팩트 | `W2_weed_in_soil` | `no` |
| 카드 | `subject.type` | `method` |
| 카드 | `form_factor` | `not_specified` |
| 카드 | `power_source` | `not_specified` |
| 카드 | `target_objects` | Chinese chives |
| 카드 | `operating_environment` | `open_field` |
| 이 문서 | 팩트 묶음 | D |

#### CN105746481A

| 층 | 칸 | 저장 값 |
|---|---|---|
| 방법 C | `W2_relation` | `partial` |
| 방법 C | `object_match` | `yes` |
| 방법 C | `action_match` | `incomplete` |
| 방법 C | `outcome_match` | `unclear` |
| 방법 C | `claim_match` | `yes` |
| 방법 C | `reason` | The device can 'dig' [P0007], which involves moving soil, but there is no mention of moving soil from a furrow to a ridge or the weed ending up covered by soil. |
| 방법 C | `evidence` | [P0007] provide a kind of targeting that has concurrently and quantitatively spray and dig |
| 팩트 | `W2_weed` | `yes`; [P0007] provide a kind of targeting that has concurrently and quantitatively spray and dig |
| 팩트 | `W2_soil_moves_to_ridge` | `no` |
| 팩트 | `W2_soil_displaced` | `no` |
| 팩트 | `W2_other_burial_principle` | `no` |
| 팩트 | `W2_weed_in_soil` | `no` |
| 카드 | `subject.type` | `apparatus` |
| 카드 | `form_factor` | `self_propelled_harvester` |
| 카드 | `power_source` | `battery_electric` |
| 카드 | `target_objects` | weeds |
| 카드 | `operating_environment` | `not_specified` |
| 이 문서 | 팩트 묶음 | E |

CN111802202A는 팩트 묶음 D에 들어간다. `W2_soil_displaced=yes`이고 `W2_weed_in_soil=no`다. 방법 C `outcome_match`는 `yes`이므로 「매몰 결과가 닫히지 않음」에 들어가지 않는다. 방법 C `reason`은 miscellaneous leaves를 흙에 넣고 다진다고 적었다. 팩트 `W2_weed`는 `no`다.

CN105746481A는 방법 C `outcome_match=unclear` 37건에 들어간다. 팩트는 `W2_soil_displaced=no`이므로 「흙은 움직이나」에 들어가지 않는다. 이 문서의 팩트 묶음은 E다. 방법 C `reason`은 dig가 있어 흙을 움직인다고 적었고, 팩트 `W2_soil_displaced`는 `no`다. 이 문서는 그 둘을 고치지 않고 저장된 값을 그대로 둔다.

E 1건은 CN105746481A다.

---

## 4. 구현

카드 칸 값을 그대로 센 표다. 동력·형태·작물·환경은 카드 값을 바꾸지 않았다. CN118120452A의 카드 `power_source`는 `human_power`다. 이전 원문 보정은 이 표에 넣지 않았다.

### 4.1 유형 `subject.type`

| 원래 표의 말 | 카드 `subject.type` | 건수 |
|---|---|---:|
| 장치 | `apparatus` | 49 |
| 방법 | `method` | 20 |
| 장치·방법 | `apparatus_and_method` | 4 |
| 합 |  | 73 |

### 4.2 형태 `form_factor`

| 원래 표의 말 | 카드 `form_factor` | 건수 |
|---|---|---:|
| 미확인 | `not_specified` | 26 |
| 트랙터 장착·견인 | `tractor_mounted_or_towed` | 18 |
| 승용 | `self_propelled_harvester` | 9 |
| 부품 | `component_only` | 9 |
| 보행 | `walk_behind_or_pushed` | 7 |
| 손도구 | `handheld_tool` | 4 |
| 합 |  | 73 |

### 4.3 동력 `power_source`

원래 표의 동력 칸은 아래처럼 카드 값을 묶은 것이다. `power_source`가 빈 배열인 2건은 미확인에 넣었다.

| 원래 표의 말 | 카드 `power_source` | 건수 |
|---|---|---:|
| 미확인 | `not_specified` | 39 |
| 미확인 | `(empty)` | 2 |
| 사람 힘 | `human_power` | 10 |
| 트랙터 | `tractor_pto_or_hydraulics` | 8 |
| 배터리 | `battery_electric` | 6 |
| 엔진 | `combustion_engine` | 5 |
| 혼합 | `human_power`, `tractor_pto_or_hydraulics` | 3 |
| 합 |  | 73 |

빈 배열 2건은 CN113243268A, CN106717181A다. 혼합 3건은 CN111345128A, KR20220035603A, CN109257960A다.

### 4.4 환경 `operating_environment`

| 원래 표의 말 | 카드 `operating_environment` | 건수 |
|---|---|---:|
| 노지 | `open_field` | 47 |
| 과수원 | `orchard` | 14 |
| 미확인 | `not_specified` | 9 |
| 기타 | `other` | 2 |
| 포도원 | `vineyard` | 1 |
| 합 |  | 73 |

### 4.5 작물 `target_objects`

`target_objects`는 닫힌 목록이 아니라 카드에 적힌 이름이다. 원래 구현 표는 작물 건수를 묶지 않았다. 특허별 값은 5절에 그대로 옮겼다. 빈 배열은 2건이다.

빈 배열: CN122477806A, DE202024000532U1.

---

## 5. 특허별 73행

관계별로 나눴다. 각 행의 값은 방법 C, 팩트, 카드에서 복사했다. 인용은 방법 C `evidence`다.

### 5.1 Direct 1건

| 특허 | `W2_relation` | `object_match` | `action_match` | `outcome_match` | `W2_weed` | `W2_soil_moves_to_ridge` | `W2_soil_displaced` | `W2_other_burial_principle` | `W2_weed_in_soil` | 팩트 묶음 | `subject.type` | `form_factor` | `power_source` | `target_objects` | `operating_environment` | 방법 C `evidence` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [CN106688347A](https://patents.google.com/patent/CN106688347A) | `direct` | yes | yes | yes | yes | yes | yes | no | no | A | `apparatus` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics | corn, sorghum | open_field | [P0033] throw a suitable amount of topsoil into the seedlings of the crops to suppress the weeds in the seedlings |

### 5.2 Substitute 22건

| 특허 | `W2_relation` | `object_match` | `action_match` | `outcome_match` | `W2_weed` | `W2_soil_moves_to_ridge` | `W2_soil_displaced` | `W2_other_burial_principle` | `W2_weed_in_soil` | 팩트 묶음 | `subject.type` | `form_factor` | `power_source` | `target_objects` | `operating_environment` | 방법 C `evidence` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [CN105659955A](https://patents.google.com/patent/CN105659955A) | `substitute` | yes | no | yes | yes | no | yes | yes | yes | B | `apparatus` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics | corn, sweet sorghum, straw, root stubble, weeds | open_field | [P0023] broken soil rotary tillage device 4 real tillage and by pulverize after stalk, root stubble, weeds are admixed in soil |
| [CN106717181A](https://patents.google.com/patent/CN106717181A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus` | `walk_behind_or_pushed` | (empty) | rice, weeds | open_field | [P0030] weeds cut by the weeding knife are rolled and buried in the mud by the weeding pedal |
| [CN107173021A](https://patents.google.com/patent/CN107173021A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `method` | `not_specified` | human_power | peaceful root of purple-flowered peuceds, mulberry tree | orchard | [C1] weeds and dry branches and fallen leaves is ploughed under in soil |
| [CN107896522A](https://patents.google.com/patent/CN107896522A) | `substitute` | yes | no | yes | yes | no | yes | yes | yes | B | `apparatus` | `walk_behind_or_pushed` | combustion_engine | weeds | not_specified | [C1] Weeds mixed with soil and buried |
| [CN108293762A](https://patents.google.com/patent/CN108293762A) | `substitute` | yes | no | yes | yes | no | no | no | yes | C | `method` | `not_specified` | not_specified | lotus root | open_field | [C1] the weeds pulled up is buried in the earth |
| [CN109287257A](https://patents.google.com/patent/CN109287257A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus` | `self_propelled_harvester` | not_specified | weeds, grass | open_field | [P0019] The weeds cut are nuzzled in soil<br>[P0019] then by way of compacting By soil compression, make weeds landfill in soil |
| [CN110741803A](https://patents.google.com/patent/CN110741803A) | `substitute` | yes | no | yes | yes | no | yes | yes | yes | B | `apparatus` | `component_only` | not_specified | farmland weeds | open_field | [P0018] timely mixes the cut and removed weeds with the turned soil in the farmland<br>[P0018] so that the weeds are buried in the soil deep layer |
| [CN111345128A](https://patents.google.com/patent/CN111345128A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus` | `not_specified` | human_power, tractor_pto_or_hydraulics | weeds, rice | not_specified | [P0023] the weeding cage 2 rolls the weeds between the rows into the soil |
| [CN111418295A](https://patents.google.com/patent/CN111418295A) | `substitute` | yes | no | yes | yes | no | yes | no | yes | C | `method` | `not_specified` | not_specified | camellia oleifera | orchard | [C1] burying weed and shrub around the ditch in the ditch<br>[C1] filling the dug soil and the peripheral surface soil into the ditch |
| [CN112088865A](https://patents.google.com/patent/CN112088865A) | `substitute` | yes | no | yes | yes | no | no | no | yes | C | `apparatus` | `component_only` | not_specified | grass, weeds | open_field | [P0013] grass pressing teeth further press the pulled grass into the soil |
| [CN112293392A](https://patents.google.com/patent/CN112293392A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus` | `component_only` | not_specified | rice, weeds | open_field | [C10] the weeding roller presses the weeds into the mud |
| [CN112470563A](https://patents.google.com/patent/CN112470563A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus` | `component_only` | not_specified | rice seedlings, weeds | orchard | [P0033] weeding wheel assembly pokes, buries and rolls weeds in the seedling field row |
| [CN112534983A](https://patents.google.com/patent/CN112534983A) | `substitute` | yes | no | yes | yes | no | yes | yes | yes | B | `apparatus` | `self_propelled_harvester` | battery_electric | soil, weeds | open_field | [P0016] the weeds are smashed and are mixed with the soil |
| [CN114097322A](https://patents.google.com/patent/CN114097322A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus_and_method` | `self_propelled_harvester` | battery_electric | rice | open_field | [C10] moves downward to crush the weeds between the transverse plants into the soil |
| [CN115251029A](https://patents.google.com/patent/CN115251029A) | `substitute` | yes | no | yes | yes | no | yes | yes | yes | B | `method` | `not_specified` | not_specified | spartina alterniflora | other | [C1] the dug-out deep soil covers the accumulated spartina alterniflora |
| [CN119032701B](https://patents.google.com/patent/CN119032701B) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus` | `self_propelled_harvester` | not_specified | rice | open_field | [C1] below of film-hanging roller (3) is provided with can imbed root stubble and straw grass pressing mechanism<br>[P0008] below of film roll is provided with the grass pressing mechanism that can bury root stubble and straw below the transplanting depth |
| [CN119121848A](https://patents.google.com/patent/CN119121848A) | `substitute` | yes | no | yes | yes | no | no | no | yes | C | `method` | `not_specified` | not_specified | spartina alterniflora | other | [P0042] the spartina alterniflora plants and root systems are deeply buried |
| [CN120266622A](https://patents.google.com/patent/CN120266622A) | `substitute` | yes | no | yes | yes | no | yes | yes | yes | B | `method` | `not_specified` | not_specified | soil, weeds, organic manure | open_field | [C1] uniformly and tightly cultivating the weeds under soil by using a wheat pressing machine |
| [CN120345408A](https://patents.google.com/patent/CN120345408A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus` | `not_specified` | not_specified | straw, weeds, soil | open_field | [P0015] straw or weeds left on the surface after being treated by the rotary cultivator can be pressed into soil |
| [KR20220035603A](https://patents.google.com/patent/KR20220035603A) | `substitute` | yes | no | yes | yes | no | no | yes | yes | B | `apparatus` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics, human_power | rice, weeds | open_field | [P0001] burying the weeds that grow between crops such as rice<br>[P0014] the rolling body rolls and buries the weeds |
| [US20230021925A1](https://patents.google.com/patent/US20230021925A1) | `substitute` | yes | no | yes | yes | no | no | no | yes | C | `apparatus` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics | rice seedlings, weeds | open_field | [P0005] burying weeds between plants by using the chopped weeds |
| [WO2022132975A1](https://patents.google.com/patent/WO2022132975A1) | `substitute` | yes | no | yes | yes | no | yes | yes | yes | B | `apparatus` | `tractor_mounted_or_towed` | not_specified | weeds, crops | open_field | [P0007] The cultivator shovel breaks up and overturns unwanted flora into the soil |

### 5.3 Partial 50건

| 특허 | `W2_relation` | `object_match` | `action_match` | `outcome_match` | `W2_weed` | `W2_soil_moves_to_ridge` | `W2_soil_displaced` | `W2_other_burial_principle` | `W2_weed_in_soil` | 팩트 묶음 | `subject.type` | `form_factor` | `power_source` | `target_objects` | `operating_environment` | 방법 C `evidence` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [CN105145081A](https://patents.google.com/patent/CN105145081A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `method` | `not_specified` | not_specified | cucurbit, lagenaria sicerariae, cucumber, wax gourd, pumpkin | open_field | [C1] adopt the Inter-tillage styles of loose surface layer soil to carry out surface tillage<br>[C1] late growth stage combines intertillage to plant base portion hilling |
| [CN105453728A](https://patents.google.com/patent/CN105453728A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `self_propelled_harvester` | battery_electric | weeds | orchard | [P0004] design one can weeding, loosen soil |
| [CN105746481A](https://patents.google.com/patent/CN105746481A) | `partial` | yes | incomplete | unclear | yes | no | no | no | no | E | `apparatus` | `self_propelled_harvester` | battery_electric | weeds | not_specified | [P0007] provide a kind of targeting that has concurrently and quantitatively spray and dig |
| [CN105874931A](https://patents.google.com/patent/CN105874931A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `walk_behind_or_pushed` | battery_electric | weeds | orchard | [P0020] 3rd power transmission shaft 19 drives wheel 13 rotation of hoing the fields |
| [CN106717420A](https://patents.google.com/patent/CN106717420A) | `partial` | yes | incomplete | yes | yes | no | yes | no | yes | C | `method` | `not_specified` | not_specified | passion fruit tree | not_specified | [C1] imbeds the weeds and the broken branches and fallen leaves<br>[C1] turns over Soil |
| [CN106912202A](https://patents.google.com/patent/CN106912202A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `handheld_tool` | human_power | weeds, soil | open_field | [P0028] shovels The soil for rising by 4 points of soil heaping board |
| [CN106954431A](https://patents.google.com/patent/CN106954431A) | `partial` | yes | incomplete | yes | yes | no | yes | yes | yes | B | `apparatus` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics | corn stalks, weeds | open_field | [C1] will be lateral middle by two after stalk and weeds chopping Collect<br>[P0014] beneficial to turn the cut soil wall down and bury the straw and weeds |
| [CN107079623A](https://patents.google.com/patent/CN107079623A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `handheld_tool` | combustion_engine | weeds, medicine, precious flowers and plants | open_field | [P0002] efficiency high that can loosen the soil again of weeding |
| [CN107182995A](https://patents.google.com/patent/CN107182995A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `self_propelled_harvester` | combustion_engine | weeds, leaves | not_specified | [C1] weeding ploughshare for weeding of breaking ground（5-5） |
| [CN107318405A](https://patents.google.com/patent/CN107318405A) | `partial` | yes | incomplete | yes | yes | no | yes | yes | yes | B | `method` | `not_specified` | human_power | sweet potato, pears | orchard | [C1] Turn over and bury green grass or young crops |
| [CN107493894A](https://patents.google.com/patent/CN107493894A) | `partial` | yes | incomplete | yes | yes | no | yes | yes | yes | B | `method` | `not_specified` | not_specified | potatoes, rubber trees | orchard | [C1] rubber planting platform and its protective belt in the rubber forest land will be deeply turned to bury the fallen leaves and weeds |
| [CN107667577A](https://patents.google.com/patent/CN107667577A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `walk_behind_or_pushed` | human_power | crops, fruits, vegetables, flowers | not_specified | [P0014] mainly solve the weeding and shallow tillage operations |
| [CN108012598A](https://patents.google.com/patent/CN108012598A) | `partial` | yes | incomplete | yes | yes | no | yes | yes | yes | B | `apparatus` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics | crop straw, weeds, soil | open_field | [P0013] The part of digging is by the stalk, undesirable root and soil of shallow-layer turn over dialling<br>[P0019] turned over by main plough again, is embedded in underground |
| [CN108496420A](https://patents.google.com/patent/CN108496420A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `handheld_tool` | human_power | grain seeds, weeds | not_specified | [P0001] a multi-purpose hoe with the functions of loosening soil, weeding and sowing |
| [CN108650900A](https://patents.google.com/patent/CN108650900A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | battery_electric | sweet potato | open_field | [P0006] loosen the soil on furrow is hoed up weeds |
| [CN108925152A](https://patents.google.com/patent/CN108925152A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `self_propelled_harvester` | combustion_engine | weed, soil | open_field | [P0006] spiral weeding knife quickly revolves Turn soil turning over weeding to both sides<br>[P0006] achievees the effect that ditch is repaired in weeding |
| [CN109257960A](https://patents.google.com/patent/CN109257960A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus_and_method` | `component_only` | human_power, tractor_pto_or_hydraulics | sweet potato, soybean, corn, rape | open_field | [C9] shovels soil, weeding, ridging by middle colter, left colter, right colter |
| [CN109511291A](https://patents.google.com/patent/CN109511291A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `walk_behind_or_pushed` | combustion_engine | weeds, soil | open_field | [P0013] forward-moving planer to cut into the soil under the surface, and the planed layer of soil moves |
| [CN109644706A](https://patents.google.com/patent/CN109644706A) | `partial` | yes | incomplete | yes | yes | no | no | no | yes | C | `method` | `not_specified` | human_power | tea tree | open_field | [C1] carries out digging for 8-10cm and buries grass as the place cultivated |
| [CN110140459A](https://patents.google.com/patent/CN110140459A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `not_specified` | not_specified | fruit tree | orchard | [C1] weeding knife of the loosen the soil knife and progress weeding processing |
| [CN110214660A](https://patents.google.com/patent/CN110214660A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `method` | `not_specified` | not_specified | root of purple-flowered peucedanum | open_field | [C1] whole soil is turned over again in mid or late Febuary next year |
| [CN110972578A](https://patents.google.com/patent/CN110972578A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | not_specified | potatoes | open_field | [P0011] utilizes earthing up sword assembly to cover soil on the ridge<br>[P0014] can complete soil loosening, weeding, topdressing and ridging operation in a potato field |
| [CN111802202A](https://patents.google.com/patent/CN111802202A) | `partial` | yes | incomplete | yes | no | no | yes | no | no | D | `method` | `not_specified` | not_specified | Chinese chives | open_field | [P0007] doping the miscellaneous leaves into soil and compacting<br>[C1] soil is turned at a depth of 2-3 cm |
| [CN111990143A](https://patents.google.com/patent/CN111990143A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `method` | `not_specified` | not_specified | walnuts, apples, pears, peaches | orchard | [C1] mechanically ploughing and weeding the soil to a depth of 10-15 cm |
| [CN112335495A](https://patents.google.com/patent/CN112335495A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `method` | `not_specified` | human_power | wild rhizoma atractylodis seeds, Atractylodes lancea L. | open_field | [C1] weeding and loosening soil frequently in the seedling stage |
| [CN112586136A](https://patents.google.com/patent/CN112586136A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics | potato | open_field | [P0022] the weed removing wheel removes weeds in the soil<br>[P0022] the ridge forming plate can ridge up the soil to complete ridge forming |
| [CN113243268A](https://patents.google.com/patent/CN113243268A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `method` | `not_specified` | (empty) | Bupleurum chinensis, radix bupleuri | orchard | [C1] use a rotary tiller to plough the soil, and weeding by ploughing |
| [CN113303046A](https://patents.google.com/patent/CN113303046A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | not_specified | straw, weeds, soil | open_field | [P0014] the two groups of soil-breaking stubble-burying wheel blades rotate to break soil<br>[C1] broken soil and bury stubble wheel piece |
| [CN113597996A](https://patents.google.com/patent/CN113597996A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus_and_method` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics | corn | open_field | [C1] deeply loosening and ridging by adopting a deeply loosening and ridging intertillage weeding plough |
| [CN113647240A](https://patents.google.com/patent/CN113647240A) | `partial` | yes | incomplete | yes | yes | no | yes | no | yes | C | `apparatus` | `self_propelled_harvester` | not_specified | leguminous weeds, alfalfa, clover | open_field | [P0004] finally the soil covering wheels bury the soil layer on the crushed weeds<br>[C1] the first plough body (304) is located behind the second plough body (305) for deep ploughing |
| [CN114793499A](https://patents.google.com/patent/CN114793499A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `component_only` | not_specified | soil, weeds, straw | open_field | [P0006] the furrow opener can deeply loosen and turn soil<br>[P0006] weeds in the middle of the ridge body can be pushed to two sides |
| [CN114846925A](https://patents.google.com/patent/CN114846925A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | not_specified | sweet potato | open_field | [P0031] weeds are separated from the side wall in a mode of turning over<br>[P0032] the soil breaking area of the plate- shaped cutter body 132 can be increased |
| [CN115316054A](https://patents.google.com/patent/CN115316054A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus_and_method` | `tractor_mounted_or_towed` | tractor_pto_or_hydraulics | grape vine | vineyard | [C10] covering soil outside the ditch through a soil covering device |
| [CN116472800A](https://patents.google.com/patent/CN116472800A) | `partial` | yes | incomplete | yes | yes | no | yes | no | yes | C | `apparatus` | `component_only` | not_specified | weeds, goosegrass | not_specified | [P0009] the knife assembly can perform cutting operation when pressing and burying weeds<br>[P0009] press the earth |
| [CN117501865A](https://patents.google.com/patent/CN117501865A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `component_only` | not_specified | high-stem crops | not_specified | [P0011] the soil digging weeding structure is driven to turn over<br>[C1] earth digging and weeding structure |
| [CN117501874A](https://patents.google.com/patent/CN117501874A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `not_specified` | not_specified | tea | orchard | [C1] rotary shaft is rotatably arranged in the cultivation shell, and a plurality of scarifiers |
| [CN117678417A](https://patents.google.com/patent/CN117678417A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | not_specified | weeds | open_field | [C1] three ditching knives (12) are arranged along the width direction<br>[C1] The soil covering plate (13) corresponding to the ditching knife (12) |
| [CN118120452A](https://patents.google.com/patent/CN118120452A) | `partial` | yes | incomplete | yes | yes | no | yes | no | yes | C | `apparatus` | `walk_behind_or_pushed` | human_power | tea trees, weeds, grass | orchard | [C1] soil covering mechanism for covering soil on weeds after weeding is completed |
| [CN118525714A](https://patents.google.com/patent/CN118525714A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `method` | `not_specified` | not_specified | Alternanthera philoxeroides, eclipta alba | open_field | [C1] deeply turning, flattening and finely crushing the alternanthera philoxeroides |
| [CN118661487A](https://patents.google.com/patent/CN118661487A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `walk_behind_or_pushed` | human_power | cabbage | open_field | [P0025] loosening shovels break and loosen the ground<br>[C1] loosening shovels |
| [CN120694013A](https://patents.google.com/patent/CN120694013A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | not_specified | cotton | open_field | [P0016] the ditches are filled and compacted through the burying mechanism, and meanwhile weeds are removed together |
| [CN121795165A](https://patents.google.com/patent/CN121795165A) | `partial` | yes | incomplete | yes | yes | no | yes | no | yes | C | `apparatus` | `not_specified` | not_specified | rice | orchard | [P0015] realize the triple functions of cutting, plucking and burying the weeds<br>[P0015] can fully flip the surface layer soil in the weeding process |
| [CN122477806A](https://patents.google.com/patent/CN122477806A) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | not_specified | (empty) | open_field | [C1] soil covering mechanism for filling soil and ridging after weeding |
| [CZ36480U1](https://patents.google.com/patent/CZ36480U1) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `tractor_mounted_or_towed` | not_specified | potatoes | open_field | [P0016] set of rotary shouldered stars or rotary shouldered discs, used for weaving, loosening and adjusting the sides<br>[P0016] shoulder blade for eliminating weeds at the bottom of the non-track furrow |
| [DE202024000532U1](https://patents.google.com/patent/DE202024000532U1) | `partial` | yes | incomplete | yes | yes | no | yes | no | yes | C | `apparatus` | `not_specified` | not_specified | (empty) | open_field | [P0002] the top layer and the weed layer of the first and second rows are at the bottom<br>[C1] push the soil deposited on the field level and the topsoil |
| [RU182865U1](https://patents.google.com/patent/RU182865U1) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `component_only` | not_specified | soil, weeds | open_field | [P0001] loosening the upper and rolling down the underlying soil layers |
| [RU2612440C1](https://patents.google.com/patent/RU2612440C1) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `method` | `not_specified` | not_specified | row crops, beans, soy | open_field | [C1] shift the top layer of soil into the protective zones with the simultaneous hilling |
| [RU2731983C1](https://patents.google.com/patent/RU2731983C1) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `apparatus` | `handheld_tool` | human_power | soil, weeds, fruit and berry bushes | orchard | [P0001] gardening tools for loosening the soil and combating weeds under fruit and berry bushes |
| [RU2734082C1](https://patents.google.com/patent/RU2734082C1) | `partial` | yes | incomplete | yes | yes | no | no | yes | yes | B | `method` | `not_specified` | not_specified | amaranth, clover of the annual Shabdar | open_field | [C1] after the emergence of seedlings, they are plowed into the soil |
| [RU2758517C1](https://patents.google.com/patent/RU2758517C1) | `partial` | yes | incomplete | unclear | yes | no | yes | no | no | D | `method` | `not_specified` | not_specified | row crops | open_field | [C1] top layer of soil is shifted from the surface of the row |

---

## 6. 이 표가 말하지 않는 것

- 작동 원리 이름 M1–M4
- 소농 요구 불일치 G1–G4
- 원문을 다시 읽고 카드·팩트·방법 C를 고친 값
- 확대 추론분
