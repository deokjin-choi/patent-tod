# W2 Related 73건 관련 기능 action_phrase 군집 기술현황

> 2026-12-26. 대상은 W2 Related 73건에서 Facts와 Method C에 연결된 기능 129개다. 임베딩 입력은 카드 `evidence.quote`에서 뽑은 `action_phrase`다. 관련 기능의 기존 Evidence 군집은 `w2-evidence-cluster-relevant.md`에 있다.
> 임베딩 입력은 `action_phrase`만 사용했다. action_phrase는 Gemma가 `evidence.quote`만 보고 만든 동작 구절이다. 기존 `means`는 군집 입력에 넣지 않았다.
> 임베딩 모델은 로컬 캐시 `sentence-transformers/all-mpnet-base-v2`이다.
> action_phrase 추출과 군집 명명에 Mac Studio `gemma4:31b-it-q4_K_M`을 호출했다. 온도 0, think 끔.
> 원본 카드·팩트·방법 C는 수정하지 않았다. 산출은 `05_data/agri/w1-w3-cpc/w2_evidence_cluster_action_phrase/`에 있다.

작동 방식은 action_phrase 군집의 공통 특성을 Gemma가 명명한 값이다. 기술동작은 군집 중심에 가까운 action_phrase이고, 대표 구현 수단은 그 대표 기능의 기존 `means`다.

## 1. 데이터

- 특허 73건, 기능 129개, 군집 단위 124개
- 같은 특허 안에서 action_phrase가 같으면 군집화에서는 한 단위로 두고, 원래 기능과의 연결은 유지했다.
- 희소 기술과 이상치는 삭제하지 않았다.
- 선정 기능 129개. Facts 연결 121개, Method C 연결 98개, 양쪽 90개.
- 카드 role은 main 110개, auxiliary 19개다.
- action_phrase status: ok 122개, no_action 7개, unclear 0개.
- 선정 규칙: Facts W2 키 5개의 채택 `function_id`와, Method C W2 인용이 카드 기능 인용과 같거나 12자 이상 포함되는 기능의 합집합.

## 2. 군집화 방법 비교

선정: `hac_complete` / distance_threshold=0.55. 군집 수 33, Silhouette 0.146, 평균 군집 내 유사도 0.611, 미분류 0, 안정성 ARI 0.659.
자동 점수 1위는 `hac_complete` / distance_threshold=0.55 였다. 대표 action_phrase를 읽은 뒤에도 이 방법을 유지했다.
자동 점수 1위는 hac_complete distance_threshold=0.55 이다. 대표 action_phrase를 읽으면 매몰, 구름·압입 매몰, 구거 충진, 두둑 형성, 흙 풀기·쇄토, 뿌리 절단이 갈린다. 같은 complete linkage에서 임계값 0.60은 일반 제초 구절과 줄 사이 작업을 다시 붙인다. 0.65는 두둑 형성을 토양 반전 군집에 넣고, 쇄토·압입을 경운·제초 군집에 넣는다. 0.50은 단독 군집이 13개로 늘어 대표 구절을 읽기 어렵다. 그래서 자동 점수 1위를 그대로 선정했다. 희소 사례와 단독 군집은 삭제하지 않았다.

| 방법 | 파라미터 | 군집 수 | Silhouette | 평균 군집 내 유사도 | 미분류 수 | 안정성 | 선정 여부 |
|---|---|---|---|---|---|---|---|
| hac_complete | distance_threshold=0.55 | 33 | 0.146 | 0.611 | 0 | 0.659 | 선정 |
| hac_complete | distance_threshold=0.5 | 41 | 0.156 | 0.643 | 0 | 0.603 |  |
| hac_complete | distance_threshold=0.6 | 28 | 0.132 | 0.585 | 0 | 0.653 |  |
| hac_complete | distance_threshold=0.65 | 22 | 0.110 | 0.565 | 0 | 0.563 |  |
| kmeans | k=18 | 18 | 0.116 | 0.593 | 0 | 0.429 |  |
| hac_complete | distance_threshold=0.45 | 50 | 0.159 | 0.670 | 0 | 0.509 |  |
| kmeans | k=28 | 28 | 0.110 | 0.600 | 0 | 0.438 |  |
| kmeans | k=24 | 24 | 0.125 | 0.604 | 0 | 0.382 |  |
| kmeans | k=8 | 8 | 0.107 | 0.530 | 0 | 0.518 |  |
| hac_average | distance_threshold=0.5 | 29 | 0.101 | 0.600 | 0 | 0.490 |  |
| hac_average | distance_threshold=0.45 | 42 | 0.116 | 0.647 | 0 | 0.409 |  |
| kmeans | k=20 | 20 | 0.109 | 0.573 | 0 | 0.343 |  |

전체 비교표: `03_cluster_method_compare.csv`.

![complete linkage dendrogram](w2-evidence-cluster-action-phrase-figures/dendrogram_hac_complete.png)

![average linkage dendrogram](w2-evidence-cluster-action-phrase-figures/dendrogram_hac_average.png)

![cluster sizes](w2-evidence-cluster-action-phrase-figures/cluster_sizes.png)

![PCA](w2-evidence-cluster-action-phrase-figures/pca_clusters.png)


## 3. 군집별 대표 action_phrase와 명명

| cluster_id | 기능 수 | 고유 특허 수 | 작동 방식 | 대표 action_phrase | 중심 유사도 | coherence |
|---|---|---|---|---|---|---|
| C01 | 13 | 13 | 잡초 토양 매립 | bury weeds in the soil deep layer | 0.895 | high |
| C02 | 15 | 12 | 토양 중쇄 | cut weeds and loosen the soil | 0.926 | high |
| C03 | 9 | 7 | 토양층 롤링 및 평탄화 | loosen upper and roll down underlying soil layers, level its surface | 0.874 | high |
| C04 | 8 | 8 | 잡초 토양 매립 | cut, press and bury weeds | 0.891 | high |
| C05 | 7 | 7 | 토양 파쇄 및 반전 | loosen the soil | 0.936 | high |
| C06 | 6 | 4 | 도랑 매립 및 다짐 | fill and compact ditches and remove weeds | 0.907 | high |
| C07 | 6 | 6 | 기계적 잡초 교란 | chop and turn up the surface layer between the rows of crops to remove the weeds | 0.888 | medium |
| C08 | 5 | 3 | 식물 잔해의 분쇄 및 토양 압입 | pulverize root stubble and weeds | 0.852 | high |
| C09 | 5 | 5 | 잡초 변위 및 제거 | separate weeds from the side wall in a mode of turning over | 0.827 | medium |
| C10 | 5 | 4 | 토양 성형(배토) | fill soil and ridge after weeding | 0.888 | high |
| C11 | 4 | 4 | 잡초 뿌리 절단 및 제거 | cut and nuzzle weeds in soil | 0.914 | high |
| C12 | 4 | 4 | 짚 및 잡초 토양 혼입 | press straw or weeds into soil | 0.862 | medium |
| C13 | 4 | 3 | 식물을 토양 속으로 매립 및 전도 | deep soil covers the accumulated spartina alterniflora | 0.900 | high |
| C14 | 4 | 4 | 토양 굴착 및 매립 | shovel soil in the front | 0.870 | high |
| C15 | 4 | 3 | 경운 | carry out deep rotary tillage | 0.901 | high |
| C16 | 3 | 3 | 토양 반전 및 매립 | turn over and embed in underground | 0.859 | high |
| C17 | 3 | 3 | 지면 파쇄 및 경운 | weeding of breaking ground | 0.877 | medium |
| C18 | 2 | 1 | 회전축 회전 | tea garden cultivation mechanism comprises a cultivation driving assembly, a weeding assembly, a region detection frame and a detector | 0.872 | medium |
| C19 | 2 | 2 | 잔디 절단 | cut grass through the grass cutting support structure | 0.889 | high |
| C20 | 2 | 1 | 구거 나이프 및 토양 피복판 배치 | soil covering plate corresponding to the ditching knife | 0.877 | high |
| C21 | 2 | 2 | 토양 반전 및 매립 | turn over soil, remove grass and clap soil to basal dressing | 0.914 | high |
| C22 | 2 | 2 | 얕은 토양 반전 및 절단 | intertillage to plant base portion hilling | 0.852 | medium |
| C23 | 2 | 2 | 묘목 위로 흙을 덮어씌우는 쟁기질 및 투척 | plow seedlings into the soil | 0.892 | high |
| C24 | 2 | 2 | 토양 파쇄 및 이랑 형성 | deeply loosen and ridge | 0.857 | high |
| C25 | 2 | 2 | 토양 뒤집기 | turn soil turning over weeding to both sides | 0.904 | high |
| C26 | 1 | 1 | 심토 반전 | deeply turn rubber planting platform and its protective belt in the rubber forest land | 1.000 | high |
| C27 | 1 | 1 | 분무 및 굴착 | spray and dig | 1.000 | high |
| C28 | 1 | 1 | 호미질 | hoing the fields | 1.000 | high |
| C29 | 1 | 1 | 플라우 바디의 순차적 배치 | first plough body is located behind the second plough body for deep ploughing | 1.000 | high |
| C30 | 1 | 1 | 축 방향 회전 및 토양 가압 | rotate around the axial direction of body and press the earth | 1.000 | high |
| C31 | 1 | 1 | 절단 어셈블리의 순차적 배치 | cutting assembly is sequentially arranged at the bottom surface | 1.000 | high |
| C32 | 1 | 1 | 반전, 압착 및 분쇄 | deeply turning, flattening and finely crushing the alternanthera philoxeroides | 1.000 | high |
| C33 | 1 | 1 | 식별 불가 | weed more thoroughly | 1.000 | low |

## 4. 작동 방식별 기술현황

| 작동 방식 | 대표 기술동작 | 대표 구현 수단 | 대표 특허 | 특허 수 | 비중 |
|---|---|---|---|---|---|
| 잡초 토양 매립 | bury weeds in the soil deep layer | dig mechanism | CN110741803A | 13 | 17.8% |
| 토양 중쇄 | cut weeds and loosen the soil | not_specified | RU2612440C1 | 12 | 16.4% |
| 잡초 토양 매립 | cut, press and bury weeds | knife blade | CN116472800A | 8 | 11.0% |
| 토양층 롤링 및 평탄화 | loosen upper and roll down underlying soil layers, level its surface | working body made in the form of a ring | RU182865U1 | 7 | 9.6% |
| 토양 파쇄 및 반전 | loosen the soil | rotary tillage soil loosening device | CN110972578A | 7 | 9.6% |
| 기계적 잡초 교란 | chop and turn up the surface layer between the rows of crops to remove the weeds | cutter head with blades | CN106688347A | 6 | 8.2% |
| 잡초 변위 및 제거 | separate weeds from the side wall in a mode of turning over | ridge-side weeding cutter group | CN114846925A | 5 | 6.9% |
| 도랑 매립 및 다짐 | fill and compact ditches and remove weeds | burying mechanism | CN120694013A | 4 | 5.5% |
| 토양 성형(배토) | fill soil and ridge after weeding | soil covering mechanism | CN122477806A | 4 | 5.5% |
| 잡초 뿌리 절단 및 제거 | cut and nuzzle weeds in soil | weeds Ya Cha mechanism | CN109287257A | 4 | 5.5% |
| 짚 및 잡초 토양 혼입 | press straw or weeds into soil | grass burying assembly | CN120345408A | 4 | 5.5% |
| 토양 굴착 및 매립 | shovel soil in the front | front shovel | CN112534983A | 4 | 5.5% |
| 식물 잔해의 분쇄 및 토양 압입 | pulverize root stubble and weeds | root stubble shredding unit | CN105659955A | 3 | 4.1% |
| 식물을 토양 속으로 매립 및 전도 | deep soil covers the accumulated spartina alterniflora | amphibious excavator | CN115251029A | 3 | 4.1% |
| 경운 | carry out deep rotary tillage | rotary cultivator | CN120266622A | 3 | 4.1% |
| 토양 반전 및 매립 | turn over and embed in underground | main plough assembly | CN108012598A | 3 | 4.1% |
| 지면 파쇄 및 경운 | weeding of breaking ground | weeder | CN107182995A | 3 | 4.1% |
| 잔디 절단 | cut grass through the grass cutting support structure | blade | CN114097322A | 2 | 2.7% |
| 토양 반전 및 매립 | turn over soil, remove grass and clap soil to basal dressing | whole soil is turned over | CN110214660A | 2 | 2.7% |
| 얕은 토양 반전 및 절단 | intertillage to plant base portion hilling | hilling | CN105145081A | 2 | 2.7% |
| 묘목 위로 흙을 덮어씌우는 쟁기질 및 투척 | plow seedlings into the soil | plowing | RU2734082C1 | 2 | 2.7% |
| 토양 파쇄 및 이랑 형성 | deeply loosen and ridge | deeply loosening and ridging intertillage weeding plough | CN113597996A | 2 | 2.7% |
| 토양 뒤집기 | turn soil turning over weeding to both sides | spiral ridging knife | CN108925152A | 2 | 2.7% |
| 회전축 회전 | tea garden cultivation mechanism comprises a cultivation driving assembly, a weeding assembly, a region detection frame and a detector | detector | CN117501874A | 1 | 1.4% |
| 구거 나이프 및 토양 피복판 배치 | soil covering plate corresponding to the ditching knife | soil covering plate | CN117678417A | 1 | 1.4% |
| 심토 반전 | deeply turn rubber planting platform and its protective belt in the rubber forest land | deeply turned to bury the fallen leaves and weeds | CN107493894A | 1 | 1.4% |
| 분무 및 굴착 | spray and dig | Articulated type weeder mechanical arm | CN105746481A | 1 | 1.4% |
| 호미질 | hoing the fields | hoe the fields wheel | CN105874931A | 1 | 1.4% |
| 플라우 바디의 순차적 배치 | first plough body is located behind the second plough body for deep ploughing | first plough body | CN113647240A | 1 | 1.4% |
| 축 방향 회전 및 토양 가압 | rotate around the axial direction of body and press the earth | cutter assemblies | CN116472800A | 1 | 1.4% |
| 절단 어셈블리의 순차적 배치 | cutting assembly is sequentially arranged at the bottom surface | cutting assembly | CN117678417A | 1 | 1.4% |
| 반전, 압착 및 분쇄 | deeply turning, flattening and finely crushing the alternanthera philoxeroides | deeply turning | CN118525714A | 1 | 1.4% |
| 식별 불가 | weed more thoroughly | weeding shovel | CN118661487A | 1 | 1.4% |

비중은 전체 73건 대비이며, 한 특허가 여러 작동 방식에 들어갈 수 있다.

## 5. 작동 방식과 구현 수단

| 작동 방식 | 활용 가능한 구현 수단 | 고유 수단 수 | 관련 특허 수 |
|---|---|---|---|
| 잡초 토양 매립 | cylindrical rotary tiller, by hand, soil compaction mechanism, dig mechanism, intertillage weeding, soil covering wheel, grass pressing plate, earth digging and weeding structure, soil covering mechanism, wheat pressing machine, wheel-shaped rolling body with pressing piece, working body with teeth, bidirectional variable-pitch auger | 13 | 13 |
| 토양 중쇄 | front electric wheeled hoe and rear electric wheeled hoe, cutter tooth of hoeing up weeds, hoe, loosening soil, weeding knife, mowing-apparatus, weeding knife, loosen the soil knife, dig mechanism, rotary tillage soil loosening device, mechanically ploughing and weeding, packing auger, rotary tiller, not_specified | 13 | 12 |
| 토양층 롤링 및 평탄화 | by hand, part of digging, shaved knife, return element, working body made in the form of a ring, not_specified | 6 | 7 |
| 잡초 토양 매립 | pedal, by hand, cylindrical rotary tiller, weeding roller, weeding mechanism, knife blade, inter-row weeding wheels, traction unit | 8 | 8 |
| 토양 파쇄 및 반전 | rotary tillage soil loosening device, broken soil and bury stubble wheel piece, furrow opener, ridge-bottom weeding cutter group, driven gear, soil loosening mechanism, loosening shovels | 7 | 7 |
| 도랑 매립 및 다짐 | spiral ridging knife and furrow breast boards, by hand, soil covering device, burying mechanism | 4 | 4 |
| 기계적 잡초 교란 | cutter head with blades, straw-collecting device, weeding cage, conveying drum, not_specified, weed collecting screw | 6 | 6 |
| 식물 잔해의 분쇄 및 토양 압입 | root stubble shredding unit, broken soil rotary tillage device, weeding teeth, grass pressing shovel, grass pressing mechanism | 5 | 3 |
| 잡초 변위 및 제거 | rake body, cut off mechanism, furrow opener, ridge-side weeding cutter group, shoulder blade | 5 | 5 |
| 토양 성형(배토) | middle colter, left colter, right colter, earthing up device, ridging plate, soil covering mechanism | 4 | 4 |
| 잡초 뿌리 절단 및 제거 | weeds Ya Cha mechanism, weed removal wheel, weed control shovel, deep weeder | 4 | 4 |
| 짚 및 잡초 토양 혼입 | burying device, rooter, deeply loosening and ridging intertillage weeding plough, grass burying assembly | 4 | 4 |
| 식물을 토양 속으로 매립 및 전도 | amphibious excavator, deep burying method, dispatching implement | 3 | 3 |
| 토양 굴착 및 매립 | shovel head and soil heaping board, bury green grass or young crops, by hand, front shovel | 4 | 4 |
| 경운 | shallow intertillages, hoe, rotary cultivator | 3 | 3 |
| 토양 반전 및 매립 | main plough assembly, dig mechanism, amphibious excavator | 3 | 3 |
| 지면 파쇄 및 경운 | intertillage, weeding blade, weeder | 3 | 3 |
| 회전축 회전 | scarifiers on the rotary shaft, detector | 2 | 1 |
| 잔디 절단 | blade, grass cutting blades | 2 | 2 |
| 구거 나이프 및 토양 피복판 배치 | three ditching knives, soil covering plate | 2 | 1 |
| 토양 반전 및 매립 | by hand, whole soil is turned over | 2 | 2 |
| 얕은 토양 반전 및 절단 | hilling, by hand | 2 | 2 |
| 묘목 위로 흙을 덮어씌우는 쟁기질 및 투척 | sealing soil cover, plowing | 2 | 2 |
| 토양 파쇄 및 이랑 형성 | deeply loosening and ridging intertillage weeding plough, set of rotating shoulder stars or rotating shoulder discs | 2 | 2 |
| 토양 뒤집기 | spiral ridging knife, inter-row weeding wheels | 2 | 2 |
| 심토 반전 | deeply turned to bury the fallen leaves and weeds | 1 | 1 |
| 분무 및 굴착 | Articulated type weeder mechanical arm | 1 | 1 |
| 호미질 | hoe the fields wheel | 1 | 1 |
| 플라우 바디의 순차적 배치 | first plough body | 1 | 1 |
| 축 방향 회전 및 토양 가압 | cutter assemblies | 1 | 1 |
| 절단 어셈블리의 순차적 배치 | cutting assembly | 1 | 1 |
| 반전, 압착 및 분쇄 | deeply turning | 1 | 1 |
| 식별 불가 | weeding shovel | 1 | 1 |

수단 문자열은 동일 문자열만 중복 제거했다. 추적표는 `06_means_trace.csv`다.

## 6. 작동 방식별 수요 충족 관계

| 작동 방식 | Direct | Substitute | Partial | 전체 고유 특허 수 |
|---|---|---|---|---|
| 잡초 토양 매립 | 0 | 8 | 5 | 13 |
| 토양 중쇄 | 0 | 3 | 9 | 12 |
| 토양층 롤링 및 평탄화 | 0 | 0 | 7 | 7 |
| 잡초 토양 매립 | 0 | 5 | 3 | 8 |
| 토양 파쇄 및 반전 | 0 | 0 | 7 | 7 |
| 도랑 매립 및 다짐 | 0 | 1 | 3 | 4 |
| 기계적 잡초 교란 | 1 | 2 | 3 | 6 |
| 식물 잔해의 분쇄 및 토양 압입 | 0 | 3 | 0 | 3 |
| 잡초 변위 및 제거 | 0 | 1 | 4 | 5 |
| 토양 성형(배토) | 0 | 0 | 4 | 4 |
| 잡초 뿌리 절단 및 제거 | 0 | 1 | 3 | 4 |
| 짚 및 잡초 토양 혼입 | 0 | 1 | 3 | 4 |
| 식물을 토양 속으로 매립 및 전도 | 0 | 3 | 0 | 3 |
| 토양 굴착 및 매립 | 0 | 1 | 3 | 4 |
| 경운 | 0 | 1 | 2 | 3 |
| 토양 반전 및 매립 | 0 | 2 | 1 | 3 |
| 지면 파쇄 및 경운 | 0 | 0 | 3 | 3 |
| 회전축 회전 | 0 | 0 | 1 | 1 |
| 잔디 절단 | 0 | 1 | 1 | 2 |
| 구거 나이프 및 토양 피복판 배치 | 0 | 0 | 1 | 1 |
| 토양 반전 및 매립 | 0 | 1 | 1 | 2 |
| 얕은 토양 반전 및 절단 | 0 | 0 | 2 | 2 |
| 묘목 위로 흙을 덮어씌우는 쟁기질 및 투척 | 1 | 0 | 1 | 2 |
| 토양 파쇄 및 이랑 형성 | 0 | 0 | 2 | 2 |
| 토양 뒤집기 | 0 | 0 | 2 | 2 |
| 심토 반전 | 0 | 0 | 1 | 1 |
| 분무 및 굴착 | 0 | 0 | 1 | 1 |
| 호미질 | 0 | 0 | 1 | 1 |
| 플라우 바디의 순차적 배치 | 0 | 0 | 1 | 1 |
| 축 방향 회전 및 토양 가압 | 0 | 0 | 1 | 1 |
| 절단 어셈블리의 순차적 배치 | 0 | 0 | 1 | 1 |
| 반전, 압착 및 분쇄 | 0 | 0 | 1 | 1 |
| 식별 불가 | 0 | 0 | 1 | 1 |

관계 이름은 기존 Method C `W2_relation`을 그대로 썼다.

## 7. 기술적 일관성 검토

이질적이거나 명명이 불분명한 군집:

- `C33` 식별 불가 (coherence=low, intra=nan, min=nan)
  - weed more thoroughly

유사도가 높은데 서로 다른 군집으로 나뉜 사례:

- CN116472800A#2 (C04) ↔ CN108293762A#4 (C01), cosine=0.804
  - cut, press and bury weeds
  - pull up and bury weeds in the earth

## 8. 관련 기능 Evidence 군집과 비교하면

관련 기능 129개의 기존 Evidence 군집은 complete linkage 거리 임계값 0.55, 군집 38개, Silhouette 0.120, 평균 군집 내 유사도 0.604, 안정성 ARI 0.486이었다. 같은 129개 기능의 `action_phrase`만 임베딩하면 같은 비교 격자에서 선정 결과가 임계값 0.55, 군집 33개, Silhouette 0.146, 평균 군집 내 유사도 0.611, 안정성 ARI 0.659로 바뀐다. 실루엣과 안정성은 올라갔지만, 0.146도 군집이 서로 멀리 떨어졌다는 뜻은 아니다.

`action_phrase`는 카드 `evidence.quote`에서 도구·주어를 빼고 동작·대상·장소를 남긴 구절이다. 평균 단어 수는 인용 13.1개에서 구절 7.5개로 줄었다. 기존 `means`는 바꾸지 않았고, 군집 입력에도 넣지 않았다. Gemma 출력은 고치지 않았다.

### 물리적 작동이 비교적 갈린 군집

| 군집 | Gemma 명칭 | 실루엣 | 읽히는 작동 |
|---|---|---:|---|
| C06 | 도랑 매립 및 다짐 | 0.389 | 고랑에 흙을 채우고 다짐 |
| C10 | 토양 성형(배토) | 0.345 | 두둑을 쌓고 흙을 덮음 |
| C13 | 식물을 토양 속으로 매립 및 전도 | 0.286 | 스파르티나를 파내고 흙으로 덮음 |
| C05 | 토양 파쇄 및 반전 | 0.280 | 흙을 풀거나 부숨 |
| C11 | 잡초 뿌리 절단 및 제거 | 0.279 | 뿌리를 자르거나 흙 속 잡초를 제거 |
| C15 | 경운 | 0.278 | 표토·천경·심층 회전 경운 |
| C04 | 잡초 토양 매립 | 0.168 | 자르고 누르고 굴려 흙·진흙 속에 묻음 |

C03 토양층 롤링 및 평탄화의 중심은 RU182865U1의 비슷한 구절 3개다.

### 아직 한 군집에 다른 작동이 남은 사례

- `C01` 잡초 토양 매립, 단위 13, 실루엣 0.111. 심층 매몰·혼합 매몰이 중심이지만 `weed and loosen soil in the seedling stage`와 `loosen the soil and combat weeds under fruit and berry bushes`도 같이 있다.
- `C02` 토양 중쇄, 단위 12. 흙을 풀고 제초하는 구절이 중심이지만 `mix cut and removed weeds with the turned soil in the farmland`와 `smash soil, smash weeds and mix weeds with the soil`도 같이 있다.
- `C03` 토양층 롤링 및 평탄화. 상층 풀기·하층 롤링 옆에 `dig to planting site, turn over Soil`와 `turn over stalk, undesirable root and soil of shallow-layer`가 있다.
- `C07` 기계적 잡초 교란, 실루엣 0.093, coherence medium. 줄 사이 절단·굴취와 `roll the weeds between the rows into the soil`, `convey stalks of legume weeds`가 같이 있다.
- `C08` 식물 잔해의 분쇄 및 토양 압입, 실루엣 -0.007. 그루터기 분쇄와 `press the pulled grass into the soil`가 한 군집이다.
- `C09` 잡초 변위 및 제거, 실루엣 -0.048, coherence medium. 옆으로 밀기, 긁어내기, 절단이 같이 있다.
- `C12` 짚 및 잡초 토양 혼입, coherence medium. 압입·흙벽 매몰 옆에 표면 잔재물 제거와 `treat straw weeds left in the last year`가 있다.
- `C22` 얕은 토양 반전 및 절단, 실루엣 -0.065, coherence medium. `intertillage to plant base portion hilling`와 부추 혼입 뿌리 절단이 두 구절로 묶였다.

흙 속으로 누르거나 묻는 구절은 이번에도 한 군집에 모이지 않았다. 심층·혼합 매몰은 C01, 절단·압입·구름 매몰은 C04, 뽑힌 풀 압입은 C08, 절단 후 삽입은 C11, 짚·잡초 압입은 C12, Direct의 겉흙 투척은 C23에 있다. 관련 기능 Evidence 군집에서 제초 케이지 구름이 복토 바퀴·롤러와 한 군집이었던 것과 달리, 도구 이름을 뺀 뒤에는 `roll the weeds between the rows into the soil`가 C07에 들어갔다.

Gemma 명칭은 저장값을 고치지 않았다. C01과 C04는 둘 다 `잡초 토양 매립`으로 나왔고, `토양 중쇄`처럼 어색한 출력도 그대로 두었다. C33 `weed more thoroughly`는 coherence low로 식별 불가다.

## 9. 카드 속성 기술현황

대상은 8절에서 물리적 작동이 비교적 잘 갈린다고 본 군집이다. `C06` 도랑 매립 및 다짐, `C10` 토양 성형(배토), `C13` 식물을 토양 속으로 매립 및 전도, `C05` 토양 파쇄 및 반전, `C11` 잡초 뿌리 절단 및 제거, `C15` 경운, `C04` 잡초 토양 매립.

구현 수단은 다시 군집화하지 않았다. 특허 카드에 이미 있는 `form_factor`(장치 형태), `power_source`(동력원), `host_dependency`(모기계 의존성), `operating_environment`(작업 환경), `infrastructure_requirements`(필요 인프라)를 그대로 썼다.

집계 규칙:

- 관련 특허는 군집 안의 고유 특허 수다. 한 특허가 여러 군집에 있으면 각 군집에서 한 번씩 센다.
- 대표 구현 수단은 군집 중심에 가까운 action_phrase 3개의 카드 `means`다. 동일 문자열만 빼고, 동의어는 합치지 않았다. 카드가 `not_specified` 또는 `none stated`로 둔 값도 그대로 적었다.
- 장치 형태와 모기계 의존성은 특허당 값 하나다. 열의 합은 관련 특허 수와 같다.
- 동력원·작업 환경·필요 인프라는 카드가 복수 값을 허용한다. 한 특허가 값마다 해당 열에 1건으로 들어가므로, 열의 합이 관련 특허 수보다 클 수 있다.
- 미명시와 `none_stated`는 빼지 않았다. 이 구간에 한 번도 나오지 않은 허용값은 열에서 생략했다.

이 군집들에 등장하는 고유 특허는 29건이다. 군집별 관련 특허를 더한 값은 33건이다.
동력원이 둘 이상인 특허: `CN109257960A`, `KR20220035603A`.

### 9.1 장치 형태

열 이름은 카드 허용값의 한국어 표기다. `walk_behind_or_pushed` 보행형, `tractor_mounted_or_towed` 트랙터 장착·견인, `self_propelled_harvester` 자주식, `component_only` 부품, `not_specified` 형태 미명시. 이 절의 고유 특허 29건에는 `handheld_tool` 손도구가 나오지 않아 열에서 빠졌다.

| 군집 | 작동 방식 | 관련 특허 | 대표 구현 수단 | 보행형 | 트랙터 장착·견인 | 자주식 | 부품 | 형태 미명시 |
|---|---|---|---|---|---|---|---|---|
| C06 | 도랑 매립 및 다짐 | 4 | `burying mechanism`, `soil covering device`, `by hand` | 0 | 2 | 1 | 0 | 1 |
| C10 | 토양 성형(배토) | 4 | `soil covering mechanism`, `earthing up device`, `ridging plate` | 0 | 3 | 0 | 1 | 0 |
| C13 | 식물을 토양 속으로 매립 및 전도 | 3 | `amphibious excavator`, `deep burying method` | 0 | 1 | 0 | 0 | 2 |
| C05 | 토양 파쇄 및 반전 | 7 | `rotary tillage soil loosening device`, `soil loosening mechanism`, `broken soil and bury stubble wheel piece` | 2 | 3 | 0 | 2 | 0 |
| C11 | 잡초 뿌리 절단 및 제거 | 4 | `weeds Ya Cha mechanism`, `weed removal wheel`, `weed control shovel` | 0 | 3 | 1 | 0 | 0 |
| C15 | 경운 | 3 | `rotary cultivator`, `shallow intertillages`, `hoe` | 1 | 0 | 0 | 0 | 2 |
| C04 | 잡초 토양 매립 | 8 | `knife blade`, `inter-row weeding wheels`, `weeding roller` | 2 | 1 | 0 | 3 | 2 |

군집별 관련 특허 33건 가운데 형태 미명시는 7건이다. `C06` 도랑 매립 및 다짐은 트랙터 장착·견인 2, 자주식 1, 형태 미명시 1다. `C10` 토양 성형(배토)는 트랙터 장착·견인 3, 부품 1이다. `C13` 식물을 토양 속으로 매립 및 전도와 `C15` 경운은 관련 특허 3건 가운데 2건이 형태 미명시다.

고유 특허 29건의 카드 형태를 원문과 대조하면 24건이 맞다. 4건은 원문과 다르고, 1건은 느슨하다. 원문과 다른 4건은 보행형 제초기를 자주식으로 둔 `CN108925152A`, `CN109287257A`, 완성 작업기를 부품으로 둔 `CN109257960A`, `CN117501865A`다. 느슨한 1건은 완성 장치인데 형태 미명시로 둔 `CN121795165A`다.

이후 분석에서 쓸 수 있는 장치 형태는 아래 다섯이다.

- 보행형 `walk_behind_or_pushed`: 바퀴가 있고 사람이 걸어서 밀거나 핸들로 안내하는 장비. 자체 엔진이 있어도 작업자가 뒤에서 따라가면 보행형이다.
- 트랙터 장착·견인 `tractor_mounted_or_towed`: 트랙터에 붙거나 트랙터에 끌려가는 작업기 전체.
- 부품 `component_only`: 경운기·이앙기·주행 플랫폼 같은 더 큰 기계에 장착되는 작업 유닛. 호미는 손도구에 해당한다.
- 손도구 `handheld_tool`: 사람이 들고 쓰는 도구. 이 절의 고유 특허 29건에는 나오지 않았다.
- 형태 미명시(방법) `not_specified`: 형태가 원문에서 분명하지 않은 경우. 이 절에서는 방법 특허가 대부분이다. 미명시 고유 특허 7건 가운데 방법은 `CN111418295A`, `CN115251029A`, `CN119121848A`, `CN105145081A`, `CN120266622A`, `CN106717420A`이고, `CN121795165A`는 장치다.

### 9.2 동력원

대표 구현 수단은 9.1과 같다.

인력은 장치 형태가 아니라 동력원이다. `human_power` 인력, `combustion_engine` 내연기관, `tractor_pto_or_hydraulics` 트랙터 동력, `not_specified` 동력 미명시.

| 군집 | 작동 방식 | 관련 특허 | 인력 | 내연기관 | 트랙터 동력 | 동력 미명시 |
|---|---|---|---|---|---|---|
| C06 | 도랑 매립 및 다짐 | 4 | 0 | 1 | 1 | 2 |
| C10 | 토양 성형(배토) | 4 | 1 | 0 | 2 | 2 |
| C13 | 식물을 토양 속으로 매립 및 전도 | 3 | 0 | 0 | 0 | 3 |
| C05 | 토양 파쇄 및 반전 | 7 | 2 | 0 | 0 | 5 |
| C11 | 잡초 뿌리 절단 및 제거 | 4 | 0 | 0 | 2 | 2 |
| C15 | 경운 | 3 | 1 | 0 | 0 | 2 |
| C04 | 잡초 토양 매립 | 8 | 1 | 1 | 1 | 6 |

동력 미명시 칸의 합은 22이다. 복수 동력원을 허용하므로 이 합은 고유 특허 수가 아니다. `C06`은 내연기관 1, 트랙터 동력 1, 동력 미명시 2다. `C13`은 3건 모두 동력 미명시다. `C04`는 인력 1, 내연기관 1, 트랙터 동력 1, 동력 미명시 6다.

### 9.3 모기계 의존성

대표 구현 수단은 9.1과 같다.

`standalone` 독립, `general_attachment` 범용 부착, `specific_platform` 특정 모기계.

| 군집 | 작동 방식 | 관련 특허 | 독립 | 범용 부착 | 특정 모기계 |
|---|---|---|---|---|---|
| C06 | 도랑 매립 및 다짐 | 4 | 2 | 0 | 2 |
| C10 | 토양 성형(배토) | 4 | 0 | 1 | 3 |
| C13 | 식물을 토양 속으로 매립 및 전도 | 3 | 1 | 1 | 1 |
| C05 | 토양 파쇄 및 반전 | 7 | 3 | 2 | 2 |
| C11 | 잡초 뿌리 절단 및 제거 | 4 | 1 | 0 | 3 |
| C15 | 경운 | 3 | 3 | 0 | 0 |
| C04 | 잡초 토양 매립 | 8 | 4 | 2 | 2 |

이 군집들에서는 의존성 미명시가 나오지 않았다. `C15` 경운은 3건 모두 독립이다. `C10` 토양 성형(배토)는 특정 모기계 3, 범용 부착 1이다. `C04` 잡초 토양 매립은 독립 4, 범용 부착 2, 특정 모기계 2다.

### 9.4 작업 환경

대표 구현 수단은 9.1과 같다.

`open_field` 노지, `orchard` 과수원, `vineyard` 포도원, `other` 기타 환경, `not_specified` 환경 미명시.

| 군집 | 작동 방식 | 관련 특허 | 노지 | 과수원 | 포도원 | 기타 환경 | 환경 미명시 |
|---|---|---|---|---|---|---|---|
| C06 | 도랑 매립 및 다짐 | 4 | 2 | 1 | 1 | 0 | 0 |
| C10 | 토양 성형(배토) | 4 | 4 | 0 | 0 | 0 | 0 |
| C13 | 식물을 토양 속으로 매립 및 전도 | 3 | 1 | 0 | 0 | 2 | 0 |
| C05 | 토양 파쇄 및 반전 | 7 | 5 | 1 | 0 | 0 | 1 |
| C11 | 잡초 뿌리 절단 및 제거 | 4 | 3 | 0 | 1 | 0 | 0 |
| C15 | 경운 | 3 | 2 | 0 | 0 | 0 | 1 |
| C04 | 잡초 토양 매립 | 8 | 3 | 2 | 0 | 0 | 3 |

대부분의 군집에서 노지가 가장 많다. `C13` 식물을 토양 속으로 매립 및 전도는 노지 1, 기타 환경 2다. `C04` 잡초 토양 매립은 노지 3, 과수원 2, 환경 미명시 3이다. `C06` 도랑 매립 및 다짐과 `C11` 잡초 뿌리 절단 및 제거에 포도원이 각각 1건 있다.

### 9.5 필요 인프라

대표 구현 수단은 9.1과 같다.

이 군집들에 나온 값은 `row_or_bed_layout` 이랑·줄, `none_stated` 인프라 명시 없음뿐이다. 지주·수관, 레일·궤도, 정밀측위, 네트워크는 나오지 않았다.

| 군집 | 작동 방식 | 관련 특허 | 이랑·줄 | 인프라 명시 없음 |
|---|---|---|---|---|
| C06 | 도랑 매립 및 다짐 | 4 | 2 | 2 |
| C10 | 토양 성형(배토) | 4 | 2 | 2 |
| C13 | 식물을 토양 속으로 매립 및 전도 | 3 | 1 | 2 |
| C05 | 토양 파쇄 및 반전 | 7 | 4 | 3 |
| C11 | 잡초 뿌리 절단 및 제거 | 4 | 2 | 2 |
| C15 | 경운 | 3 | 1 | 2 |
| C04 | 잡초 토양 매립 | 8 | 3 | 5 |

인프라 명시 없음 칸의 합은 18이다. `C05` 토양 파쇄 및 반전은 이랑·줄 4, 명시 없음 3이다. `C04` 잡초 토양 매립은 이랑·줄 3, 명시 없음 5다. `C10` 토양 성형(배토)는 이랑·줄 2, 명시 없음 2다.

산출: `07_stable_card_status.csv`, `07_stable_center_means.csv`, `07_stable_patent_attributes.csv`, 그리고 속성표 CSV.

## 10. 산출 파일


- 실행 코드: `04_src/weeding_card/run_w2_evidence_cluster_action_phrase.py`
- action_phrase 목록: `01_paper/2026-winter/function-mapping/w2-evidence-action-phrase.md`
- 파라미터: `00_params.json`
- 기능 테이블: `01_functions.csv`
- 임베딩·유사도: `02_unit_embeddings.npy`, `02_function_embeddings.npy`, `02_function_similarity.npy`, `02_function_neighbors_top5.csv`
- 군집 비교·상세: `03_cluster_method_compare.csv`, `03_cluster_detail.csv`, `03_cluster_members.csv`
- Gemma 명명: `04_gemma_names.json`, `04_gemma_names.csv`
- 통합 테이블: `05_integrated.csv`
- 기술현황: `06_status_by_mechanism.csv`, `06_means_by_mechanism.csv`, `06_demand_by_mechanism.csv`
- 8절 군집 카드 속성: `07_stable_card_status.csv`, `07_stable_center_means.csv`, `07_stable_patent_attributes.csv`, `07_stable_form_factor.csv`, `07_stable_power_source.csv`, `07_stable_host_dependency.csv`, `07_stable_operating_environment.csv`, `07_stable_infrastructure_requirements.csv`
- 8절 군집 집계 코드: `04_src/weeding_card/build_w2_action_phrase_card_status.py`
- 그림: `figures/`

