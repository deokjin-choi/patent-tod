# W2 Related 73건 Evidence 군집 기술현황

> 2026-12-26. 대상은 W2 Related 73건의 카드 functions 전체다.
> 임베딩 입력은 `evidence.quote`만 사용했다. 기술동작 사전, 요약, 표준화, 딕셔너리 매핑은 하지 않았다.
> 임베딩 모델은 로컬 캐시 `sentence-transformers/all-mpnet-base-v2`이다. 캐시 위치는 `/mnt/d/hf_cache/hub`이다. 같은 캐시에 `all-MiniLM-L6-v2`, `paraphrase-MiniLM-L6-v2`, `AI-Growth-Lab/PatentSBERTa`도 있었다. 짧은 영어 Evidence 문장의 군집화에는 MTEB clustering 점수가 확인된 `all-mpnet-base-v2`를 썼다.
> 군집 명명에만 Mac Studio `gemma4:31b-it-q4_K_M`을 호출했다. 온도 0, think 끔.
> 원본 카드·팩트·방법 C는 수정하지 않았다. 산출은 `05_data/agri/w1-w3-cpc/w2_evidence_cluster/`에 있다.

작동 방식은 Evidence 군집의 공통 특성을 Gemma가 명명한 값이다. 기술동작은 군집 중심에 가까운 실제 Evidence이고, 대표 구현 수단은 그 대표 기능의 기존 `means`다.

## 1. 데이터

- 특허 73건, 기능 373개, 군집 단위 365개
- 같은 특허 안에서 Evidence 문장이 같으면 군집화에서는 한 단위로 두고, 원래 기능과의 연결은 유지했다.
- 희소 기술과 이상치는 삭제하지 않았다.

## 2. 군집화 방법 비교

선정: `hac_complete` / distance_threshold=0.75. 군집 수 49, Silhouette 0.072, 평균 군집 내 유사도 0.472, 미분류 0, 안정성 ARI 0.315.
자동 점수 1위는 `kmeans` / k=8 였다. 대표 Evidence의 기술 일관성을 본 뒤 최종 방법을 바꿨다.
자동 점수는 미분류 0과 낮은 단독 비율 때문에 K-means k=8을 앞에 두었다. 그러나 대표 Evidence를 읽으면 조향·전동과 토양 작업이 한 군집에 섞인다. 계층적 average linkage는 거리 임계값을 올려도 연쇄적으로 거대 군집을 만든다. complete linkage와 거리 임계값 0.75는 압입·절단·쇄토·북주기·고랑 메움·굴취 피복이 갈라지고, 희소 사례와 단독 군집을 삭제하지 않는다.

| 방법 | 파라미터 | 군집 수 | Silhouette | 평균 군집 내 유사도 | 미분류 수 | 안정성 | 선정 여부 |
|---|---|---|---|---|---|---|---|
| kmeans | k=8 | 8 | 0.050 | 0.409 | 0 | 0.507 |  |
| kmeans | k=10 | 10 | 0.068 | 0.409 | 0 | 0.422 |  |
| kmeans | k=28 | 28 | 0.072 | 0.462 | 0 | 0.284 |  |
| kmeans | k=16 | 16 | 0.059 | 0.429 | 0 | 0.365 |  |
| kmeans | k=12 | 12 | 0.064 | 0.405 | 0 | 0.389 |  |
| kmeans | k=14 | 14 | 0.057 | 0.427 | 0 | 0.341 |  |
| hac_complete | distance_threshold=0.8 | 39 | 0.061 | 0.448 | 0 | 0.282 |  |
| kmeans | k=18 | 18 | 0.057 | 0.430 | 0 | 0.313 |  |
| hac_average | distance_threshold=0.8 | 10 | 0.102 | 0.393 | 0 | 0.823 |  |
| kmeans | k=24 | 24 | 0.059 | 0.443 | 0 | 0.272 |  |
| kmeans | k=20 | 20 | 0.064 | 0.425 | 0 | 0.263 |  |
| hac_complete | distance_threshold=0.75 | 49 | 0.072 | 0.472 | 0 | 0.315 | 선정 |

전체 비교표: `03_cluster_method_compare.csv`.

![complete linkage dendrogram](w2-evidence-cluster-figures/dendrogram_hac_complete.png)

![average linkage dendrogram](w2-evidence-cluster-figures/dendrogram_hac_average.png)

![cluster sizes](w2-evidence-cluster-figures/cluster_sizes.png)

![PCA](w2-evidence-cluster-figures/pca_clusters.png)

## 3. 군집별 대표 Evidence와 명명

| cluster_id | 기능 수 | 고유 특허 수 | 작동 방식 | 대표 Evidence | 중심 유사도 | coherence |
|---|---|---|---|---|---|---|
| C01 | 42 | 25 | 토양 롤링 및 전전 | the soil digging weeding structure is driven to turn over | 0.833 | medium |
| C02 | 29 | 20 | 토양 파쇄 및 반전 | can complete soil loosening, weeding, topdressing and ridging operation in a potato field | 0.795 | high |
| C03 | 24 | 19 | 토양 파쇄 및 쇄토 | used in tools for loosening the upper and rolling down the underlying soil layers, leveling its surface and destroying weeds | 0.809 | high |
| C04 | 23 | 20 | 회전 경운 및 쟁기질 | The soil covering plate (13) corresponding to the ditching knife (12) | 0.795 | high |
| C05 | 12 | 11 | 토양 및 잡초 물리적 변위 | soil digging, crushing and weeding are carried out on the inter-plant weed | 0.781 | medium |
| C06 | 12 | 9 | 동력 전달 및 구동 | 3rd power transmission shaft 19 drives wheel 13 rotation of hoing the fields | 0.804 | medium |
| C07 | 12 | 11 | 토양 굴착 및 铲질 | then deep soil is dug downwards continuously | 0.790 | high |
| C08 | 11 | 10 | 잡초 토양 매립 | the weeds pulled up is buried in the earth | 0.807 | high |
| C09 | 11 | 10 | 회전 절단 및 경운 | rotating cutter head can chop and turn up the surface layer between the rows of crops to remove the weeds between the rows | 0.810 | medium |
| C10 | 11 | 9 | 열간 경운 | with inter-row cultivation simultaneously with cutting weeds | 0.829 | high |
| C11 | 10 | 7 | 파종 및 토양 피복 | seeds are sown in the moist soil layer on a compacted bed | 0.882 | high |
| C12 | 9 | 7 | 없음 | field surface is treated with a continuous herbicide based on glyphosate | 0.751 | low |
| C13 | 9 | 8 | 비료 배분 및 살포 | a fertilizer distributor (8) is arranged at the lower surface of the fertilizer bucket (1) | 0.815 | medium |
| C14 | 8 | 7 | 프레임 구성 요소의 고정 연결 | the front end fixedly connected with traction frame 2 of main frame 1 | 0.793 | high |
| C15 | 8 | 7 | 토양 이동 및 평탄화 | shift the top layer of soil into the protective zones with the simultaneous hilling | 0.806 | medium |
| C16 | 8 | 7 | 토양 피복 및 밀봉 | so that the weeds are buried in the soil deep layer | 0.817 | medium |
| C17 | 8 | 6 | 없음 | secondary intertillage is carried out, soil is turned at a depth of 2-3 cm and the mixed roots of the Chinese chive seedlings are cut off | 0.789 | low |
| C18 | 8 | 3 | 식물 추출 및 적치 | the dug-out spartina alterniflora with the roots and the mud are accumulated on the ground | 0.885 | high |
| C19 | 9 | 4 | 구거 충진 및 다짐 | after sowing is completed, the ditches are filled and compacted through the burying mechanism | 0.879 | high |
| C20 | 8 | 6 | 두둑 형성 | reinforcing and compacting the waterproof ridge until a permanent ridge is formed | 0.826 | high |
| C21 | 7 | 5 | 회전 운동 | along with the rotation of the rotating seat 11 driving the triangular | 0.731 | high |
| C22 | 6 | 6 | 롤러 기반 회전 및 이동 | rotation axis 7 on pressure limited depth roller 8 drives the screw conveyor shaft of can fertilizer 10 to rotate, fertilizer is mixed in soil | 0.826 | medium |
| C23 | 6 | 4 | 화학 물질 살포 및 투입 | before the Bupleurum seeds germinate, when there are many weeds in the field, spray Prozac WP | 0.769 | medium |
| C24 | 6 | 5 | 수동 및 기계적 구동 이동 | turning the screw (20) drives the beam (22) to move up and down | 0.801 | medium |
| C25 | 6 | 6 | 가이드 및 깊이 조절 휠 어셈블리 | a guide wheel (1), a fixed rod (2), a rotary rod (3) | 0.808 | high |
| C26 | 6 | 5 | 절단 | the cutting and crushing device (2) The leguminous weed stalks are chopped and then transported into the material box | 0.785 | high |
| C27 | 6 | 4 | 짚 처리 | straw or straw are thrown off after sprouting, and apply compound fertilizer | 0.809 | high |
| C28 | 5 | 4 | 토양 반전 및 경운 | ploughed after in next year, spring is spent Turn over and bury | 0.856 | high |
| C29 | 5 | 3 | 작물 재배 및 수확 주기 | Peaceful root of purple-flowered peucedanum sowing is carried out between March December | 0.922 | medium |
| C30 | 4 | 3 | 나이프 및 타인을 이용한 토양 루즈닝 | two loosening knives for loosening and knitting the heels of the graves | 0.760 | medium |
| C31 | 4 | 4 | 토양 중쇄 및 잡초 제거 | realize the efficient removal of weeds at the near-seedling end without damaging seedlings | 0.826 | high |
| C32 | 4 | 4 | 노즐을 통한 유체 분사 | water is pumped from the water tank and is sprayed out | 0.773 | high |
| C33 | 3 | 2 | 모터 동작의 무선 원격 제어 | realizes the turning action of direct current drive remote control electricity hoe | 0.824 | high |
| C34 | 3 | 1 | 액추에이터 기반 위치 조정 | cause the elevation actuator to adjust an elevation of the dispatching implement | 0.793 | high |
| C35 | 3 | 3 | 액체 분사 | plurality of liquid spraying heads are uniformly distributed on the distribution support plate | 0.819 | high |
| C36 | 3 | 3 | 위치 고정 및 연결 | the second positioning bolts are matched and connected with the second positioning screw holes | 0.777 | medium |
| C37 | 3 | 2 | 부품 부착 및 연결 | the rear of transplanter crossbeam (1) is through leg joint with ... cut membrane device (40) | 0.883 | medium |
| C38 | 3 | 1 | 예초 및 전전 | treating the middle and low tidal flat areas by adopting a mowing and turning method | 0.871 | low |
| C39 | 3 | 3 | 랙 및 프레임 구조 | the transmission mechanism is arranged on the rack and is used for being connected with a power source | 0.792 | medium |
| C40 | 2 | 2 | 표면 피복 | by the whole covering with plastic film in ground and face | 0.828 | high |
| C41 | 2 | 2 | 추비 | 2 top dressings are carried out in the growth period | 0.839 | high |
| C42 | 2 | 2 | 지면 거리 및 표면 상태 감지 | used to sense changes in paddy field elevation and mud surface hardness signals | 0.860 | high |
| C43 | 2 | 1 | 배수로 굴착 칼날 및 주행 휠의 가로 방향 배치 | three ditching knives (12) are arranged along the width direction | 0.847 | high |
| C44 | 2 | 2 | 높이 조절 | the height of the front shovel is changed, the depth of the device for digging can be adjusted | 0.854 | high |
| C45 | 1 | 1 | 세척 후 함침 | is impregnated using thimerosal It using after distilled water flushing | 1.000 | high |
| C46 | 1 | 1 | 인버터를 통한 직류-교류 변환 | battery (18) is connected to an inverter (19) to convert direct current into alternating current | 1.000 | high |
| C47 | 1 | 1 | 건강한 차나무 줄기 선택 | selecting sturdy stem, no disease and pests harm and flourishing tea tree | 1.000 | high |
| C48 | 1 | 1 | 스로틀 조절 바 튜닝 | Starting Mini Diesel Engine slowly tunes up throttle adjustment bar from small | 1.000 | high |
| C49 | 1 | 1 | 박테리아 분말 살포 | uniformly scattering bacterial powder containing active saccharomycetes on vegetation | 1.000 | high |

## 4. 작동 방식별 기술현황

| 작동 방식 | 대표 기술동작 | 대표 구현 수단 | 대표 특허 | 특허 수 | 비중 |
|---|---|---|---|---|---|
| 토양 롤링 및 전전 | the soil digging weeding structure is driven to turn over | driven gear | CN117501865A | 25 | 34.2% |
| 토양 파쇄 및 반전 | can complete soil loosening, weeding, topdressing and ridging operation in a potato field | rotary tillage soil loosening device | CN110972578A | 20 | 27.4% |
| 회전 경운 및 쟁기질 | The soil covering plate (13) corresponding to the ditching knife (12) | soil covering plate | CN117678417A | 20 | 27.4% |
| 토양 파쇄 및 쇄토 | used in tools for loosening the upper and rolling down the underlying soil layers, leveling its surface and destroying weeds | working body made in the form of a ring | RU182865U1 | 19 | 26.0% |
| 토양 및 잡초 물리적 변위 | soil digging, crushing and weeding are carried out on the inter-plant weed | earth digging and weeding structure | CN117501865A | 11 | 15.1% |
| 토양 굴착 및 铲질 | then deep soil is dug downwards continuously | amphibious excavator | CN115251029A | 11 | 15.1% |
| 잡초 토양 매립 | the weeds pulled up is buried in the earth | by hand | CN108293762A | 10 | 13.7% |
| 회전 절단 및 경운 | rotating cutter head can chop and turn up the surface layer between the rows of crops to remove the weeds between the rows | cutter head with blades | CN106688347A | 10 | 13.7% |
| 동력 전달 및 구동 | 3rd power transmission shaft 19 drives wheel 13 rotation of hoing the fields | hoe the fields wheel | CN105874931A | 9 | 12.3% |
| 열간 경운 | with inter-row cultivation simultaneously with cutting weeds | not_specified | RU2758517C1 | 9 | 12.3% |
| 비료 배분 및 살포 | a fertilizer distributor (8) is arranged at the lower surface of the fertilizer bucket (1) | fertilizer distributor | CN122477806A | 8 | 11.0% |
| 파종 및 토양 피복 | seeds are sown in the moist soil layer on a compacted bed | not_specified | RU2612440C1 | 7 | 9.6% |
| 없음 | field surface is treated with a continuous herbicide based on glyphosate | continuous herbicide based on glyphosate | RU2758517C1 | 7 | 9.6% |
| 프레임 구성 요소의 고정 연결 | the front end fixedly connected with traction frame 2 of main frame 1 | traction frame | CN110972578A | 7 | 9.6% |
| 토양 이동 및 평탄화 | shift the top layer of soil into the protective zones with the simultaneous hilling | not_specified | RU2612440C1 | 7 | 9.6% |
| 토양 피복 및 밀봉 | so that the weeds are buried in the soil deep layer | dig mechanism | CN110741803A | 7 | 9.6% |
| 없음 | secondary intertillage is carried out, soil is turned at a depth of 2-3 cm and the mixed roots of the Chinese chive seedlings are cut off | by hand | CN111802202A | 6 | 8.2% |
| 두둑 형성 | reinforcing and compacting the waterproof ridge until a permanent ridge is formed | reinforcing and compacting | CN111990143A | 6 | 8.2% |
| 롤러 기반 회전 및 이동 | rotation axis 7 on pressure limited depth roller 8 drives the screw conveyor shaft of can fertilizer 10 to rotate, fertilizer is mixed in soil | screw conveyor shaft of can fertilizer | CN105659955A | 6 | 8.2% |
| 가이드 및 깊이 조절 휠 어셈블리 | a guide wheel (1), a fixed rod (2), a rotary rod (3) | guide wheel | CN107667577A | 6 | 8.2% |
| 회전 운동 | along with the rotation of the rotating seat 11 driving the triangular | driving shaft | CN114846925A | 5 | 6.9% |
| 수동 및 기계적 구동 이동 | turning the screw (20) drives the beam (22) to move up and down | screw | CN109511291A | 5 | 6.9% |
| 절단 | the cutting and crushing device (2) The leguminous weed stalks are chopped and then transported into the material box | material box | CN113647240A | 5 | 6.9% |
| 구거 충진 및 다짐 | after sowing is completed, the ditches are filled and compacted through the burying mechanism | burying mechanism | CN120694013A | 4 | 5.5% |
| 화학 물질 살포 및 투입 | before the Bupleurum seeds germinate, when there are many weeds in the field, spray Prozac WP | Prozac WP | CN113243268A | 4 | 5.5% |
| 짚 처리 | straw or straw are thrown off after sprouting, and apply compound fertilizer | apply compound fertilizer | CN110214660A | 4 | 5.5% |
| 토양 반전 및 경운 | ploughed after in next year, spring is spent Turn over and bury | ploughing | CN107318405A | 4 | 5.5% |
| 토양 중쇄 및 잡초 제거 | realize the efficient removal of weeds at the near-seedling end without damaging seedlings | chain and adjustable elastic wire | CN121795165A | 4 | 5.5% |
| 노즐을 통한 유체 분사 | water is pumped from the water tank and is sprayed out | water pumping box | CN112534983A | 4 | 5.5% |
| 식물 추출 및 적치 | the dug-out spartina alterniflora with the roots and the mud are accumulated on the ground | amphibious excavator | CN115251029A | 3 | 4.1% |
| 작물 재배 및 수확 주기 | Peaceful root of purple-flowered peucedanum sowing is carried out between March December | by hand | CN107173021A | 3 | 4.1% |
| 나이프 및 타인을 이용한 토양 루즈닝 | two loosening knives for loosening and knitting the heels of the graves | loosening knives | CZ36480U1 | 3 | 4.1% |
| 액체 분사 | plurality of liquid spraying heads are uniformly distributed on the distribution support plate | liquid spraying heads on the distribution support plate | CN117501874A | 3 | 4.1% |
| 위치 고정 및 연결 | the second positioning bolts are matched and connected with the second positioning screw holes | interval adjustment mechanism | CN112586136A | 3 | 4.1% |
| 랙 및 프레임 구조 | the transmission mechanism is arranged on the rack and is used for being connected with a power source | transmission mechanism | CN113303046A | 3 | 4.1% |
| 모터 동작의 무선 원격 제어 | realizes the turning action of direct current drive remote control electricity hoe | transfer | CN105453728A | 2 | 2.7% |
| 부품 부착 및 연결 | the rear of transplanter crossbeam (1) is through leg joint with ... cut membrane device (40) | cut membrane device | CN119032701B | 2 | 2.7% |
| 표면 피복 | by the whole covering with plastic film in ground and face | plastic film | CN105145081A | 2 | 2.7% |
| 추비 | 2 top dressings are carried out in the growth period | selenium-rich fertilizer and organic fertilizer | CN108293762A | 2 | 2.7% |
| 지면 거리 및 표면 상태 감지 | used to sense changes in paddy field elevation and mud surface hardness signals | boat-type float and adjustment mechanism | CN121795165A | 2 | 2.7% |
| 높이 조절 | the height of the front shovel is changed, the depth of the device for digging can be adjusted | bolts | CN112534983A | 2 | 2.7% |
| 액추에이터 기반 위치 조정 | cause the elevation actuator to adjust an elevation of the dispatching implement | elevation actuator | WO2022132975A1 | 1 | 1.4% |
| 예초 및 전전 | treating the middle and low tidal flat areas by adopting a mowing and turning method | mowing and turning method | CN119121848A | 1 | 1.4% |
| 배수로 굴착 칼날 및 주행 휠의 가로 방향 배치 | three ditching knives (12) are arranged along the width direction | three ditching knives | CN117678417A | 1 | 1.4% |
| 세척 후 함침 | is impregnated using thimerosal It using after distilled water flushing | thimerosal and root-inducing powder | CN108293762A | 1 | 1.4% |
| 인버터를 통한 직류-교류 변환 | battery (18) is connected to an inverter (19) to convert direct current into alternating current | inverter | CN114097322A | 1 | 1.4% |
| 건강한 차나무 줄기 선택 | selecting sturdy stem, no disease and pests harm and flourishing tea tree | by hand | CN109644706A | 1 | 1.4% |
| 스로틀 조절 바 튜닝 | Starting Mini Diesel Engine slowly tunes up throttle adjustment bar from small | throttle adjustment bar | CN108925152A | 1 | 1.4% |
| 박테리아 분말 살포 | uniformly scattering bacterial powder containing active saccharomycetes on vegetation | none stated | CN120266622A | 1 | 1.4% |

비중은 전체 73건 대비이며, 한 특허가 여러 작동 방식에 들어갈 수 있다.

## 5. 작동 방식과 구현 수단

| 작동 방식 | 활용 가능한 구현 수단 | 고유 수단 수 | 관련 특허 수 |
|---|---|---|---|
| 토양 롤링 및 전전 | weeding blade, traction frame, weeding knives, pedal, handle, cut leaf device, loosening soil, weeding knife, motor, spiral ridging knife, weeding knife, loosen the soil knife, weeding cage, spring, weeding teeth, connecting rod I, weeding roller, profiling grass floating board, walking platform, weeding mechanism, multiunit air spring, weed removal wheel, broken soil and bury stubble wheel piece, deeply loosening and ridging intertillage weeding plough, straightening drum body, conveying drum, soil covering wheel, walking mechanism, blade, grass pressing plate, weed control shovel, knife blade, second grass winding wire, driven gear, grass cutting blades, dispersing rods, weeding shovel, deep weeder, shoulder blade, traction unit, weed collecting screw, spiral weed chopping knife | 41 | 25 |
| 토양 파쇄 및 반전 | by hand, burying device, covering device, suppression dress set, cutter tooth of hoeing up weeds, hoe, temperature and humidity sensor, soil moisture detection, CO, soil compaction mechanism, rotary tillage soil loosening device, mechanically ploughing and weeding, farmyard manure, rotary tiller, rooter, floating soil pull, large soil floating discs, soil covering mechanism, none stated, rotary tillage and deep groove cutting, ditcher, inter-row weeding wheels, return element, mowing, plowing | 23 | 20 |
| 토양 파쇄 및 쇄토 | rear 3 hangs, limit deep land wheel, hoe, draw beam, shaved knife and nail rake frame, slider motion on the slide rail, packing auger, furrow opener, traction frame, towing beam, compacting device, tractor, three-point suspension structure, soil loosening mechanism, leveling device, elevation adjusting push rod, hydraulic pressure, working body made in the form of a ring, lifting hydraulic cylinder, transmission assembly | 20 | 19 |
| 회전 경운 및 쟁기질 | broken soil rotary tillage device, cylindrical rotary tiller, main plough assembly, middle colter, dig mechanism, earthing up device, grass pressing shovel, packing auger, hack wheel, depth-limiting land-leveling mechanism, second plough body, first plough body, ridge-bottom weeding cutter group, rotary tillage assembly, soil covering plate, grass burying assembly, adjustment mechanism, right and left plough body, two-track tooth harrows, limiter of the depth of soil loosening, tooth harrows, dispatching implement | 22 | 20 |
| 토양 및 잡초 물리적 변위 | intertillage, expansion link, rake body, straw-collecting device, weeder, weeds Ya Cha mechanism, excavator, furrow opener, ridge-side weeding cutter group, profiling ridging component, earth digging and weeding structure, bidirectional variable-pitch auger | 12 | 11 |
| 동력 전달 및 구동 | hoe the fields wheel, transmission part, flexible axle, driving engine, first hydraulic jack, Elevating mechanism, commutation oil cylinder, driving wheel, motor, first hydraulic cylinder, second hydraulic cylinder, driving motor, linkage crankshaft and transmission piece | 12 | 9 |
| 토양 굴착 및 铲질 | shovel head and soil heaping board, rotation spade blade for burying device, drilling or bunch planting, part of digging, middle colter, left colter, right colter, shaved knife, front shovel, amphibious excavator, scarification shovel, loosening shovels, none stated | 11 | 11 |
| 잡초 토양 매립 | root stubble shredding unit, by hand, cylindrical rotary tiller, weeds pressure plate, broken net, inter-row weeding wheels, wheel-shaped rolling body with pressing piece, bidirectional variable-pitch auger | 8 | 10 |
| 회전 절단 및 경운 | camera head, weeds acquisition camera, push-rod electric machine I, cutter head with blades, straw-collecting device, transmission V-belt, knob, mowing-apparatus, cut off mechanism, detector, rotary cultivator | 11 | 10 |
| 열간 경운 | bury green grass or young crops, double-row cultivation method with large ridges, by hand, beating blades, corn hill planter, corn harvester, wheat pressing machine, not_specified | 8 | 9 |
| 파종 및 토양 피복 | seed dressing, channel of sowing, lower seed hole, sown into cave, Earthing, saline water, drill seeding or broadcast seeding, not_specified, plowing | 9 | 7 |
| 없음 | shallow intertillages, long regulator, by hand, uniformly sprinkle, natural grass growing and real-time cutting, small soil floating discs, continuous action herbicide, disc tools, continuous herbicide based on glyphosate | 9 | 7 |
| 비료 배분 및 살포 | by hand, helical blade, none, atomizing nozzle, fertilizer distributor, fertilizer bucket, applicator, not_specified | 8 | 8 |
| 프레임 구성 요소의 고정 연결 | double wheel hub electric drive mechanical platform, autonomous steering mechanism, movable block in the mobile space, traction frame, traveling device, main wheel, external traction mechanism, rotation actuator | 8 | 7 |
| 토양 이동 및 평탄화 | suppression limited depth roller, by hand, deeply turned to bury the fallen leaves and weeds, none stated, leveling plate, not_specified | 6 | 7 |
| 토양 피복 및 밀봉 | front electric wheeled hoe and rear electric wheeled hoe, sealing soil cover, cover the soil with 3-5cm, irrigation system, dig mechanism, electric fertilizer discharging device, drips irrigation wheel assembly, none stated | 8 | 7 |
| 없음 | hilling, squatting seedling device, by hand, wide-narrow row planting method, degree of depth adjustment mechanism, sowing, branch transplanting mechanism | 7 | 6 |
| 식물 추출 및 적치 | amphibious excavator, deep soil cover, deeply turning, deeply turning, flattening and finely crushing, deep burying method, manual pulling-out method | 6 | 3 |
| 구거 충진 및 다짐 | spiral ridging knife and furrow breast boards, by hand, soil covering device, fertilizing shovel, disseminator, water tank and outlet pipe, burying mechanism | 7 | 4 |
| 두둑 형성 | droping irrigating pipe, drip irrigation belt, soil ridge, waterproof ridge, reinforcing and compacting, ridging plate, not_specified, wheel with a conical rim | 8 | 6 |
| 회전 운동 | driving shaft, body, cutter assemblies, driving mechanism, scarifiers on the rotary shaft, set of rotating shoulder stars or rotating shoulder discs, vertical rotation part | 7 | 5 |
| 롤러 기반 회전 및 이동 | screw conveyor shaft of can fertilizer, sowing control sleeve, shifting roller, automatic profiling system, grass pressing mechanism, roller structure | 6 | 6 |
| 화학 물질 살포 및 투입 | Trichoderma harzianum and others, by hand, sealant, Prozac WP, aqueous solution of ammonium nitrate, alcohol stillage and生物, sowing | 6 | 4 |
| 수동 및 기계적 구동 이동 | connecting rod, joystick, transmission device, screw, handle, steering handle | 6 | 5 |
| 가이드 및 깊이 조절 휠 어셈블리 | handrail, guide wheel, tail wheel elevating lever, depth wheel subassembly, bearing rod structure, copying depth wheels | 6 | 6 |
| 절단 | cut portion, cutting and crushing device, material box, cutting assembly, smashing mechanism, disk implements | 6 | 5 |
| 짚 처리 | medicine-chest device, straw or straw of one layer, apply compound fertilizer, deeply loosening and ridging intertillage weeding plough, stubble cleaning machine, vibration block | 6 | 4 |
| 토양 반전 및 경운 | by hand, ploughing, ploughs deeply 20~30cm, whole soil is turned over | 4 | 4 |
| 작물 재배 및 수확 주기 | by hand, harvest | 2 | 3 |
| 나이프 및 타인을 이용한 토양 루즈닝 | by hand, shoulder gate, loosening knives, cultivator tines | 4 | 3 |
| 토양 중쇄 및 잡초 제거 | soil loosening hoe straw articles, intertillage weeding, chain and adjustable elastic wire, working body with teeth | 4 | 4 |
| 노즐을 통한 유체 분사 | platform lower rotating sprinkler, discharge nozzle, water pumping box, fluid nozzles | 4 | 4 |
| 모터 동작의 무선 원격 제어 | transfer, antenna, wireless control MCU control unit | 3 | 2 |
| 액추에이터 기반 위치 조정 | elevation actuator, position sensor, linear position actuator | 3 | 1 |
| 액체 분사 | Articulated type weeder mechanical arm, chemical spraying mechanism bag, liquid spraying heads on the distribution support plate | 3 | 3 |
| 위치 고정 및 연결 | by hand, interval adjustment mechanism, device for fixing it | 3 | 3 |
| 부품 부착 및 연결 | liquid pumping units and infusion tubes, film-hanging roller, cut membrane device | 3 | 2 |
| 예초 및 전전 | by hand, mowing and turning method | 2 | 1 |
| 랙 및 프레임 구조 | front wheel and rear wheel, transport case, transmission mechanism | 3 | 3 |
| 표면 피복 | plastic film, cover | 2 | 2 |
| 추비 | selenium-rich fertilizer and organic fertilizer, liquid dung and human excrement | 2 | 2 |
| 지면 거리 및 표면 상태 감지 | boat-type float and adjustment mechanism, sensor | 2 | 2 |
| 배수로 굴착 칼날 및 주행 휠의 가로 방향 배치 | three ditching knives, walking wheels | 2 | 1 |
| 높이 조절 | bolts, 2 Kurbeln | 2 | 2 |
| 세척 후 함침 | thimerosal and root-inducing powder | 1 | 1 |
| 인버터를 통한 직류-교류 변환 | inverter | 1 | 1 |
| 건강한 차나무 줄기 선택 | by hand | 1 | 1 |
| 스로틀 조절 바 튜닝 | throttle adjustment bar | 1 | 1 |
| 박테리아 분말 살포 | none stated | 1 | 1 |

수단 문자열은 동일 문자열만 중복 제거했다. 추적표는 `06_means_trace.csv`다.

## 6. 작동 방식별 수요 충족 관계

| 작동 방식 | Direct | Substitute | Partial | 전체 고유 특허 수 |
|---|---|---|---|---|
| 토양 롤링 및 전전 | 1 | 8 | 16 | 25 |
| 토양 파쇄 및 반전 | 0 | 4 | 16 | 20 |
| 토양 파쇄 및 쇄토 | 0 | 6 | 13 | 19 |
| 회전 경운 및 쟁기질 | 0 | 7 | 13 | 20 |
| 토양 및 잡초 물리적 변위 | 0 | 3 | 8 | 11 |
| 동력 전달 및 구동 | 1 | 1 | 7 | 9 |
| 토양 굴착 및 铲질 | 0 | 3 | 8 | 11 |
| 잡초 토양 매립 | 0 | 8 | 2 | 10 |
| 회전 절단 및 경운 | 1 | 4 | 5 | 10 |
| 열간 경운 | 0 | 2 | 7 | 9 |
| 파종 및 토양 피복 | 0 | 0 | 7 | 7 |
| 없음 | 0 | 0 | 7 | 7 |
| 비료 배분 및 살포 | 0 | 0 | 8 | 8 |
| 프레임 구성 요소의 고정 연결 | 0 | 3 | 4 | 7 |
| 토양 이동 및 평탄화 | 0 | 4 | 3 | 7 |
| 토양 피복 및 밀봉 | 1 | 3 | 3 | 7 |
| 없음 | 0 | 1 | 5 | 6 |
| 식물 추출 및 적치 | 0 | 2 | 1 | 3 |
| 구거 충진 및 다짐 | 0 | 1 | 3 | 4 |
| 두둑 형성 | 0 | 0 | 6 | 6 |
| 회전 운동 | 0 | 1 | 4 | 5 |
| 롤러 기반 회전 및 이동 | 0 | 4 | 2 | 6 |
| 화학 물질 살포 및 투입 | 0 | 0 | 4 | 4 |
| 수동 및 기계적 구동 이동 | 0 | 2 | 3 | 5 |
| 가이드 및 깊이 조절 휠 어셈블리 | 0 | 0 | 6 | 6 |
| 절단 | 0 | 0 | 5 | 5 |
| 짚 처리 | 0 | 1 | 3 | 4 |
| 토양 반전 및 경운 | 0 | 1 | 3 | 4 |
| 작물 재배 및 수확 주기 | 0 | 2 | 1 | 3 |
| 나이프 및 타인을 이용한 토양 루즈닝 | 0 | 0 | 3 | 3 |
| 토양 중쇄 및 잡초 제거 | 0 | 0 | 4 | 4 |
| 노즐을 통한 유체 분사 | 0 | 2 | 2 | 4 |
| 모터 동작의 무선 원격 제어 | 0 | 1 | 1 | 2 |
| 액추에이터 기반 위치 조정 | 0 | 1 | 0 | 1 |
| 액체 분사 | 0 | 0 | 3 | 3 |
| 위치 고정 및 연결 | 0 | 1 | 2 | 3 |
| 부품 부착 및 연결 | 0 | 1 | 1 | 2 |
| 예초 및 전전 | 0 | 1 | 0 | 1 |
| 랙 및 프레임 구조 | 0 | 1 | 2 | 3 |
| 표면 피복 | 0 | 0 | 2 | 2 |
| 추비 | 0 | 1 | 1 | 2 |
| 지면 거리 및 표면 상태 감지 | 0 | 1 | 1 | 2 |
| 배수로 굴착 칼날 및 주행 휠의 가로 방향 배치 | 0 | 0 | 1 | 1 |
| 높이 조절 | 0 | 1 | 1 | 2 |
| 세척 후 함침 | 0 | 1 | 0 | 1 |
| 인버터를 통한 직류-교류 변환 | 0 | 1 | 0 | 1 |
| 건강한 차나무 줄기 선택 | 0 | 0 | 1 | 1 |
| 스로틀 조절 바 튜닝 | 0 | 0 | 1 | 1 |
| 박테리아 분말 살포 | 0 | 1 | 0 | 1 |

관계 이름은 기존 Method C `W2_relation`을 그대로 썼다.

## 7. 기술적 일관성 검토

이질적이거나 명명이 불분명한 군집:

- `C12` 없음 (coherence=low, intra=0.382303, min=0.252085)
  - field surface is treated with a continuous herbicide based on glyphosate
  - field surface is treated with a continuous action herbicide based on Roundup
  - adopt the Inter-tillage styles of loose surface layer soil to carry out surface tillage
  - the orchard soil management is carried out by adopting a natural grass growing
  - small floating soil disk blocks the soil of the front fertilizing disk flying
  - soil is clapped to basal dressing after removing grass, and uniformly sprinkle lime
  - surface of the field in the autumn period is treated with disc tools
  - impregnated in long regulator, thereafter, then it is fixed by being put into soil
- `C17` 없음 (coherence=low, intra=0.413487, min=0.272047)
  - secondary intertillage is carried out, soil is turned at a depth of 2-3 cm and the mixed roots of the Chinese chive seedlings are cut off
  - be provided with seedling case and branch transplanting mechanism (41)
  - the height of the ridging plate can meet different planting requirements
  - late growth stage combines intertillage to plant base portion hilling
  - planting the small blocks in a field, planting rhizoma atractylodis seedlings by adopting a wide-narrow row planting method
  - cutting off the mixed leaves around the hotbed chives seedling cluster by adopting a squatting seedling device
  - Sowing plant seeds into the planting areas according to the ratio
  - cutting rootstocks into a plurality of small blocks with 1-3 buds each
- `C21` 회전 운동 (coherence=high, intra=0.426279, min=0.30495)
  - along with the rotation of the rotating seat 11 driving the triangular
  - the left and right sides rotate in the vertical direction
  - rotary shaft is rotatably arranged in the cultivation shell, and a plurality of scarifiers
  - the body can rotate around the axial direction of the body
  - driving mechanism is connected with the cutter assembly and is used for driving the cutter assembly to rotate
  - set of rotary shouldered stars or rotary shouldered discs, used for weaving, loosening and adjusting the sides
  - make the knife tackless can rotate around the axial direction of body along with the body to press the earth
- `C23` 화학 물질 살포 및 투입 (coherence=medium, intra=0.425462, min=0.295326)
  - before the Bupleurum seeds germinate, when there are many weeds in the field, spray Prozac WP
  - germination of weeds is stimulated by irrigation with an aqueous solution
  - followed by sowing of plants with high allelopathic properties
  - After planting and sowing of Bupleurum chinensis, spray sealant
  - Fertilizer is added when bearing fruit
  - every plant of passion fruit sapling applies the dilute urea solution
- `C25` 가이드 및 깊이 조절 휠 어셈블리 (coherence=high, intra=0.432273, min=0.303748)
  - a guide wheel (1), a fixed rod (2), a rotary rod (3)
  - depth wheel subassembly (2) are used for adjusting the height of frame
  - copying depth wheels, for copying and guiding the work unit in the working mode
  - bearing rod structure (4) for traction
  - Tail wheel can be made to increase or decline at a distance from rack
  - can advance by travel wheel 15 with hand steered handrail 7
- `C30` 나이프 및 타인을 이용한 토양 루즈닝 (coherence=medium, intra=0.376936, min=0.26628)
  - two loosening knives for loosening and knitting the heels of the graves
  - shoulder gate for skinning and peak loosening parts of graves
  - cultivator tines in this row in order to loosen the second row
  - sweet potato kind rattan is placed on ridge
- `C32` 노즐을 통한 유체 분사 (coherence=high, intra=0.420838, min=0.340713)
  - water is pumped from the water tank and is sprayed out
  - fluid nozzles in fluid communication with the fluid holding tank, wherein each
  - discharge nozzle to apply fertilizer
  - realize double; two shower nozzle (13) and the weeds within the scope
- `C34` 액추에이터 기반 위치 조정 (coherence=high, intra=0.410377, min=0.377322)
  - cause the elevation actuator to adjust an elevation of the dispatching implement
  - position sensor configured to detect a position of the dispatching implement relative to a crop row
  - linear position actuator alters the linear position of one or more row units
- `C36` 위치 고정 및 연결 (coherence=medium, intra=0.327041, min=0.250727)
  - the second positioning bolts are matched and connected with the second positioning screw holes
  - equipped with a device for fixing it in the required position along the teeth
  - from base portion folding Disconnected scape
- `C38` 예초 및 전전 (coherence=low, intra=0.531646, min=0.427475)
  - treating the middle and low tidal flat areas by adopting a mowing and turning method
  - dividing a treatment area into a high tidal flat area, a middle tidal flat area
  - collecting, sorting and analyzing hydrological and geological data, tidal water conditions
- `C39` 랙 및 프레임 구조 (coherence=medium, intra=0.395575, min=0.349935)
  - the transmission mechanism is arranged on the rack and is used for being connected with a power source
  - The rack device includes the bottom plate frame 4, the front wheel 1, the rear wheel 2
  - fixed welding in the left bottom of delivery box has the transport plate
- `C40` 표면 피복 (coherence=high, intra=0.369666, min=0.369666)
  - by the whole covering with plastic film in ground and face
  - After the Chaihu spray sealant is finished, cover the cabin surface
- `C41` 추비 (coherence=high, intra=0.408832, min=0.408832)
  - 2 top dressings are carried out in the growth period
  - topdressing is carried out for 3 times every year, earthing-up is combined to prevent lodging
- `C43` 배수로 굴착 칼날 및 주행 휠의 가로 방향 배치 (coherence=high, intra=0.435392, min=0.435392)
  - three ditching knives (12) are arranged along the width direction
  - walking wheels (10) are arranged on the outer sides

최근접 Evidence 유사도 0.80 이상인데 군집이 갈린 사례는 없다. 기능 단위 최근접 이웃 코사인 중앙값은 0.652이고, 0.80 이상인 기능은 12.9%다.

## 8. 군집이 기술적으로 의미 있는 차이를 보이는가

일부 군집은 물리적 작동이 비교적 잘 갈린다.

| 군집 | Gemma 명칭 | 읽히는 작동 |
|---|---|---|
| C08 | 잡초 토양 매립 | 뽑거나 자른 잡초를 흙 속에 묻음. Substitute 8건 |
| C09 | 회전 절단 및 경운 | 커터 헤드·절단 원통이 표층을 자르고 뒤집음 |
| C15 | 토양 이동 및 평탄화 | 표토를 보호 구역·두둑 쪽으로 옮김 |
| C16 | 토양 피복 및 밀봉 | 흙을 덮거나 Direct의 겉흙 투척이 포함됨 |
| C18 | 식물 추출 및 적치 | 스파르티나 굴취·적치·복토 |
| C19 | 구거 충진 및 다짐 | 고랑에 흙을 채우고 다짐 |
| C20 | 두둑 형성 | 두둑을 쌓고 다짐 |
| C26 | 절단 | 줄기·그루터기 절단 및 분쇄 |
| C28 | 토양 반전 및 경운 | 이듬해 경운·반전 |

카드 functions 전체를 넣었기 때문에 제초 작동과 별개인 군집도 함께 나왔다. C06 동력 전달, C14 프레임 연결, C13 시비, C11 파종, C23 약제 살포, C32·C35 액체 분사, C45–C49 단독 사례가 그것이다. 이 군집들은 삭제하지 않았다.

### 서로 다른 기술이 한 군집에 들어간 사례

- `C01` 토양 롤링 및 전전, 특허 25건. 중심 근처에는 제초 바퀴의 구름·매몰 문장이 있으나, 같은 군집에 `when weeding, the weeding device moves forward`, 절단 날, 예취 카메라성 보조 문장까지 들어 있다. Gemma coherence는 medium이다. 명칭의 `전전`은 모델 출력 그대로다.
- `C04` 회전 경운 및 쟁기질. 대표 Evidence는 복토판 문장인데, 군집 안에는 로터리 파쇄, 쟁기, 써레, 그리고 `grass pressing teeth further press the pulled grass into the soil`이 함께 있다.
- `C05` 토양 및 잡초 물리적 변위. 포기 사이 굴착 제초, 절단 잡초 압입, 오거 이송이 한 이름 아래 묶였다. coherence medium.
- `C10` 열간 경운. 중경 제초와 파종 문장이 같이 있다.
- `C12`, `C17`은 Gemma가 공통 작동을 찾지 못해 명칭을 `없음`, coherence `low`로 두었다. 지시대로 억지 명명을 하지 않은 검토 대상이다.

### 유사한 기술이 여러 군집으로 나뉜 사례

흙 속으로 누르거나 묻는 문장은 한 군집에 모이지 않았다.

- `the weeding roller presses the weeds into the mud` → C01
- `the weeding cage 2 rolls the weeds between the rows into the soil` → C01
- `grass pressing teeth further press the pulled grass into the soil` → C04
- `straw or weeds left on the surface after being treated by the rotary cultivator can be pressed into soil` → C04
- `The weeds cut are nuzzled in soil` → C05
- `the weeds pulled up is buried in the earth` → C08
- `so that the weeds are buried in the soil deep layer` → C16

롤러 압입(C01)과 누름 톱니 압입(C04)의 코사인은 0.489다. 매립(C08)과 심층 매몰(C16)의 코사인은 0.598이다. 임베딩이 같은 물리 결과보다 주변 표현(롤러/이빨/경운/피복)을 더 가깝게 본 결과다.

Direct CN106688347A의 겉흙 투척 문장은 C16에 들어갔다. 같은 특허의 절단 기능은 C09, 견인 기능은 C01에 있다. 한 특허가 여러 작동 방식에 걸치는 것은 기능 단위 군집화의 결과다.

Gemma 명칭은 저장값을 고치지 않았다. `토양 굴착 및 铲질`, `예초 및 전전`처럼 한국어가 어색한 출력도 그대로 두었다.

## 9. 카드 속성 기술현황

대상은 8절에서 물리적 작동이 비교적 잘 갈린다고 본 군집이다. `C08` 잡초 토양 매립, `C09` 회전 절단 및 경운, `C15` 토양 이동 및 평탄화, `C16` 토양 피복 및 밀봉, `C18` 식물 추출 및 적치, `C19` 구거 충진 및 다짐, `C20` 두둑 형성, `C26` 절단, `C28` 토양 반전 및 경운.

구현 수단은 다시 군집화하지 않았다. 특허 카드에 이미 있는 `form_factor`(장치 형태), `power_source`(동력원), `host_dependency`(모기계 의존성), `operating_environment`(작업 환경), `infrastructure_requirements`(필요 인프라)를 그대로 썼다.

집계 규칙:

- 관련 특허는 군집 안의 고유 특허 수다. 한 특허가 여러 군집에 있으면 각 군집에서 한 번씩 센다.
- 대표 구현 수단은 군집 중심에 가까운 Evidence 3개의 카드 `means`다. 동일 문자열만 빼고, 동의어는 합치지 않았다. 카드가 `not_specified` 또는 `none stated`로 둔 값도 그대로 적었다.
- 장치 형태와 모기계 의존성은 특허당 값 하나다. 열의 합은 관련 특허 수와 같다.
- 동력원·작업 환경·필요 인프라는 카드가 복수 값을 허용한다. 한 특허가 값마다 해당 열에 1건으로 들어가므로, 열의 합이 관련 특허 수보다 클 수 있다.
- 미명시와 `none_stated`는 빼지 않았다. 이 구간에 한 번도 나오지 않은 허용값은 열에서 생략했다.

이 군집들에 등장하는 고유 특허는 38건이다. 군집별 관련 특허를 더한 값은 56건이다.
동력원이 둘 이상인 특허: `CN109257960A`, `KR20220035603A`.

### 9.1 장치 형태

열 이름은 카드 허용값의 한국어 표기다. `walk_behind_or_pushed` 보행형, `tractor_mounted_or_towed` 트랙터 장착·견인, `self_propelled_harvester` 자주식, `component_only` 부품, `not_specified` 형태 미명시.

| 군집 | 작동 방식 | 관련 특허 | 대표 구현 수단 | 보행형 | 트랙터 장착·견인 | 자주식 | 부품 | 형태 미명시 |
|---|---|---|---|---|---|---|---|---|
| C08 | 잡초 토양 매립 | 10 | `by hand`, `cylindrical rotary tiller`, `bidirectional variable-pitch auger` | 1 | 3 | 1 | 1 | 4 |
| C09 | 회전 절단 및 경운 | 10 | `cutter head with blades`, `cut off mechanism`, `straw-collecting device` | 1 | 2 | 3 | 2 | 2 |
| C15 | 토양 이동 및 평탄화 | 7 | `not_specified`, `suppression limited depth roller` | 0 | 1 | 0 | 0 | 6 |
| C16 | 토양 피복 및 밀봉 | 7 | `dig mechanism`, `none stated`, `irrigation system` | 0 | 2 | 1 | 1 | 3 |
| C18 | 식물 추출 및 적치 | 3 | `amphibious excavator`, `deep burying method` | 0 | 0 | 0 | 0 | 3 |
| C19 | 구거 충진 및 다짐 | 4 | `burying mechanism`, `by hand` | 0 | 2 | 1 | 0 | 1 |
| C20 | 두둑 형성 | 6 | `reinforcing and compacting`, `drip irrigation belt`, `not_specified` | 0 | 1 | 0 | 0 | 5 |
| C26 | 절단 | 5 | `material box`, `cutting and crushing device`, `cutting assembly` | 1 | 2 | 1 | 0 | 1 |
| C28 | 토양 반전 및 경운 | 4 | `ploughing`, `by hand`, `whole soil is turned over` | 0 | 0 | 0 | 0 | 4 |

군집별 관련 특허 56건 가운데 형태 미명시는 29건이다. `C08` 잡초 토양 매립은 트랙터 장착·견인 3, 보행형 1, 자주식 1, 부품 1, 형태 미명시 4다. `C09` 회전 절단 및 경운은 자주식 3, 트랙터 장착·견인 2, 부품 2, 보행형 1, 형태 미명시 2다. `C18` 식물 추출 및 적치와 `C28` 토양 반전 및 경운은 관련 특허가 모두 형태 미명시다.

### 9.2 동력원

대표 구현 수단은 9.1과 같다.

인력은 장치 형태가 아니라 동력원이다. `human_power` 인력, `battery_electric` 배터리, `combustion_engine` 내연기관, `tractor_pto_or_hydraulics` 트랙터 동력, `not_specified` 동력 미명시.

| 군집 | 작동 방식 | 관련 특허 | 인력 | 배터리 | 내연기관 | 트랙터 동력 | 동력 미명시 |
|---|---|---|---|---|---|---|---|
| C08 | 잡초 토양 매립 | 10 | 2 | 0 | 1 | 3 | 5 |
| C09 | 회전 절단 및 경운 | 10 | 1 | 2 | 1 | 3 | 4 |
| C15 | 토양 이동 및 평탄화 | 7 | 1 | 0 | 0 | 1 | 5 |
| C16 | 토양 피복 및 밀봉 | 7 | 0 | 1 | 0 | 1 | 5 |
| C18 | 식물 추출 및 적치 | 3 | 0 | 0 | 0 | 0 | 3 |
| C19 | 구거 충진 및 다짐 | 4 | 0 | 0 | 1 | 1 | 2 |
| C20 | 두둑 형성 | 6 | 0 | 0 | 0 | 1 | 5 |
| C26 | 절단 | 5 | 1 | 0 | 0 | 1 | 3 |
| C28 | 토양 반전 및 경운 | 4 | 2 | 0 | 0 | 0 | 2 |

동력 미명시 칸의 합은 34이다. 복수 동력원을 허용하므로 이 합은 고유 특허 수가 아니다. `C08`은 인력 2, 내연기관 1, 트랙터 동력 3, 동력 미명시 5다. `C18`은 3건 모두 동력 미명시다. `C28`은 인력 2, 동력 미명시 2다.

### 9.3 모기계 의존성

대표 구현 수단은 9.1과 같다.

`standalone` 독립, `general_attachment` 범용 부착, `specific_platform` 특정 모기계.

| 군집 | 작동 방식 | 관련 특허 | 독립 | 범용 부착 | 특정 모기계 |
|---|---|---|---|---|---|
| C08 | 잡초 토양 매립 | 10 | 6 | 2 | 2 |
| C09 | 회전 절단 및 경운 | 10 | 6 | 3 | 1 |
| C15 | 토양 이동 및 평탄화 | 7 | 6 | 0 | 1 |
| C16 | 토양 피복 및 밀봉 | 7 | 4 | 2 | 1 |
| C18 | 식물 추출 및 적치 | 3 | 2 | 1 | 0 |
| C19 | 구거 충진 및 다짐 | 4 | 2 | 0 | 2 |
| C20 | 두둑 형성 | 6 | 5 | 0 | 1 |
| C26 | 절단 | 5 | 3 | 0 | 2 |
| C28 | 토양 반전 및 경운 | 4 | 4 | 0 | 0 |

이 군집들에서는 의존성 미명시가 나오지 않았다. `C28` 토양 반전 및 경운은 4건 모두 독립이다. `C15` 토양 이동 및 평탄화는 독립 6, 특정 모기계 1이다. `C09` 회전 절단 및 경운은 독립 6, 범용 부착 3, 특정 모기계 1이다.

### 9.4 작업 환경

대표 구현 수단은 9.1과 같다.

`open_field` 노지, `orchard` 과수원, `vineyard` 포도원, `other` 기타 환경, `not_specified` 환경 미명시.

| 군집 | 작동 방식 | 관련 특허 | 노지 | 과수원 | 포도원 | 기타 환경 | 환경 미명시 |
|---|---|---|---|---|---|---|---|
| C08 | 잡초 토양 매립 | 10 | 6 | 2 | 0 | 0 | 2 |
| C09 | 회전 절단 및 경운 | 10 | 6 | 2 | 0 | 0 | 2 |
| C15 | 토양 이동 및 평탄화 | 7 | 4 | 3 | 0 | 0 | 0 |
| C16 | 토양 피복 및 밀봉 | 7 | 5 | 2 | 0 | 0 | 0 |
| C18 | 식물 추출 및 적치 | 3 | 1 | 0 | 0 | 2 | 0 |
| C19 | 구거 충진 및 다짐 | 4 | 2 | 1 | 1 | 0 | 0 |
| C20 | 두둑 형성 | 6 | 4 | 2 | 0 | 0 | 0 |
| C26 | 절단 | 5 | 4 | 1 | 0 | 0 | 0 |
| C28 | 토양 반전 및 경운 | 4 | 1 | 2 | 0 | 0 | 1 |

대부분의 군집에서 노지가 가장 많다. `C18` 식물 추출 및 적치는 노지 1, 기타 환경 2다. `C28` 토양 반전 및 경운은 과수원 2, 노지 1, 환경 미명시 1이다. `C19` 구거 충진 및 다짐에 포도원이 1건 있다.

### 9.5 필요 인프라

대표 구현 수단은 9.1과 같다.

이 군집들에 나온 값은 `row_or_bed_layout` 이랑·줄, `none_stated` 인프라 명시 없음뿐이다. 지주·수관, 레일·궤도, 정밀측위, 네트워크는 나오지 않았다.

| 군집 | 작동 방식 | 관련 특허 | 이랑·줄 | 인프라 명시 없음 |
|---|---|---|---|---|
| C08 | 잡초 토양 매립 | 10 | 5 | 5 |
| C09 | 회전 절단 및 경운 | 10 | 3 | 7 |
| C15 | 토양 이동 및 평탄화 | 7 | 4 | 3 |
| C16 | 토양 피복 및 밀봉 | 7 | 2 | 5 |
| C18 | 식물 추출 및 적치 | 3 | 0 | 3 |
| C19 | 구거 충진 및 다짐 | 4 | 2 | 2 |
| C20 | 두둑 형성 | 6 | 4 | 2 |
| C26 | 절단 | 5 | 2 | 3 |
| C28 | 토양 반전 및 경운 | 4 | 1 | 3 |

인프라 명시 없음 칸의 합은 33이다. `C20` 두둑 형성은 이랑·줄 4, 명시 없음 2다. `C15` 토양 이동 및 평탄화는 이랑·줄 4, 명시 없음 3이다. `C08` 잡초 토양 매립은 이랑·줄 5, 명시 없음 5다. `C18` 식물 추출 및 적치는 3건 모두 인프라 명시 없음이다.

산출: `07_c08_c28_card_status.csv`, `07_c08_c28_center_means.csv`, `07_c08_c28_patent_attributes.csv`, 그리고 속성표 CSV.

## 10. 산출 파일

- 실행 코드: `04_src/weeding_card/run_w2_evidence_cluster.py`
- 파라미터: `00_params.json`
- 기능 테이블: `01_functions.csv`
- 임베딩·유사도: `02_unit_embeddings.npy`, `02_function_embeddings.npy`, `02_function_similarity.npy`, `02_function_neighbors_top5.csv`
- 군집 비교·상세: `03_cluster_method_compare.csv`, `03_cluster_detail.csv`, `03_cluster_members.csv`
- Gemma 명명: `04_gemma_names.json`, `04_gemma_names.csv`
- 통합 테이블: `05_integrated.csv`
- 기술현황: `06_status_by_mechanism.csv`, `06_means_by_mechanism.csv`, `06_demand_by_mechanism.csv`
- 8절 군집 카드 속성: `07_c08_c28_card_status.csv`, `07_c08_c28_center_means.csv`, `07_c08_c28_patent_attributes.csv`, `07_c08_c28_form_factor.csv`, `07_c08_c28_power_source.csv`, `07_c08_c28_host_dependency.csv`, `07_c08_c28_operating_environment.csv`, `07_c08_c28_infrastructure_requirements.csv`
- 8절 군집 집계 코드: `04_src/weeding_card/build_w2_c08_c28_card_status.py`
- 그림: `figures/`

