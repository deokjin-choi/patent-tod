# W2 Related 73건: 카드·팩트·C 세 층

> 2026-12-23. 대상은 1차 통합 추론의 W2 Related 73건이다. Direct 1, Substitute 22, Partial 50.
> 입력은 이미 있는 v5 카드, W2 팩트, 방법 C 결과다. 새 추론은 없다.
> 작동 원리 M1–M4와 불일치 G1–G4는 이 표에 넣지 않는다.
> 동력·형태·작물·환경은 카드 값을 그대로 옮긴다. 카드가 비면 미확인이다.
> CN118120452A의 카드 동력은 사람 힘이다. 이전 원문 보정(이동은 사람 힘, 작업은 유압·회전 구동)은 이 표에 넣지 않는다.
> 관계 이름은 방법 C의 대상·행위·결과와 청구 지지로 계산된 기존 값이다.

세 층은 다음과 같다.

| 층 | 출처 | 칸 |
|---|---|---|
| 수행 | 방법 C | 관계, 대상, 행위, 결과, C 인용 |
| 근거 | W2 팩트 | 잡초, 고랑 흙→두둑, 흙 이동, 다른 매몰 원리, 잡초가 흙 속 |
| 구현 | v5 카드 | 유형, 형태, 동력, 대상, 환경 |

팩트 묶음은 작동 원리 이름이 아니다. 같은 묶음 안에 복토, 풀기, 뒤집기, 눌러 묻기, 갈아 묻기가 같이 있을 수 있다.

## 1. 수행

| 관계 | 건수 | 대상 | 행위 | 결과 |
|---|---:|---|---|---|
| Direct | 1 | yes | yes | yes |
| Substitute | 22 | yes | no | yes |
| Partial | 13 | yes | incomplete | yes |
| Partial | 37 | yes | incomplete | unclear |

## 2. 근거

| 팩트 | yes |
|---|---:|
| W2_weed | 72 |
| W2_soil_moves_to_ridge | 1 |
| W2_soil_displaced | 56 |
| W2_other_burial_principle | 22 |
| W2_weed_in_soil | 34 |

| 팩트 묶음 | 건수 | Direct | Substitute | Partial |
|---|---:|---:|---:|---:|
| A 고랑 흙이 두둑으로 감 | 1 | 1 | 0 | 0 |
| B 다른 매몰 원리가 있고 잡초가 흙 속에 있음 | 22 | 0 | 17 | 5 |
| C 잡초는 흙 속에 있으나 매몰 원리 문장이 없음 | 12 | 0 | 5 | 7 |
| D 흙은 움직이나 매몰 결과가 닫히지 않음 | 37 | 0 | 0 | 37 |
| E 나머지 | 1 | 0 | 0 | 1 |

## 3. 구현

| 카드 칸 | 값 | 건수 |
|---|---|---:|
| 유형 | 장치 | 49 |
| 유형 | 방법 | 20 |
| 유형 | 장치·방법 | 4 |
| 형태 | 미확인 | 26 |
| 형태 | 트랙터 장착·견인 | 18 |
| 형태 | 승용형 | 9 |
| 형태 | 부품 | 9 |
| 형태 | 보행형 | 7 |
| 형태 | 손도구 | 4 |
| 동력 | 미확인 | 41 |
| 동력 | 사람 힘 | 10 |
| 동력 | 트랙터 | 8 |
| 동력 | 배터리 | 6 |
| 동력 | 엔진 | 5 |
| 동력 | 사람 힘·트랙터 | 2 |
| 동력 | 트랙터·사람 힘 | 1 |
| 환경 | 노지 | 47 |
| 환경 | 과수원 | 14 |
| 환경 | 미확인 | 9 |
| 환경 | 기타 | 2 |
| 환경 | 포도원 | 1 |

동력·형태가 미확인인 건은 소농에 맞는다는 뜻이 아니다.

## 4. 특허별 표

입력 JSON 순서를 관계별로 모았다. 팩트 칸의 이름은 짧게 적었다.

- 두둑: `W2_soil_moves_to_ridge`
- 흙이동: `W2_soil_displaced`
- 다른매몰: `W2_other_burial_principle`
- 흙속: `W2_weed_in_soil`

### Direct (1)

| 특허 | 대상 | 행위 | 결과 | 묶음 | 두둑 | 흙이동 | 다른매몰 | 흙속 | 유형 | 형태 | 동력 | 대상 작물 | 환경 | C 인용 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [CN106688347A](https://patents.google.com/patent/CN106688347A) | yes | yes | yes | A | yes | yes | no | no | 장치 | 트랙터 장착·견인 | 트랙터 | corn, sorghum | 노지 | [P0033] throw a suitable amount of topsoil into the seedlings of the crops to suppress the weed… |

### Substitute (22)

| 특허 | 대상 | 행위 | 결과 | 묶음 | 두둑 | 흙이동 | 다른매몰 | 흙속 | 유형 | 형태 | 동력 | 대상 작물 | 환경 | C 인용 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [CN106717181A](https://patents.google.com/patent/CN106717181A) | yes | no | yes | B | no | no | yes | yes | 장치 | 보행형 | 미확인 | rice, weeds | 노지 | [P0030] weeds cut by the weeding knife are rolled and buried in the mud by the weeding pedal |
| [CN114097322A](https://patents.google.com/patent/CN114097322A) | yes | no | yes | B | no | no | yes | yes | 장치·방법 | 승용형 | 배터리 | rice | 노지 | [C10] moves downward to crush the weeds between the transverse plants into the soil |
| [CN111345128A](https://patents.google.com/patent/CN111345128A) | yes | no | yes | B | no | no | yes | yes | 장치 | 미확인 | 사람 힘·트랙터 | weeds, rice | 미확인 | [P0023] the weeding cage 2 rolls the weeds between the rows into the soil |
| [KR20220035603A](https://patents.google.com/patent/KR20220035603A) | yes | no | yes | B | no | no | yes | yes | 장치 | 트랙터 장착·견인 | 트랙터·사람 힘 | rice, weeds | 노지 | [P0001] burying the weeds that grow between crops such as rice |
| [CN112470563A](https://patents.google.com/patent/CN112470563A) | yes | no | yes | B | no | no | yes | yes | 장치 | 부품 | 미확인 | rice seedlings, weeds | 과수원 | [P0033] weeding wheel assembly pokes, buries and rolls weeds in the seedling field row |
| [CN112293392A](https://patents.google.com/patent/CN112293392A) | yes | no | yes | B | no | no | yes | yes | 장치 | 부품 | 미확인 | rice, weeds | 노지 | [C10] the weeding roller presses the weeds into the mud |
| [CN112088865A](https://patents.google.com/patent/CN112088865A) | yes | no | yes | C | no | no | no | yes | 장치 | 부품 | 미확인 | grass, weeds | 노지 | [P0013] grass pressing teeth further press the pulled grass into the soil |
| [CN109287257A](https://patents.google.com/patent/CN109287257A) | yes | no | yes | B | no | no | yes | yes | 장치 | 승용형 | 미확인 | weeds, grass | 노지 | [P0019] The weeds cut are nuzzled in soil |
| [CN107896522A](https://patents.google.com/patent/CN107896522A) | yes | no | yes | B | no | yes | yes | yes | 장치 | 보행형 | 엔진 | weeds | 미확인 | [C1] Weeds mixed with soil and buried |
| [CN112534983A](https://patents.google.com/patent/CN112534983A) | yes | no | yes | B | no | yes | yes | yes | 장치 | 승용형 | 배터리 | soil, weeds | 노지 | [P0016] the weeds are smashed and are mixed with the soil |
| [WO2022132975A1](https://patents.google.com/patent/WO2022132975A1) | yes | no | yes | B | no | yes | yes | yes | 장치 | 트랙터 장착·견인 | 미확인 | weeds, crops | 노지 | [P0007] The cultivator shovel breaks up and overturns unwanted flora into the soil |
| [CN105659955A](https://patents.google.com/patent/CN105659955A) | yes | no | yes | B | no | yes | yes | yes | 장치 | 트랙터 장착·견인 | 트랙터 | corn, sweet sorghum, straw, root stubble, weeds | 노지 | [P0023] broken soil rotary tillage device 4 real tillage and by pulverize after stalk, root stu… |
| [CN110741803A](https://patents.google.com/patent/CN110741803A) | yes | no | yes | B | no | yes | yes | yes | 장치 | 부품 | 미확인 | farmland weeds | 노지 | [P0018] timely mixes the cut and removed weeds with the turned soil in the farmland |
| [CN120345408A](https://patents.google.com/patent/CN120345408A) | yes | no | yes | B | no | no | yes | yes | 장치 | 미확인 | 미확인 | straw, weeds, soil | 노지 | [P0015] straw or weeds left on the surface after being treated by the rotary cultivator can be … |
| [CN120266622A](https://patents.google.com/patent/CN120266622A) | yes | no | yes | B | no | yes | yes | yes | 방법 | 미확인 | 미확인 | soil, weeds, organic manure | 노지 | [C1] uniformly and tightly cultivating the weeds under soil by using a wheat pressing machine |
| [CN107173021A](https://patents.google.com/patent/CN107173021A) | yes | no | yes | B | no | no | yes | yes | 방법 | 미확인 | 사람 힘 | peaceful root of purple-flowered peuceds, mulberry tree | 과수원 | [C1] weeds and dry branches and fallen leaves is ploughed under in soil |
| [CN119121848A](https://patents.google.com/patent/CN119121848A) | yes | no | yes | C | no | no | no | yes | 방법 | 미확인 | 미확인 | spartina alterniflora | 기타 | [P0042] the spartina alterniflora plants and root systems are deeply buried |
| [CN115251029A](https://patents.google.com/patent/CN115251029A) | yes | no | yes | B | no | yes | yes | yes | 방법 | 미확인 | 미확인 | spartina alterniflora | 기타 | [C1] the dug-out deep soil covers the accumulated spartina alterniflora |
| [CN111418295A](https://patents.google.com/patent/CN111418295A) | yes | no | yes | C | no | yes | no | yes | 방법 | 미확인 | 미확인 | camellia oleifera | 과수원 | [C1] burying weed and shrub around the ditch in the ditch |
| [CN108293762A](https://patents.google.com/patent/CN108293762A) | yes | no | yes | C | no | no | no | yes | 방법 | 미확인 | 미확인 | lotus root | 노지 | [C1] the weeds pulled up is buried in the earth |
| [US20230021925A1](https://patents.google.com/patent/US20230021925A1) | yes | no | yes | C | no | no | no | yes | 장치 | 트랙터 장착·견인 | 트랙터 | rice seedlings, weeds | 노지 | [P0005] burying weeds between plants by using the chopped weeds |
| [CN119032701B](https://patents.google.com/patent/CN119032701B) | yes | no | yes | B | no | no | yes | yes | 장치 | 승용형 | 미확인 | rice | 노지 | [C1] below of film-hanging roller (3) is provided with can imbed root stubble and straw gras… |

### Partial (50)

| 특허 | 대상 | 행위 | 결과 | 묶음 | 두둑 | 흙이동 | 다른매몰 | 흙속 | 유형 | 형태 | 동력 | 대상 작물 | 환경 | C 인용 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [CN118120452A](https://patents.google.com/patent/CN118120452A) | yes | incomplete | yes | C | no | yes | no | yes | 장치 | 보행형 | 사람 힘 | tea trees, weeds, grass | 과수원 | [C1] soil covering mechanism for covering soil on weeds after weeding is completed |
| [CN110972578A](https://patents.google.com/patent/CN110972578A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 미확인 | potatoes | 노지 | [P0011] utilizes earthing up sword assembly to cover soil on the ridge |
| [CN122477806A](https://patents.google.com/patent/CN122477806A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 미확인 | 미확인 | 노지 | [C1] soil covering mechanism for filling soil and ridging after weeding |
| [CN112586136A](https://patents.google.com/patent/CN112586136A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 트랙터 | potato | 노지 | [P0022] the weed removing wheel removes weeds in the soil |
| [CN113597996A](https://patents.google.com/patent/CN113597996A) | yes | incomplete | unclear | D | no | yes | no | no | 장치·방법 | 트랙터 장착·견인 | 트랙터 | corn | 노지 | [C1] deeply loosening and ridging by adopting a deeply loosening and ridging intertillage we… |
| [CN109257960A](https://patents.google.com/patent/CN109257960A) | yes | incomplete | unclear | D | no | yes | no | no | 장치·방법 | 부품 | 사람 힘·트랙터 | sweet potato, soybean, corn, rape | 노지 | [C9] shovels soil, weeding, ridging by middle colter, left colter, right colter |
| [CN105145081A](https://patents.google.com/patent/CN105145081A) | yes | incomplete | unclear | D | no | yes | no | no | 방법 | 미확인 | 미확인 | cucurbit, lagenaria sicerariae, cucumber, wax gourd, pumpkin | 노지 | [C1] adopt the Inter-tillage styles of loose surface layer soil to carry out surface tillage |
| [RU2612440C1](https://patents.google.com/patent/RU2612440C1) | yes | incomplete | unclear | D | no | yes | no | no | 방법 | 미확인 | 미확인 | row crops, beans, soy | 노지 | [C1] shift the top layer of soil into the protective zones with the simultaneous hilling |
| [RU2758517C1](https://patents.google.com/patent/RU2758517C1) | yes | incomplete | unclear | D | no | yes | no | no | 방법 | 미확인 | 미확인 | row crops | 노지 | [C1] top layer of soil is shifted from the surface of the row |
| [CN115316054A](https://patents.google.com/patent/CN115316054A) | yes | incomplete | unclear | D | no | yes | no | no | 장치·방법 | 트랙터 장착·견인 | 트랙터 | grape vine | 포도원 | [C10] covering soil outside the ditch through a soil covering device |
| [CN117678417A](https://patents.google.com/patent/CN117678417A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 미확인 | weeds | 노지 | [C1] three ditching knives (12) are arranged along the width direction |
| [CN120694013A](https://patents.google.com/patent/CN120694013A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 미확인 | cotton | 노지 | [P0016] the ditches are filled and compacted through the burying mechanism, and meanwhile weeds… |
| [CN106912202A](https://patents.google.com/patent/CN106912202A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 손도구 | 사람 힘 | weeds, soil | 노지 | [P0028] shovels The soil for rising by 4 points of soil heaping board |
| [CN108925152A](https://patents.google.com/patent/CN108925152A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 승용형 | 엔진 | weed, soil | 노지 | [P0006] spiral weeding knife quickly revolves Turn soil turning over weeding to both sides |
| [DE202024000532U1](https://patents.google.com/patent/DE202024000532U1) | yes | incomplete | yes | C | no | yes | no | yes | 장치 | 미확인 | 미확인 | 미확인 | 노지 | [P0002] the top layer and the weed layer of the first and second rows are at the bottom |
| [CN121795165A](https://patents.google.com/patent/CN121795165A) | yes | incomplete | yes | C | no | yes | no | yes | 장치 | 미확인 | 미확인 | rice | 과수원 | [P0015] realize the triple functions of cutting, plucking and burying the weeds |
| [CN116472800A](https://patents.google.com/patent/CN116472800A) | yes | incomplete | yes | C | no | yes | no | yes | 장치 | 부품 | 미확인 | weeds, goosegrass | 미확인 | [P0009] the knife assembly can perform cutting operation when pressing and burying weeds |
| [RU2734082C1](https://patents.google.com/patent/RU2734082C1) | yes | incomplete | yes | B | no | no | yes | yes | 방법 | 미확인 | 미확인 | amaranth, clover of the annual Shabdar | 노지 | [C1] after the emergence of seedlings, they are plowed into the soil |
| [CN106717420A](https://patents.google.com/patent/CN106717420A) | yes | incomplete | yes | C | no | yes | no | yes | 방법 | 미확인 | 미확인 | passion fruit tree | 미확인 | [C1] imbeds the weeds and the broken branches and fallen leaves |
| [CN106954431A](https://patents.google.com/patent/CN106954431A) | yes | incomplete | yes | B | no | yes | yes | yes | 장치 | 트랙터 장착·견인 | 트랙터 | corn stalks, weeds | 노지 | [C1] will be lateral middle by two after stalk and weeds chopping Collect |
| [CN107318405A](https://patents.google.com/patent/CN107318405A) | yes | incomplete | yes | B | no | yes | yes | yes | 방법 | 미확인 | 사람 힘 | sweet potato, pears | 과수원 | [C1] Turn over and bury green grass or young crops |
| [CN107493894A](https://patents.google.com/patent/CN107493894A) | yes | incomplete | yes | B | no | yes | yes | yes | 방법 | 미확인 | 미확인 | potatoes, rubber trees | 과수원 | [C1] rubber planting platform and its protective belt in the rubber forest land will be deep… |
| [CN108012598A](https://patents.google.com/patent/CN108012598A) | yes | incomplete | yes | B | no | yes | yes | yes | 장치 | 트랙터 장착·견인 | 트랙터 | crop straw, weeds, soil | 노지 | [P0013] The part of digging is by the stalk, undesirable root and soil of shallow-layer turn ov… |
| [CN109644706A](https://patents.google.com/patent/CN109644706A) | yes | incomplete | yes | C | no | no | no | yes | 방법 | 미확인 | 사람 힘 | tea tree | 노지 | [C1] carries out digging for 8-10cm and buries grass as the place cultivated |
| [CN113303046A](https://patents.google.com/patent/CN113303046A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 미확인 | straw, weeds, soil | 노지 | [P0014] the two groups of soil-breaking stubble-burying wheel blades rotate to break soil |
| [CN113647240A](https://patents.google.com/patent/CN113647240A) | yes | incomplete | yes | C | no | yes | no | yes | 장치 | 승용형 | 미확인 | leguminous weeds, alfalfa, clover | 노지 | [P0004] finally the soil covering wheels bury the soil layer on the crushed weeds |
| [CN108496420A](https://patents.google.com/patent/CN108496420A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 손도구 | 사람 힘 | grain seeds, weeds | 미확인 | [P0001] a multi-purpose hoe with the functions of loosening soil, weeding and sowing |
| [RU2731983C1](https://patents.google.com/patent/RU2731983C1) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 손도구 | 사람 힘 | soil, weeds, fruit and berry bushes | 과수원 | [P0001] gardening tools for loosening the soil and combating weeds under fruit and berry bushes |
| [CN107079623A](https://patents.google.com/patent/CN107079623A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 손도구 | 엔진 | weeds, medicine, precious flowers and plants | 노지 | [P0002] efficiency high that can loosen the soil again of weeding |
| [CN118661487A](https://patents.google.com/patent/CN118661487A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 보행형 | 사람 힘 | cabbage | 노지 | [P0025] loosening shovels break and loosen the ground |
| [CN107667577A](https://patents.google.com/patent/CN107667577A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 보행형 | 사람 힘 | crops, fruits, vegetables, flowers | 미확인 | [P0014] mainly solve the weeding and shallow tillage operations |
| [CN112335495A](https://patents.google.com/patent/CN112335495A) | yes | incomplete | unclear | D | no | yes | no | no | 방법 | 미확인 | 사람 힘 | wild rhizoma atractylodis seeds, Atractylodes lancea L. | 노지 | [C1] weeding and loosening soil frequently in the seedling stage |
| [CN109511291A](https://patents.google.com/patent/CN109511291A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 보행형 | 엔진 | weeds, soil | 노지 | [P0013] forward-moving planer to cut into the soil under the surface, and the planed layer of s… |
| [CN105874931A](https://patents.google.com/patent/CN105874931A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 보행형 | 배터리 | weeds | 과수원 | [P0020] 3rd power transmission shaft 19 drives wheel 13 rotation of hoing the fields |
| [CN105453728A](https://patents.google.com/patent/CN105453728A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 승용형 | 배터리 | weeds | 과수원 | [P0004] design one can weeding, loosen soil |
| [CN108650900A](https://patents.google.com/patent/CN108650900A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 배터리 | sweet potato | 노지 | [P0006] loosen the soil on furrow is hoed up weeds |
| [CN114846925A](https://patents.google.com/patent/CN114846925A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 미확인 | sweet potato | 노지 | [P0031] weeds are separated from the side wall in a mode of turning over |
| [CZ36480U1](https://patents.google.com/patent/CZ36480U1) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 트랙터 장착·견인 | 미확인 | potatoes | 노지 | [P0016] set of rotary shouldered stars or rotary shouldered discs, used for weaving, loosening … |
| [CN117501865A](https://patents.google.com/patent/CN117501865A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 부품 | 미확인 | high-stem crops | 미확인 | [P0011] the soil digging weeding structure is driven to turn over |
| [CN114793499A](https://patents.google.com/patent/CN114793499A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 부품 | 미확인 | soil, weeds, straw | 노지 | [P0006] the furrow opener can deeply loosen and turn soil |
| [RU182865U1](https://patents.google.com/patent/RU182865U1) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 부품 | 미확인 | soil, weeds | 노지 | [P0001] loosening the upper and rolling down the underlying soil layers |
| [CN107182995A](https://patents.google.com/patent/CN107182995A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 승용형 | 엔진 | weeds, leaves | 미확인 | [C1] weeding ploughshare for weeding of breaking ground（5-5） |
| [CN117501874A](https://patents.google.com/patent/CN117501874A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 미확인 | 미확인 | tea | 과수원 | [C1] rotary shaft is rotatably arranged in the cultivation shell, and a plurality of scarifiers |
| [CN105746481A](https://patents.google.com/patent/CN105746481A) | yes | incomplete | unclear | E | no | no | no | no | 장치 | 승용형 | 배터리 | weeds | 미확인 | [P0007] provide a kind of targeting that has concurrently and quantitatively spray and dig |
| [CN113243268A](https://patents.google.com/patent/CN113243268A) | yes | incomplete | unclear | D | no | yes | no | no | 방법 | 미확인 | 미확인 | Bupleurum chinensis, radix bupleuri | 과수원 | [C1] use a rotary tiller to plough the soil, and weeding by ploughing |
| [CN118525714A](https://patents.google.com/patent/CN118525714A) | yes | incomplete | unclear | D | no | yes | no | no | 방법 | 미확인 | 미확인 | Alternanthera philoxeroides, eclipta alba | 노지 | [C1] deeply turning, flattening and finely crushing the alternanthera philoxeroides |
| [CN110140459A](https://patents.google.com/patent/CN110140459A) | yes | incomplete | unclear | D | no | yes | no | no | 장치 | 미확인 | 미확인 | fruit tree | 과수원 | [C1] weeding knife of the loosen the soil knife and progress weeding processing |
| [CN110214660A](https://patents.google.com/patent/CN110214660A) | yes | incomplete | unclear | D | no | yes | no | no | 방법 | 미확인 | 미확인 | root of purple-flowered peucedanum | 노지 | [C1] whole soil is turned over again in mid or late Febuary next year |
| [CN111802202A](https://patents.google.com/patent/CN111802202A) | yes | incomplete | yes | D | no | yes | no | no | 방법 | 미확인 | 미확인 | Chinese chives | 노지 | [P0007] doping the miscellaneous leaves into soil and compacting |
| [CN111990143A](https://patents.google.com/patent/CN111990143A) | yes | incomplete | unclear | D | no | yes | no | no | 방법 | 미확인 | 미확인 | walnuts, apples, pears, peaches | 과수원 | [C1] mechanically ploughing and weeding the soil to a depth of 10-15 cm |

## 5. 읽기

- Direct 1건만 고랑 흙이 두둑으로 간다.
- Substitute 22건은 행위가 no이고 결과가 yes다. 그중 17건은 다른 매몰 원리 문장이 있고, 5건은 흙속 결과만 있다.
- Partial 50건 가운데 결과 yes는 13건, 결과 unclear는 37건이다.
- 묶음 D 37건이 Related에서 가장 크다. 결과 unclear인 Partial 37건 가운데 36건이 묶음 D이고, CN105746481A 1건은 묶음 E다.
- `W2_weed`가 yes가 아닌 건은 CN111802202A이다.
- 형태 미확인 26건, 동력 미확인 41건이다.
