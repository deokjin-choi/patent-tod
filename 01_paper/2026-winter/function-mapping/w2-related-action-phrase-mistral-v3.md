# W2 Related 73건: Mistral 기술 동작 추출 (예시 없는 프롬프트)

> 2026-12-24. 대상은 1차 W2 Related 73건이다. Direct 1, Substitute 22, Partial 50.
> 입력은 방법 C W2 `evidence.loc`와 `evidence.quote`만 사용했다.
> 모델은 로컬 Ollama `mistral:latest` (7.2B, Q4_K_M), 온도 0.
> 프롬프트: `04_src/weeding_card/prompts/w2_evidence_action_phrase.md` (예시 없음)
> 원본 JSON: `05_data/agri/w1-w3-cpc/w2_action_phrase/mistral_7b_v3/results.json`
> 이전 추출: [w2-related-action-phrase-mistral.md](w2-related-action-phrase-mistral.md), [w2-related-action-phrase-mistral-v2.md](w2-related-action-phrase-mistral-v2.md)
>
> 각 특허마다 영어 동작 구절 1개를 저장했다. 모델 출력을 고치지 않았다.
> `W2_relation`은 방법 C 값을 유지한다.

읽는 칸은 아래와 같다.

| 칸 | 내용 |
|---|---|
| 특허 | `google_id` |
| `W2_relation` | 방법 C의 Direct / Substitute / Partial |
| 기술 동작 | 예시 없는 프롬프트로 Mistral이 뽑은 영어 구절 1개 |
| 방법 C `evidence` | 추출에 넣은 `loc`와 `quote` |

완료: 73/73. 빈 출력 0건.

## Direct 1건

| 특허 | `W2_relation` | 기술 동작 | 방법 C `evidence` |
|---|---|---|---|
| [CN106688347A](https://patents.google.com/patent/CN106688347A) | `Direct` | Throw topsoil onto crop seedlings | [P0033] throw a suitable amount of topsoil into the seedlings of the crops to suppress the weeds in the seedlings |

## Substitute 22건

| 특허 | `W2_relation` | 기술 동작 | 방법 C `evidence` |
|---|---|---|---|
| [CN105659955A](https://patents.google.com/patent/CN105659955A) | `Substitute` | Mixes soil, stalks, roots, stubble, and weeds with rotary tillage device | [P0023] broken soil rotary tillage device 4 real tillage and by pulverize after stalk, root stubble, weeds are admixed in soil |
| [CN106717181A](https://patents.google.com/patent/CN106717181A) | `Substitute` | Weeds are rolled and buried with the weeding pedal | [P0030] weeds cut by the weeding knife are rolled and buried in the mud by the weeding pedal |
| [CN107173021A](https://patents.google.com/patent/CN107173021A) | `Substitute` | Plough under weeds, branches, and leaves in soil | [C1] weeds and dry branches and fallen leaves is ploughed under in soil |
| [CN107896522A](https://patents.google.com/patent/CN107896522A) | `Substitute` | Bury weeds in soil | [C1] Weeds mixed with soil and buried |
| [CN108293762A](https://patents.google.com/patent/CN108293762A) | `Substitute` | Bury weeds in earth | [C1] the weeds pulled up is buried in the earth |
| [CN109287257A](https://patents.google.com/patent/CN109287257A) | `Substitute` | Weeds are nuzzled into soil, and soil is compacted to create a weeds landfill | [P0019] The weeds cut are nuzzled in soil<br>[P0019] then by way of compacting By soil compression, make weeds landfill in soil |
| [CN110741803A](https://patents.google.com/patent/CN110741803A) | `Substitute` | Mixes weeds into turned soil (in farmland) | [P0018] timely mixes the cut and removed weeds with the turned soil in the farmland<br>[P0018] so that the weeds are buried in the soil deep layer |
| [CN111345128A](https://patents.google.com/patent/CN111345128A) | `Substitute` | Rolls weeds into soil with weeding cage | [P0023] the weeding cage 2 rolls the weeds between the rows into the soil |
| [CN111418295A](https://patents.google.com/patent/CN111418295A) | `Substitute` | Bury weeds and shrubs around the ditch; fill dug and peripheral soil into ditch | [C1] burying weed and shrub around the ditch in the ditch<br>[C1] filling the dug soil and the peripheral surface soil into the ditch |
| [CN112088865A](https://patents.google.com/patent/CN112088865A) | `Substitute` | Further press pulled grass into soil with grass-pressing teeth | [P0013] grass pressing teeth further press the pulled grass into the soil |
| [CN112293392A](https://patents.google.com/patent/CN112293392A) | `Substitute` | Presses weeds into mud (with weeding roller) | [C10] the weeding roller presses the weeds into the mud |
| [CN112470563A](https://patents.google.com/patent/CN112470563A) | `Substitute` | Pokes, buries, and rolls weeds in seedling field row | [P0033] weeding wheel assembly pokes, buries and rolls weeds in the seedling field row |
| [CN112534983A](https://patents.google.com/patent/CN112534983A) | `Substitute` | Smash weeds into soil | [P0016] the weeds are smashed and are mixed with the soil |
| [CN114097322A](https://patents.google.com/patent/CN114097322A) | `Substitute` | Crushes weeds downward into soil | [C10] moves downward to crush the weeds between the transverse plants into the soil |
| [CN115251029A](https://patents.google.com/patent/CN115251029A) | `Substitute` | Plants are buried in a dug-out hole with deep soil (Spartina alterniflora is covered) | [C1] the dug-out deep soil covers the accumulated spartina alterniflora |
| [CN119032701B](https://patents.google.com/patent/CN119032701B) | `Substitute` | Imbed root stubble and straw grass in film-hanging roller, press below transplanting depth in film roll | [C1] below of film-hanging roller (3) is provided with can imbed root stubble and straw grass pressing mechanism<br>[P0008] below of film roll is provided with the grass pressing mechanism that can bury root stubble and straw below the transplanting depth |
| [CN119121848A](https://patents.google.com/patent/CN119121848A) | `Substitute` | Deeply bury Spartina alterniflora plants and root systems | [P0042] the spartina alterniflora plants and root systems are deeply buried |
| [CN120266622A](https://patents.google.com/patent/CN120266622A) | `Substitute` | Press weeds with a wheat pressing machine | [C1] uniformly and tightly cultivating the weeds under soil by using a wheat pressing machine |
| [CN120345408A](https://patents.google.com/patent/CN120345408A) | `Substitute` | Press straw or weeds into soil | [P0015] straw or weeds left on the surface after being treated by the rotary cultivator can be pressed into soil |
| [KR20220035603A](https://patents.google.com/patent/KR20220035603A) | `Substitute` | Burying weeds between rice crops with a rolling body | [P0001] burying the weeds that grow between crops such as rice<br>[P0014] the rolling body rolls and buries the weeds |
| [US20230021925A1](https://patents.google.com/patent/US20230021925A1) | `Substitute` | Bury chopped weeds between plants | [P0005] burying weeds between plants by using the chopped weeds |
| [WO2022132975A1](https://patents.google.com/patent/WO2022132975A1) | `Substitute` | Turns and buries unwanted flora with cultivator shovel | [P0007] The cultivator shovel breaks up and overturns unwanted flora into the soil |

## Partial 50건

| 특허 | `W2_relation` | 기술 동작 | 방법 C `evidence` |
|---|---|---|---|
| [CN105145081A](https://patents.google.com/patent/CN105145081A) | `Partial` | Loosen soil (surface layer) for inter-tillage at late growth stage | [C1] adopt the Inter-tillage styles of loose surface layer soil to carry out surface tillage<br>[C1] late growth stage combines intertillage to plant base portion hilling |
| [CN105453728A](https://patents.google.com/patent/CN105453728A) | `Partial` | Loosen soil for weeding | [P0004] design one can weeding, loosen soil |
| [CN105746481A](https://patents.google.com/patent/CN105746481A) | `Partial` | Spray and dig targeting provided | [P0007] provide a kind of targeting that has concurrently and quantitatively spray and dig |
| [CN105874931A](https://patents.google.com/patent/CN105874931A) | `Partial` | Drives third power transmission shaft to rotate wheel 13 for hoing fields | [P0020] 3rd power transmission shaft 19 drives wheel 13 rotation of hoing the fields |
| [CN106717420A](https://patents.google.com/patent/CN106717420A) | `Partial` | Imbeds weeds, branches, and leaves into soil; Turns over soil | [C1] imbeds the weeds and the broken branches and fallen leaves<br>[C1] turns over Soil |
| [CN106912202A](https://patents.google.com/patent/CN106912202A) | `Partial` | Heap soil with shovel (by) 4 points | [P0028] shovels The soil for rising by 4 points of soil heaping board |
| [CN106954431A](https://patents.google.com/patent/CN106954431A) | `Partial` | Turns cut soil wall down; buries straw and weeds after chopping stalk and weeds | [C1] will be lateral middle by two after stalk and weeds chopping Collect<br>[P0014] beneficial to turn the cut soil wall down and bury the straw and weeds |
| [CN107079623A](https://patents.google.com/patent/CN107079623A) | `Partial` | Loosen soil (for weeding) | [P0002] efficiency high that can loosen the soil again of weeding |
| [CN107182995A](https://patents.google.com/patent/CN107182995A) | `Partial` | Plowshare weeds breaking ground | [C1] weeding ploughshare for weeding of breaking ground（5-5） |
| [CN107318405A](https://patents.google.com/patent/CN107318405A) | `Partial` | Turn over and bury green grass or young crops in soil | [C1] Turn over and bury green grass or young crops |
| [CN107493894A](https://patents.google.com/patent/CN107493894A) | `Partial` | Turn and bury fallen leaves and weeds with rubber planting platform and protective belt | [C1] rubber planting platform and its protective belt in the rubber forest land will be deeply turned to bury the fallen leaves and weeds |
| [CN107667577A](https://patents.google.com/patent/CN107667577A) | `Partial` | Perform weeding and shallow tillage operations | [P0014] mainly solve the weeding and shallow tillage operations |
| [CN108012598A](https://patents.google.com/patent/CN108012598A) | `Partial` | Turn over soil with a stalk plow, embed undesirable roots. | [P0013] The part of digging is by the stalk, undesirable root and soil of shallow-layer turn over dialling<br>[P0019] turned over by main plough again, is embedded in underground |
| [CN108496420A](https://patents.google.com/patent/CN108496420A) | `Partial` | Loosen soil with multi-purpose hoe, weed, and sow | [P0001] a multi-purpose hoe with the functions of loosening soil, weeding and sowing |
| [CN108650900A](https://patents.google.com/patent/CN108650900A) | `Partial` | Loosen soil allows hoeing of weeds | [P0006] loosen the soil on furrow is hoed up weeds |
| [CN108925152A](https://patents.google.com/patent/CN108925152A) | `Partial` | Revolves spiral weeding knife, turns over soil in weeding | [P0006] spiral weeding knife quickly revolves Turn soil turning over weeding to both sides<br>[P0006] achievees the effect that ditch is repaired in weeding |
| [CN109257960A](https://patents.google.com/patent/CN109257960A) | `Partial` | Shovels soil using middle, left, and right colters for weeding and ridging | [C9] shovels soil, weeding, ridging by middle colter, left colter, right colter |
| [CN109511291A](https://patents.google.com/patent/CN109511291A) | `Partial` | Forward-moving planer cuts into soil beneath surface | [P0013] forward-moving planer to cut into the soil under the surface, and the planed layer of soil moves |
| [CN109644706A](https://patents.google.com/patent/CN109644706A) | `Partial` | Buries grass 8-10cm deep | [C1] carries out digging for 8-10cm and buries grass as the place cultivated |
| [CN110140459A](https://patents.google.com/patent/CN110140459A) | `Partial` | Loosen soil with weeding knife | [C1] weeding knife of the loosen the soil knife and progress weeding processing |
| [CN110214660A](https://patents.google.com/patent/CN110214660A) | `Partial` | Turn over soil in mid or late February | [C1] whole soil is turned over again in mid or late Febuary next year |
| [CN110972578A](https://patents.google.com/patent/CN110972578A) | `Partial` | Covers soil with earthing up sword assembly [P0011]; Loosens, weeds, topdresses, and ridges soil [P0014] | [P0011] utilizes earthing up sword assembly to cover soil on the ridge<br>[P0014] can complete soil loosening, weeding, topdressing and ridging operation in a potato field |
| [CN111802202A](https://patents.google.com/patent/CN111802202A) | `Partial` | Dopes miscellaneous leaves into soil and compacts soil (2-3 cm deep) | [P0007] doping the miscellaneous leaves into soil and compacting<br>[C1] soil is turned at a depth of 2-3 cm |
| [CN111990143A](https://patents.google.com/patent/CN111990143A) | `Partial` | Ploughs and weeds soil to a depth of 10-15 cm | [C1] mechanically ploughing and weeding the soil to a depth of 10-15 cm |
| [CN112335495A](https://patents.google.com/patent/CN112335495A) | `Partial` | Weed and loosen soil frequently (in the seedling stage) | [C1] weeding and loosening soil frequently in the seedling stage |
| [CN112586136A](https://patents.google.com/patent/CN112586136A) | `Partial` | Wheel removes weeds from soil; plate forms ridges in soil | [P0022] the weed removing wheel removes weeds in the soil<br>[P0022] the ridge forming plate can ridge up the soil to complete ridge forming |
| [CN113243268A](https://patents.google.com/patent/CN113243268A) | `Partial` | Plow soil with a rotary tiller, weed by plowing | [C1] use a rotary tiller to plough the soil, and weeding by ploughing |
| [CN113303046A](https://patents.google.com/patent/CN113303046A) | `Partial` | Rotate soil-breaking stubble-burying wheel blades to break soil | [P0014] the two groups of soil-breaking stubble-burying wheel blades rotate to break soil<br>[C1] broken soil and bury stubble wheel piece |
| [CN113597996A](https://patents.google.com/patent/CN113597996A) | `Partial` | Deeply loosens and ridges with an intertillage weeding plow | [C1] deeply loosening and ridging by adopting a deeply loosening and ridging intertillage weeding plough |
| [CN113647240A](https://patents.google.com/patent/CN113647240A) | `Partial` | Buries soil layer on crushed weeds with soil covering wheels | [P0004] finally the soil covering wheels bury the soil layer on the crushed weeds<br>[C1] the first plough body (304) is located behind the second plough body (305) for deep ploughing |
| [CN114793499A](https://patents.google.com/patent/CN114793499A) | `Partial` | Deeply loosens and turns soil with furrow opener; pushes weeds to sides | [P0006] the furrow opener can deeply loosen and turn soil<br>[P0006] weeds in the middle of the ridge body can be pushed to two sides |
| [CN114846925A](https://patents.google.com/patent/CN114846925A) | `Partial` | Turn over weeds from side wall | [P0031] weeds are separated from the side wall in a mode of turning over<br>[P0032] the soil breaking area of the plate- shaped cutter body 132 can be increased |
| [CN115316054A](https://patents.google.com/patent/CN115316054A) | `Partial` | Soil covers outside the ditch via soil covering device | [C10] covering soil outside the ditch through a soil covering device |
| [CN116472800A](https://patents.google.com/patent/CN116472800A) | `Partial` | Press the knife assembly to cut and bury weeds | [P0009] the knife assembly can perform cutting operation when pressing and burying weeds<br>[P0009] press the earth |
| [CN117501865A](https://patents.google.com/patent/CN117501865A) | `Partial` | Drive structure to turn over soil | [P0011] the soil digging weeding structure is driven to turn over<br>[C1] earth digging and weeding structure |
| [CN117501874A](https://patents.google.com/patent/CN117501874A) | `Partial` | Rotate rotary shaft within cultivation shell, arrange scarifiers | [C1] rotary shaft is rotatably arranged in the cultivation shell, and a plurality of scarifiers |
| [CN117678417A](https://patents.google.com/patent/CN117678417A) | `Partial` | Ditching knives (12) are arranged along the width direction; soil covering plate (13) corresponds to each ditching knife (12) | [C1] three ditching knives (12) are arranged along the width direction<br>[C1] The soil covering plate (13) corresponding to the ditching knife (12) |
| [CN118120452A](https://patents.google.com/patent/CN118120452A) | `Partial` | Soil covers weeds (after weeding) | [C1] soil covering mechanism for covering soil on weeds after weeding is completed |
| [CN118525714A](https://patents.google.com/patent/CN118525714A) | `Partial` | Turns and flattens deeply, finely crushes alternanthera philoxeroides | [C1] deeply turning, flattening and finely crushing the alternanthera philoxeroides |
| [CN118661487A](https://patents.google.com/patent/CN118661487A) | `Partial` | Loosens ground with shovels | [P0025] loosening shovels break and loosen the ground<br>[C1] loosening shovels |
| [CN120694013A](https://patents.google.com/patent/CN120694013A) | `Partial` | Bury weeds in ditches using the burying mechanism | [P0016] the ditches are filled and compacted through the burying mechanism, and meanwhile weeds are removed together |
| [CN121795165A](https://patents.google.com/patent/CN121795165A) | `Partial` | Cut, pluck, and bury weeds; flip surface layer soil | [P0015] realize the triple functions of cutting, plucking and burying the weeds<br>[P0015] can fully flip the surface layer soil in the weeding process |
| [CN122477806A](https://patents.google.com/patent/CN122477806A) | `Partial` | Soil covers and ridges after weeding | [C1] soil covering mechanism for filling soil and ridging after weeding |
| [CZ36480U1](https://patents.google.com/patent/CZ36480U1) | `Partial` | Loosen and adjust sides with rotary shouldered stars/discs; eliminate weeds with shoulder blade (bottom of non-track furrow) | [P0016] set of rotary shouldered stars or rotary shouldered discs, used for weaving, loosening and adjusting the sides<br>[P0016] shoulder blade for eliminating weeds at the bottom of the non-track furrow |
| [DE202024000532U1](https://patents.google.com/patent/DE202024000532U1) | `Partial` | Push soil from field level and topsoil onto bottom of first and second rows' top and weed layers | [P0002] the top layer and the weed layer of the first and second rows are at the bottom<br>[C1] push the soil deposited on the field level and the topsoil |
| [RU182865U1](https://patents.google.com/patent/RU182865U1) | `Partial` | Loosen upper soil layers and roll down underlying soil | [P0001] loosening the upper and rolling down the underlying soil layers |
| [RU2612440C1](https://patents.google.com/patent/RU2612440C1) | `Partial` | Shift top layer of soil into protective zones with simultaneous hilling | [C1] shift the top layer of soil into the protective zones with the simultaneous hilling |
| [RU2731983C1](https://patents.google.com/patent/RU2731983C1) | `Partial` | Loosen soil with gardening tools under fruit and berry bushes | [P0001] gardening tools for loosening the soil and combating weeds under fruit and berry bushes |
| [RU2734082C1](https://patents.google.com/patent/RU2734082C1) | `Partial` | Plow seedlings into soil | [C1] after the emergence of seedlings, they are plowed into the soil |
| [RU2758517C1](https://patents.google.com/patent/RU2758517C1) | `Partial` | Shift top layer of soil from row surface | [C1] top layer of soil is shifted from the surface of the row |
