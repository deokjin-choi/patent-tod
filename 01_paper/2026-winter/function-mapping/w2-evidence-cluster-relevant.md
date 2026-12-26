# W2 Related 73건 관련 기능 Evidence 군집 기술현황

> 2026-12-26. 대상은 W2 Related 73건에서 Facts와 Method C에 연결된 기능 129개다. 전체 기능 373개 군집은 `w2-evidence-cluster.md`에 있다.
> 임베딩 입력은 `evidence.quote`만 사용했다. 기술동작 사전, 요약, 표준화, 딕셔너리 매핑은 하지 않았다.
> 임베딩 모델은 로컬 캐시 `sentence-transformers/all-mpnet-base-v2`이다.
> 군집 명명에만 Mac Studio `gemma4:31b-it-q4_K_M`을 호출했다. 온도 0, think 끔.
> 원본 카드·팩트·방법 C는 수정하지 않았다. 산출은 `05_data/agri/w1-w3-cpc/w2_evidence_cluster_relevant/`에 있다.

작동 방식은 Evidence 군집의 공통 특성을 Gemma가 명명한 값이다. 기술동작은 군집 중심에 가까운 실제 Evidence이고, 대표 구현 수단은 그 대표 기능의 기존 `means`다.

## 1. 데이터

- 특허 73건, 기능 129개, 군집 단위 124개
- 같은 특허 안에서 Evidence 문장이 같으면 군집화에서는 한 단위로 두고, 원래 기능과의 연결은 유지했다.
- 희소 기술과 이상치는 삭제하지 않았다.
- 선정 기능 129개. Facts 연결 121개, Method C 연결 98개, 양쪽 90개.
- 카드 role은 main 110개, auxiliary 19개다. 보조 기능을 역할만으로 빼지는 않았다.
- 선정 규칙: Facts W2 키 5개의 채택 `function_id`와, Method C W2 인용이 카드 기능 인용과 같거나 12자 이상 포함되는 기능의 합집합.

## 2. 군집화 방법 비교

선정: `hac_complete` / distance_threshold=0.55. 군집 수 38, Silhouette 0.120, 평균 군집 내 유사도 0.604, 미분류 0, 안정성 ARI 0.486.
자동 점수 1위도 `hac_complete` / distance_threshold=0.55 였다. 대표 Evidence를 읽은 뒤에도 이 방법을 유지했다.
자동 점수 1위는 hac_complete distance_threshold=0.55 이다. 대표 Evidence를 읽으면 매몰, 복토, 구거 충진, 로터리 혼입, 뿌리 절단, 두둑 형성이 갈린다. 같은 complete linkage에서 임계값 0.75는 14개 군집으로 줄고 구름 매몰과 굴착 제초가 다시 한 군집에 들어간다. 0.60은 로터리 경운과 일반 경운, 절단과 쇄토를 다시 붙인다. 0.50은 단독 군집이 12개로 늘어 대표 문장을 읽기 어렵다. 그래서 자동 점수 1위를 그대로 선정했다. 희소 사례와 단독 군집은 삭제하지 않았다.

| 방법 | 파라미터 | 군집 수 | Silhouette | 평균 군집 내 유사도 | 미분류 수 | 안정성 | 선정 여부 |
|---|---|---|---|---|---|---|---|
| hac_complete | distance_threshold=0.55 | 38 | 0.120 | 0.604 | 0 | 0.486 | 선정 |
| hac_complete | distance_threshold=0.5 | 46 | 0.121 | 0.621 | 0 | 0.486 |  |
| hac_complete | distance_threshold=0.6 | 28 | 0.093 | 0.569 | 0 | 0.419 |  |
| hac_complete | distance_threshold=0.65 | 21 | 0.087 | 0.545 | 0 | 0.359 |  |
| kmeans | k=28 | 28 | 0.079 | 0.590 | 0 | 0.315 |  |
| kmeans | k=20 | 20 | 0.068 | 0.577 | 0 | 0.302 |  |
| kmeans | k=24 | 24 | 0.064 | 0.568 | 0 | 0.253 |  |
| kmeans | k=8 | 8 | 0.067 | 0.535 | 0 | 0.265 |  |
| hac_complete | distance_threshold=0.7 | 16 | 0.064 | 0.518 | 0 | 0.310 |  |
| kmeans | k=16 | 16 | 0.066 | 0.538 | 0 | 0.252 |  |
| kmeans | k=18 | 18 | 0.073 | 0.539 | 0 | 0.244 |  |
| hac_complete | distance_threshold=0.45 | 62 | 0.121 | 0.665 | 0 | 0.476 |  |

전체 비교표: `03_cluster_method_compare.csv`.

![complete linkage dendrogram](w2-evidence-cluster-relevant-figures/dendrogram_hac_complete.png)

![average linkage dendrogram](w2-evidence-cluster-relevant-figures/dendrogram_hac_average.png)

![cluster sizes](w2-evidence-cluster-relevant-figures/cluster_sizes.png)

![PCA](w2-evidence-cluster-relevant-figures/pca_clusters.png)

## 3. 군집별 대표 Evidence와 명명

| cluster_id | 기능 수 | 고유 특허 수 | 작동 방식 | 대표 Evidence | 중심 유사도 | coherence |
|---|---|---|---|---|---|---|
| C01 | 12 | 12 | 토양 롤링 및 매립 | finally the soil covering wheels bury the soil layer on the crushed weeds | 0.857 | high |
| C02 | 7 | 7 | 토양 경운 및 제초 동시 수행 | when inter-row cultivations simultaneously with cutting weeds and loosening the soil | 0.866 | high |
| C03 | 6 | 6 | 토양 피복 및 뒤집기 | so that the weeds are buried in the soil deep layer | 0.859 | high |
| C04 | 6 | 4 | 구거 매립 및 다짐 | after sowing is completed, the ditches are filled and compacted through the burying mechanism, and meanwhile weeds are removed together | 0.900 | high |
| C05 | 6 | 6 | 회전 경운 | utilize rotary tillage blade disc and rotary blade can realize the purpose that the soil loosens the soil | 0.871 | high |
| C06 | 6 | 5 | 토양 경운 및 경작 | use a rotary tiller to plough the soil, and weeding by ploughing | 0.864 | high |
| C07 | 5 | 5 | 식생의 토양 압입 및 매립 | straw or weeds left on the surface after being treated by the rotary cultivator can be pressed into soil | 0.825 | medium |
| C08 | 5 | 5 | 삽 형태 도구를 이용한 잡초 추출 및 절단 | cutting off the root systems of the weeds by a weed control shovel | 0.874 | high |
| C09 | 5 | 5 | 잡초의 토양 혼합 및 매립 | When the soil is smashed, the weeds are smashed and are mixed with the soil | 0.825 | high |
| C10 | 6 | 5 | 절단 및 쇄단 | the knife assembly can perform cutting operation when pressing and burying weeds | 0.874 | high |
| C11 | 4 | 2 | 토양 파쇄 | used in tools for loosening the upper and rolling down the underlying soil layers, leveling its surface | 0.972 | high |
| C12 | 4 | 4 | 토양 이동 및 반전 | shift the top layer of soil into the protective zones with the simultaneous hilling | 0.857 | high |
| C13 | 6 | 4 | 토양 중경 | can complete soil loosening, weeding, topdressing and ridging operation in a potato field | 0.877 | high |
| C14 | 4 | 4 | 잡초 토양 매립 | Weeds mixed with soil and buried | 0.880 | high |
| C15 | 4 | 4 | 블레이드 기반 절단 및 반전 | rotation rotating drive weeding blade of rotation dish, simultaneously can also be by the degree of depth of expansion link regulation weeding | 0.829 | high |
| C16 | 3 | 3 | 토양 반전 및 매립 | the soil block that plough piece turned is in directly entering into the arc passageway | 0.871 | medium |
| C17 | 3 | 3 | 측면 배제 | weeds in the middle of the ridge body can be pushed to two sides | 0.892 | high |
| C18 | 3 | 2 | 굴착토를 이용한 식물 심층 매립 | the dug-out deep soil covers the accumulated spartina alterniflora | 0.935 | high |
| C19 | 4 | 3 | 토양 굴착 | shovels soil, weeding, ridging by middle colter, left colter, right colter | 0.862 | high |
| C20 | 2 | 2 | 표면 잔재물 제거 및 처리 | clearing straws, weeds and sundries on the surface of soil | 0.906 | high |
| C21 | 2 | 2 | 판형 토양 상호작용 | the soil breaking area of the plate- shaped cutter body 132 can be increased | 0.899 | medium |
| C22 | 2 | 2 | 토양 내 매립 및 경운 | weeds and dry branches and fallen leaves is ploughed under in soil, basal dressing | 0.879 | high |
| C23 | 2 | 1 | 배토 칼날의 순차적 배치 | three ditching knives (12) are arranged along the width direction | 0.868 | high |
| C24 | 2 | 2 | 스카리파이어 또는 디스크가 장착된 회전축 | set of rotary shouldered stars or rotary shouldered discs, used for weaving, loosening and adjusting the sides | 0.879 | high |
| C25 | 2 | 2 | 토양 중쇄 | weeding and loosening soil frequently in the seedling stage | 0.866 | high |
| C26 | 2 | 2 | 토양 반전 | Turn over and bury green grass or young crops, theatre soil of fostering | 0.876 | high |
| C27 | 2 | 2 | 지면 파쇄 및 갈퀴질 | weeding ploughshare for weeding of breaking ground（5-5） | 0.878 | medium |
| C28 | 2 | 2 | 토양 성형 및 북주기 | the ridge forming plate can ridge up the soil to complete ridge forming | 0.904 | high |
| C29 | 2 | 2 | 잡초 토양 압입 | can first pass through the slotting mode of pressure The weeds cut are nuzzled in soil | 0.884 | high |
| C30 | 2 | 2 | 전방 이동식 토양 절삭 및 굴착 | forward-moving planer to cut into the soil under the surface, and the planed layer of soil moves | 0.878 | medium |
| C31 | 1 | 1 | 동시 분무 및 굴착 | provide a kind of targeting that has concurrently and quantitatively spray and dig | 1.000 | high |
| C32 | 1 | 1 | 중경 및 북주기 | late growth stage combines intertillage to plant base portion hilling | 1.000 | high |
| C33 | 1 | 1 | 동력 전달 축에 의한 휠 회전 | 3rd power transmission shaft 19 drives wheel 13 rotation of hoing the fields | 1.000 | high |
| C34 | 1 | 1 | 토양 반전 | Winter digs to planting site, turns over Soil | 1.000 | high |
| C35 | 1 | 1 | 심토 반전 | rubber planting platform and its protective belt in the rubber forest land will be deeply turned | 1.000 | high |
| C36 | 1 | 1 | 나이프의 축 방향 회전 | make the knife tackless can rotate around the axial direction of body along with the body to press the earth | 1.000 | high |
| C37 | 1 | 1 | 반전, 압착 및 분쇄 | deeply turning, flattening and finely crushing the alternanthera philoxeroides | 1.000 | high |
| C38 | 1 | 1 | 뿌리 그루터기 및 짚 풀 누름 | below of film-hanging roller (3) is provided with can imbed root stubble and straw grass pressing mechanism | 1.000 | high |

## 4. 작동 방식별 기술현황

| 작동 방식 | 대표 기술동작 | 대표 구현 수단 | 대표 특허 | 특허 수 | 비중 |
|---|---|---|---|---|---|
| 토양 롤링 및 매립 | finally the soil covering wheels bury the soil layer on the crushed weeds | soil covering wheel | CN113647240A | 12 | 16.4% |
| 토양 경운 및 제초 동시 수행 | when inter-row cultivations simultaneously with cutting weeds and loosening the soil | not_specified | RU2612440C1 | 7 | 9.6% |
| 토양 피복 및 뒤집기 | so that the weeds are buried in the soil deep layer | dig mechanism | CN110741803A | 6 | 8.2% |
| 회전 경운 | utilize rotary tillage blade disc and rotary blade can realize the purpose that the soil loosens the soil | rotary tillage soil loosening device | CN110972578A | 6 | 8.2% |
| 토양 경운 및 경작 | use a rotary tiller to plough the soil, and weeding by ploughing | rotary tiller | CN113243268A | 5 | 6.9% |
| 식생의 토양 압입 및 매립 | straw or weeds left on the surface after being treated by the rotary cultivator can be pressed into soil | grass burying assembly | CN120345408A | 5 | 6.9% |
| 삽 형태 도구를 이용한 잡초 추출 및 절단 | cutting off the root systems of the weeds by a weed control shovel | weed control shovel | CN115316054A | 5 | 6.9% |
| 잡초의 토양 혼합 및 매립 | When the soil is smashed, the weeds are smashed and are mixed with the soil | packing auger | CN112534983A | 5 | 6.9% |
| 절단 및 쇄단 | the knife assembly can perform cutting operation when pressing and burying weeds | knife blade | CN116472800A | 5 | 6.9% |
| 구거 매립 및 다짐 | after sowing is completed, the ditches are filled and compacted through the burying mechanism, and meanwhile weeds are removed together | burying mechanism | CN120694013A | 4 | 5.5% |
| 토양 이동 및 반전 | shift the top layer of soil into the protective zones with the simultaneous hilling | not_specified | RU2612440C1 | 4 | 5.5% |
| 토양 중경 | can complete soil loosening, weeding, topdressing and ridging operation in a potato field | rotary tillage soil loosening device | CN110972578A | 4 | 5.5% |
| 잡초 토양 매립 | Weeds mixed with soil and buried | cylindrical rotary tiller | CN107896522A | 4 | 5.5% |
| 블레이드 기반 절단 및 반전 | rotation rotating drive weeding blade of rotation dish, simultaneously can also be by the degree of depth of expansion link regulation weeding | weeding blade | CN105874931A | 4 | 5.5% |
| 토양 반전 및 매립 | the soil block that plough piece turned is in directly entering into the arc passageway | dig mechanism | CN110741803A | 3 | 4.1% |
| 측면 배제 | weeds in the middle of the ridge body can be pushed to two sides | furrow opener | CN114793499A | 3 | 4.1% |
| 토양 굴착 | shovels soil, weeding, ridging by middle colter, left colter, right colter | middle colter, left colter, right colter | CN109257960A | 3 | 4.1% |
| 토양 파쇄 | used in tools for loosening the upper and rolling down the underlying soil layers, leveling its surface | working body made in the form of a ring | RU182865U1 | 2 | 2.7% |
| 굴착토를 이용한 식물 심층 매립 | the dug-out deep soil covers the accumulated spartina alterniflora | amphibious excavator | CN115251029A | 2 | 2.7% |
| 표면 잔재물 제거 및 처리 | clearing straws, weeds and sundries on the surface of soil | deeply loosening and ridging intertillage weeding plough | CN113597996A | 2 | 2.7% |
| 판형 토양 상호작용 | the soil breaking area of the plate- shaped cutter body 132 can be increased | ridge-bottom weeding cutter group | CN114846925A | 2 | 2.7% |
| 토양 내 매립 및 경운 | weeds and dry branches and fallen leaves is ploughed under in soil, basal dressing | by hand | CN107173021A | 2 | 2.7% |
| 스카리파이어 또는 디스크가 장착된 회전축 | set of rotary shouldered stars or rotary shouldered discs, used for weaving, loosening and adjusting the sides | set of rotating shoulder stars or rotating shoulder discs | CZ36480U1 | 2 | 2.7% |
| 토양 중쇄 | weeding and loosening soil frequently in the seedling stage | intertillage weeding | CN112335495A | 2 | 2.7% |
| 토양 반전 | Turn over and bury green grass or young crops, theatre soil of fostering | bury green grass or young crops | CN107318405A | 2 | 2.7% |
| 지면 파쇄 및 갈퀴질 | weeding ploughshare for weeding of breaking ground（5-5） | weeder | CN107182995A | 2 | 2.7% |
| 토양 성형 및 북주기 | the ridge forming plate can ridge up the soil to complete ridge forming | ridging plate | CN112586136A | 2 | 2.7% |
| 잡초 토양 압입 | can first pass through the slotting mode of pressure The weeds cut are nuzzled in soil | weeds Ya Cha mechanism | CN109287257A | 2 | 2.7% |
| 전방 이동식 토양 절삭 및 굴착 | forward-moving planer to cut into the soil under the surface, and the planed layer of soil moves | shaved knife | CN109511291A | 2 | 2.7% |
| 배토 칼날의 순차적 배치 | three ditching knives (12) are arranged along the width direction | three ditching knives | CN117678417A | 1 | 1.4% |
| 동시 분무 및 굴착 | provide a kind of targeting that has concurrently and quantitatively spray and dig | Articulated type weeder mechanical arm | CN105746481A | 1 | 1.4% |
| 중경 및 북주기 | late growth stage combines intertillage to plant base portion hilling | hilling | CN105145081A | 1 | 1.4% |
| 동력 전달 축에 의한 휠 회전 | 3rd power transmission shaft 19 drives wheel 13 rotation of hoing the fields | hoe the fields wheel | CN105874931A | 1 | 1.4% |
| 토양 반전 | Winter digs to planting site, turns over Soil | by hand | CN106717420A | 1 | 1.4% |
| 심토 반전 | rubber planting platform and its protective belt in the rubber forest land will be deeply turned | deeply turned to bury the fallen leaves and weeds | CN107493894A | 1 | 1.4% |
| 나이프의 축 방향 회전 | make the knife tackless can rotate around the axial direction of body along with the body to press the earth | cutter assemblies | CN116472800A | 1 | 1.4% |
| 반전, 압착 및 분쇄 | deeply turning, flattening and finely crushing the alternanthera philoxeroides | deeply turning | CN118525714A | 1 | 1.4% |
| 뿌리 그루터기 및 짚 풀 누름 | below of film-hanging roller (3) is provided with can imbed root stubble and straw grass pressing mechanism | grass pressing mechanism | CN119032701B | 1 | 1.4% |

비중은 전체 73건 대비이며, 한 특허가 여러 작동 방식에 들어갈 수 있다.

## 5. 작동 방식과 구현 수단

| 작동 방식 | 활용 가능한 구현 수단 | 고유 수단 수 | 관련 특허 수 |
|---|---|---|---|
| 토양 롤링 및 매립 | pedal, loosening soil, weeding knife, weeding cage, weeding teeth, weeding roller, weeding mechanism, weed removal wheel, broken soil and bury stubble wheel piece, soil covering wheel, grass pressing plate, driven gear, traction unit | 12 | 12 |
| 토양 경운 및 제초 동시 수행 | intertillage, root stubble shredding unit, earth digging and weeding structure, wheat pressing machine, inter-row weeding wheels, not_specified | 6 | 7 |
| 토양 피복 및 뒤집기 | sealing soil cover, burying device, dig mechanism, soil covering mechanism, inter-row weeding wheels | 5 | 6 |
| 구거 매립 및 다짐 | spiral ridging knife and furrow breast boards, by hand, soil covering device, burying mechanism | 4 | 4 |
| 회전 경운 | broken soil rotary tillage device, cylindrical rotary tiller, rotary tillage soil loosening device, deeply loosening and ridging intertillage weeding plough, furrow opener, rotary cultivator | 6 | 6 |
| 토양 경운 및 경작 | shallow intertillages, hoe, mechanically ploughing and weeding, rotary tiller, return element | 5 | 5 |
| 식생의 토양 압입 및 매립 | by hand, conveying drum, detector, grass burying assembly, dispatching implement | 5 | 5 |
| 삽 형태 도구를 이용한 잡초 추출 및 절단 | weed control shovel, weeding shovel, deep weeder, shoulder blade, weed collecting screw | 5 | 5 |
| 잡초의 토양 혼합 및 매립 | soil compaction mechanism, dig mechanism, by hand, packing auger, plowing | 5 | 5 |
| 절단 및 쇄단 | cutter head with blades, mowing-apparatus, weeding knife, loosen the soil knife, cut off mechanism, knife blade | 6 | 5 |
| 토양 파쇄 | soil loosening mechanism, working body made in the form of a ring | 2 | 2 |
| 토양 이동 및 반전 | part of digging, amphibious excavator, not_specified | 3 | 4 |
| 토양 중경 | front electric wheeled hoe and rear electric wheeled hoe, cutter tooth of hoeing up weeds, hoe, rotary tillage soil loosening device | 4 | 4 |
| 잡초 토양 매립 | cylindrical rotary tiller, by hand, wheel-shaped rolling body with pressing piece, bidirectional variable-pitch auger | 4 | 4 |
| 블레이드 기반 절단 및 반전 | weeding blade, spiral ridging knife, blade, grass cutting blades | 4 | 4 |
| 토양 반전 및 매립 | main plough assembly, dig mechanism, first plough body | 3 | 3 |
| 측면 배제 | straw-collecting device, furrow opener, ridge-side weeding cutter group | 3 | 3 |
| 굴착토를 이용한 식물 심층 매립 | amphibious excavator, deep burying method | 2 | 2 |
| 토양 굴착 | shovel head and soil heaping board, middle colter, left colter, right colter, loosening shovels | 3 | 3 |
| 표면 잔재물 제거 및 처리 | rooter, deeply loosening and ridging intertillage weeding plough | 2 | 2 |
| 판형 토양 상호작용 | ridge-bottom weeding cutter group, soil covering plate | 2 | 2 |
| 토양 내 매립 및 경운 | by hand | 1 | 2 |
| 배토 칼날의 순차적 배치 | cutting assembly, three ditching knives | 2 | 1 |
| 스카리파이어 또는 디스크가 장착된 회전축 | scarifiers on the rotary shaft, set of rotating shoulder stars or rotating shoulder discs | 2 | 2 |
| 토양 중쇄 | intertillage weeding, working body with teeth | 2 | 2 |
| 토양 반전 | bury green grass or young crops, whole soil is turned over | 2 | 2 |
| 지면 파쇄 및 갈퀴질 | rake body, weeder | 2 | 2 |
| 토양 성형 및 북주기 | earthing up device, ridging plate | 2 | 2 |
| 잡초 토양 압입 | weeds Ya Cha mechanism, grass pressing shovel | 2 | 2 |
| 전방 이동식 토양 절삭 및 굴착 | shaved knife, front shovel | 2 | 2 |
| 동시 분무 및 굴착 | Articulated type weeder mechanical arm | 1 | 1 |
| 중경 및 북주기 | hilling | 1 | 1 |
| 동력 전달 축에 의한 휠 회전 | hoe the fields wheel | 1 | 1 |
| 토양 반전 | by hand | 1 | 1 |
| 심토 반전 | deeply turned to bury the fallen leaves and weeds | 1 | 1 |
| 나이프의 축 방향 회전 | cutter assemblies | 1 | 1 |
| 반전, 압착 및 분쇄 | deeply turning | 1 | 1 |
| 뿌리 그루터기 및 짚 풀 누름 | grass pressing mechanism | 1 | 1 |

수단 문자열은 동일 문자열만 중복 제거했다. 추적표는 `06_means_trace.csv`다.

## 6. 작동 방식별 수요 충족 관계

| 작동 방식 | Direct | Substitute | Partial | 전체 고유 특허 수 |
|---|---|---|---|---|
| 토양 롤링 및 매립 | 0 | 7 | 5 | 12 |
| 토양 경운 및 제초 동시 수행 | 0 | 2 | 5 | 7 |
| 토양 피복 및 뒤집기 | 1 | 1 | 4 | 6 |
| 구거 매립 및 다짐 | 0 | 1 | 3 | 4 |
| 회전 경운 | 0 | 3 | 3 | 6 |
| 토양 경운 및 경작 | 0 | 0 | 5 | 5 |
| 식생의 토양 압입 및 매립 | 0 | 2 | 3 | 5 |
| 삽 형태 도구를 이용한 잡초 추출 및 절단 | 0 | 1 | 4 | 5 |
| 잡초의 토양 혼합 및 매립 | 0 | 3 | 2 | 5 |
| 절단 및 쇄단 | 1 | 2 | 2 | 5 |
| 토양 파쇄 | 0 | 0 | 2 | 2 |
| 토양 이동 및 반전 | 0 | 1 | 3 | 4 |
| 토양 중경 | 0 | 0 | 4 | 4 |
| 잡초 토양 매립 | 0 | 4 | 0 | 4 |
| 블레이드 기반 절단 및 반전 | 0 | 1 | 3 | 4 |
| 토양 반전 및 매립 | 0 | 1 | 2 | 3 |
| 측면 배제 | 0 | 0 | 3 | 3 |
| 굴착토를 이용한 식물 심층 매립 | 0 | 2 | 0 | 2 |
| 토양 굴착 | 0 | 0 | 3 | 3 |
| 표면 잔재물 제거 및 처리 | 0 | 0 | 2 | 2 |
| 판형 토양 상호작용 | 0 | 0 | 2 | 2 |
| 토양 내 매립 및 경운 | 0 | 1 | 1 | 2 |
| 배토 칼날의 순차적 배치 | 0 | 0 | 1 | 1 |
| 스카리파이어 또는 디스크가 장착된 회전축 | 0 | 0 | 2 | 2 |
| 토양 중쇄 | 0 | 0 | 2 | 2 |
| 토양 반전 | 0 | 0 | 2 | 2 |
| 지면 파쇄 및 갈퀴질 | 0 | 0 | 2 | 2 |
| 토양 성형 및 북주기 | 0 | 0 | 2 | 2 |
| 잡초 토양 압입 | 0 | 2 | 0 | 2 |
| 전방 이동식 토양 절삭 및 굴착 | 0 | 1 | 1 | 2 |
| 동시 분무 및 굴착 | 0 | 0 | 1 | 1 |
| 중경 및 북주기 | 0 | 0 | 1 | 1 |
| 동력 전달 축에 의한 휠 회전 | 0 | 0 | 1 | 1 |
| 토양 반전 | 0 | 0 | 1 | 1 |
| 심토 반전 | 0 | 0 | 1 | 1 |
| 나이프의 축 방향 회전 | 0 | 0 | 1 | 1 |
| 반전, 압착 및 분쇄 | 0 | 0 | 1 | 1 |
| 뿌리 그루터기 및 짚 풀 누름 | 0 | 1 | 0 | 1 |

관계 이름은 기존 Method C `W2_relation`을 그대로 썼다.

## 7. 기술적 일관성 검토

평균 유사도·최소 쌍 유사도·Gemma coherence 기준으로 별도 표시된 이질 군집은 없다.

최근접 Evidence 유사도 0.80 이상인데 군집이 갈린 사례는 없다.

## 8. 전체 기능 군집과 비교하면

전체 기능 373개 분석은 complete linkage 거리 임계값 0.75, 군집 49개, Silhouette 0.072, 평균 군집 내 유사도 0.472였다. 관련 기능 129개만 남기면 같은 비교 격자에서 선정 결과가 임계값 0.55, 군집 38개, Silhouette 0.120, 평균 군집 내 유사도 0.604로 바뀐다. 실루엣과 군집 내 유사도는 올라갔지만, 0.120도 군집이 서로 멀리 떨어졌다는 뜻은 아니다.

관련 기능만 남겨도 파종·시비·약제 살포·프레임 연결 군집은 대부분 빠졌다. 남은 기능은 경운, 절단, 매몰, 복토, 구거 충진, 두둑 형성 쪽에 모인다. 다만 카드 role이 auxiliary인 기능 19개는 합집합에 남아 있다.

### 물리적 작동이 비교적 갈린 군집

| 군집 | Gemma 명칭 | 실루엣 | 읽히는 작동 |
|---|---|---:|---|
| C04 | 구거 매립 및 다짐 | 0.263 | 고랑에 흙을 채우고 다짐 |
| C14 | 잡초 토양 매립 | 0.221 | 제거한 잡초를 흙과 섞거나 묻음 |
| C10 | 절단 및 쇄단 | 0.182 | 커터·칼날로 잡초를 자름. Direct의 줄 사이 절단이 여기 있음 |
| C18 | 굴착토를 이용한 식물 심층 매립 | 0.547 | 스파르티나를 굴취하고 흙으로 덮음 |
| C28 | 토양 성형 및 북주기 | 0.173 | 두둑을 쌓고 북을 줌 |
| C29 | 잡초 토양 압입 | 0.042 | 자른 잡초·뽑힌 풀을 흙 속으로 누름 |

C11 토양 파쇄의 실루엣 0.613은 같은 특허 RU182865U1의 비슷한 문장 3개가 들어 있어서 높다.

### 아직 한 군집에 다른 작동이 남은 사례

- `C01` 토양 롤링 및 매립, 단위 12, 실루엣 0.103. 복토 바퀴, 제초 케이지, 롤러 압입이 중심이지만 `the soil digging weeding structure is driven to turn over`와 `the weed removing wheel removes weeds in the soil`도 같이 있다.
- `C03` 토양 피복 및 뒤집기. 심층 매몰, 복토, 표토 뒤집기, Direct CN106688347A의 겉흙 투척, 짚 매몰이 한 이름 아래 있다.
- `C06` 토양 경운 및 경작. 로터리·천경 제초와 `push the soil deposited on the field level and the topsoil`이 같이 있다.
- `C07` 식생의 토양 압입 및 매립, 실루엣 -0.020. 압입·굴착 매립 옆에 줄기 이송 드럼과 다기관 구성 문장이 있다. Gemma coherence는 medium이다.
- `C09` 잡초의 토양 혼합 및 매립, 실루엣 -0.010. 흙과 섞어 묻는 문장과 `secondary intertillage ... mixed roots ... cut off`가 같이 있다.
- `C12` 토양 이동 및 반전. 표토를 보호 구역으로 옮기는 문장과 깊은 굴착 문장이 같이 있다.
- `C21`은 판형 파쇄와 복토판이, `C27`은 쟁기와 갈퀴가 각각 두 문장으로 묶였다.

흙 속으로 누르거나 묻는 문장은 이번에도 한 군집에 모이지 않았다. 롤러 압입은 C01, 누름 톱니·삽입 압입은 C29, 잡초 매립은 C14, 심층 매몰과 Direct 겉흙 투척은 C03에 있다.

Gemma 명칭은 저장값을 고치지 않았다. `측면 배제`, `토양 중쇄`처럼 어색한 출력도 그대로 두었다.

## 9. 산출 파일

- 실행 코드: `04_src/weeding_card/run_w2_evidence_cluster_relevant.py`
- 파라미터: `00_params.json`
- 기능 테이블: `01_functions.csv`
- 임베딩·유사도: `02_unit_embeddings.npy`, `02_function_embeddings.npy`, `02_function_similarity.npy`, `02_function_neighbors_top5.csv`
- 군집 비교·상세: `03_cluster_method_compare.csv`, `03_cluster_detail.csv`, `03_cluster_members.csv`
- Gemma 명명: `04_gemma_names.json`, `04_gemma_names.csv`
- 통합 테이블: `05_integrated.csv`
- 기술현황: `06_status_by_mechanism.csv`, `06_means_by_mechanism.csv`, `06_demand_by_mechanism.csv`
- 그림: `figures/`

