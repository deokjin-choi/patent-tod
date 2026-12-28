# W1 Related 미국 98건 관련 기능 action_phrase 군집 기술현황

> 2026-12-28. 대상은 W1 Related 미국 특허 98건에서 Facts와 Method C에 연결된 기능 137개다. 임베딩 입력은 카드 `evidence.quote`에서 뽑은 `action_phrase`다.
> 임베딩 입력은 `action_phrase`만 사용했다. action_phrase는 Gemma가 `evidence.quote`만 보고 만든 동작 구절이다. 기존 `means`는 군집 입력에 넣지 않았다.
> 임베딩 모델은 로컬 캐시 `sentence-transformers/all-mpnet-base-v2`이다.
> action_phrase 추출과 군집 명명에 Mac Studio `gemma4:31b-it-q4_K_M`을 호출했다. 온도 0, think 끔.
> 원본 카드·팩트·방법 C는 수정하지 않았다. 산출은 `05_data/agri/w1-w3-cpc/w1_evidence_cluster_action_phrase/`에 있다.
> GitHub에서 바로 볼 표는 [w1-us-tables](w1-us-tables/)에 복사했다. 군집 상세는 [03_cluster_detail.csv](w1-us-tables/03_cluster_detail.csv), 구성원은 [03_cluster_members.csv](w1-us-tables/03_cluster_members.csv), 명명은 [04_gemma_names.csv](w1-us-tables/04_gemma_names.csv)다.

작동 방식은 action_phrase 군집의 공통 특성을 Gemma가 명명한 값이다. 기술동작은 군집 중심에 가까운 action_phrase이고, 대표 구현 수단은 그 대표 기능의 기존 `means`다.

## 1. 데이터

- 특허 98건, 기능 137개, 군집 단위 135개
- 같은 특허 안에서 action_phrase가 같으면 군집화에서는 한 단위로 두고, 원래 기능과의 연결은 유지했다.
- 희소 기술과 이상치는 삭제하지 않았다.
- 선정 기능 137개. Facts 연결 122개, Method C 연결 133개, 양쪽 118개.
- 카드 role은 main 126개, auxiliary 11개다.
- action_phrase status: ok 136개, no_action 1개, unclear 0개.
- 선정 규칙: Facts W1 키 8개의 채택 `function_id`와, Method C W1 인용이 카드 기능 인용과 같거나 12자 이상 포함되는 기능의 합집합.
- 대상은 Method C `W1_relation`이 direct, substitute, partial인 미국 특허 98건이다. 이 가운데 `US20240196772A1`, `US12295358B2` 2건은 위 규칙으로 연결된 기능이 없어 군집에 들어가지 않았다.

## 2. 군집화 방법 비교

선정: `hac_complete` / distance_threshold=0.55. 군집 수 45, Silhouette 0.134, 평균 군집 내 유사도 0.611, 미분류 0, 안정성 ARI 0.562.
자동 점수 1위는 `hac_complete` / distance_threshold=0.6 였다. 대표 action_phrase의 기술 일관성을 본 뒤 최종 방법을 바꿨다.
자동 점수 1위는 hac_complete distance_threshold=0.60 이다. 대표 action_phrase를 읽으면 0.60은 일반 제거 구절에 절단·분쇄·홈 유입·줄 사이 작업을 다시 붙이고, 제초제 살포에 동결 토양 조사를 넣는다. 0.65는 제초제 군집에 잎 처리와 동결 토양 조사를 넣고, 지향성 에너지와 피복작물 압쇄를 한 군집에 넣는다. 0.50은 단독 군집이 26개로 늘어 대표 구절을 읽기 어렵다. 0.55는 일반 제거, 흙 관통 후 뽑기, 뽑아 올리기, 절단, 뿌리 제거, 제초제, 전기 충격이 갈린다. 그래서 자동 점수 1위 대신 0.55를 선정했다. 희소 사례와 단독 군집은 삭제하지 않았다.

| 방법 | 파라미터 | 군집 수 | Silhouette | 평균 군집 내 유사도 | 미분류 수 | 안정성 | 선정 여부 |
|---|---|---|---|---|---|---|---|
| hac_complete | distance_threshold=0.6 | 38 | 0.131 | 0.586 | 0 | 0.578 |  |
| hac_complete | distance_threshold=0.65 | 31 | 0.124 | 0.535 | 0 | 0.637 |  |
| hac_complete | distance_threshold=0.55 | 45 | 0.134 | 0.611 | 0 | 0.562 | 선정 |
| hac_complete | distance_threshold=0.7 | 26 | 0.123 | 0.506 | 0 | 0.541 |  |
| hac_complete | distance_threshold=0.75 | 25 | 0.114 | 0.500 | 0 | 0.558 |  |
| hac_complete | distance_threshold=0.5 | 55 | 0.134 | 0.644 | 0 | 0.547 |  |
| kmeans | k=28 | 28 | 0.078 | 0.563 | 0 | 0.397 |  |
| kmeans | k=24 | 24 | 0.069 | 0.542 | 0 | 0.400 |  |
| kmeans | k=16 | 16 | 0.102 | 0.497 | 0 | 0.381 |  |
| hac_complete | distance_threshold=0.8 | 17 | 0.097 | 0.444 | 0 | 0.436 |  |
| hac_complete | distance_threshold=0.45 | 64 | 0.143 | 0.673 | 0 | 0.494 |  |
| kmeans | k=12 | 12 | 0.090 | 0.466 | 0 | 0.346 |  |

전체 비교표: `03_cluster_method_compare.csv`.

![complete linkage dendrogram](w1-evidence-cluster-action-phrase-figures/dendrogram_hac_complete.png)

![average linkage dendrogram](w1-evidence-cluster-action-phrase-figures/dendrogram_hac_average.png)

![cluster sizes](w1-evidence-cluster-action-phrase-figures/cluster_sizes.png)

![PCA](w1-evidence-cluster-action-phrase-figures/pca_clusters.png)


## 3. 군집별 대표 action_phrase와 명명

| cluster_id | 기능 수 | 고유 특허 수 | 작동 방식 | 대표 action_phrase | 중심 유사도 | coherence |
|---|---|---|---|---|---|---|
| C01 | 16 | 13 | 잡초 제거 | remove weeds from the ground | 0.902 | high |
| C02 | 11 | 11 | 토양 관통 및 잡초 추출 | penetrate the soil and pull out the weeds | 0.862 | high |
| C03 | 10 | 9 | 불필요한 식물 제거 및 억제 | control undesired plants or inhibit their growth | 0.864 | low |
| C04 | 8 | 8 | 상향 인발 추출 | pull weed out of the ground | 0.924 | high |
| C05 | 7 | 7 | 기계적 절단 및 인발 | cut through weeds and thick vegetation | 0.849 | medium |
| C06 | 7 | 6 | 토양 침투 식물 제거 | remove vegetation from soil | 0.857 | high |
| C07 | 7 | 7 | 잡초 제거 및 처리 | remove the weeds | 0.949 | medium |
| C08 | 6 | 6 | 뿌리 추출 및 절단 | remove plants including the root from the ground | 0.896 | high |
| C09 | 4 | 4 | 전기 에너지 인가 | deliver an electrostatic shock to a single contact point on a weed plant | 0.840 | high |
| C10 | 4 | 3 | 잡초 식물 부위의 물리적 파괴 | sever the weed's foliage from the stem | 0.894 | medium |
| C11 | 4 | 4 | 절단 | cut through the roots | 0.865 | high |
| C12 | 3 | 3 | 절단 | sever plant growth on the surface and beneath the soil surface | 0.838 | high |
| C13 | 3 | 2 | 좁은 영역 내 잡초 끼워넣기 및 제거 | wedge undesirable growth within the narrow region for enabling the removal | 0.862 | high |
| C14 | 3 | 3 | 제초제 살포 | apply herbicides on a field | 0.898 | high |
| C15 | 3 | 3 | 토양으로부터 식물 추출 | remove loosened plant from the soil | 0.883 | high |
| C16 | 2 | 1 | 하향식 오목 공동 배치 | leave remediation agent in the concave cavity to remediate aquatic vegetation | 0.890 | high |
| C17 | 2 | 2 | 줄기 파지 | engage a claw to a stem | 0.891 | high |
| C18 | 2 | 1 | 수생 식물 절단 및 이송 | cut aquatic vegetation in the body of water | 0.869 | high |
| C19 | 2 | 2 | 토양 들어올림 및 긁어내기 | hoeing the ground | 0.852 | high |
| C20 | 2 | 2 | 지향성 에너지 빔 조향 | steer focused microwave beam direction to align target area with target weed plant | 0.915 | high |
| C21 | 2 | 1 | 입상 초산 칼슘 마그네슘 노출 | diminish broadleaf weed through exposure to the calcium magnesium acetate | 0.960 | high |
| C22 | 2 | 2 | 뿌리 밀착 및 절단 | close around the root | 0.857 | medium |
| C23 | 2 | 2 | 해당 없음 | heat and dry out the roots | 0.886 | low |
| C24 | 2 | 2 | 식물과의 물리적 접촉 | contacting an undesired plant | 0.920 | high |
| C25 | 2 | 2 | 마이크로파 방사 생성 | provide a device adapted for generating microwave radiation | 0.895 | high |
| C26 | 2 | 2 | 압착 및 평탄화 | crush and terminate cover crops or plants materials | 0.889 | high |
| C27 | 1 | 1 | 덩굴을 수집 구역으로 유도 | direct multiple vines into the vine collection area | 1.000 | high |
| C28 | 1 | 1 | 줄기 절단 | cut Phragmite or open stalk reeds at a location of between | 1.000 | high |
| C29 | 1 | 1 | 기계적 손상 가함 | apply mechanical damage | 1.000 | high |
| C30 | 1 | 1 | 온수 분사 | inject water with a temperature of at least 60° C | 1.000 | high |
| C31 | 1 | 1 | 원통형 구멍 절삭 | cut a cylindrical shaped hole | 1.000 | high |
| C32 | 1 | 1 | 팽압 손실을 통한 세포 파열 | cause weed plant to lose turgor pressure by causing cells with water to burst | 1.000 | high |
| C33 | 1 | 1 | 소작 | scorching | 1.000 | high |
| C34 | 1 | 1 | 레이저 빔 방출 | emit a laser beam to damage a target | 1.000 | high |
| C35 | 1 | 1 | 상향 리프팅 | force point upwards and lift the implanted object | 1.000 | high |
| C36 | 1 | 1 | 접촉 전극 간 전압 인가 | apply a voltage between the at least one contact electrode | 1.000 | high |
| C37 | 1 | 1 | 윈치 기반 견인 및 제거 | pull or move vines toward the winch and remove vines from the tree | 1.000 | high |
| C38 | 1 | 1 | 냉동 토양 조사 | irradiating frozen soil comprising invasive alien plants, pests, weeds and/or grass | 1.000 | high |
| C39 | 1 | 1 | 외부 금속 부품 래핑 | wrap outer metal component about one or more sections | 1.000 | high |
| C40 | 1 | 1 | 플레이트 간 파지 | positioning the plant between the first gripping plate and the second gripping plate | 1.000 | high |
| C41 | 1 | 1 | 디플루오로부텐산 아미드 화합물 적용 | apply an effective amount of a difluorobutenoic acid amide compound | 1.000 | high |
| C42 | 1 | 1 | 회전 | rotate to clear brush | 1.000 | high |
| C43 | 1 | 1 | 복합 정원 도구 기능 | combines functionality of gardening hoe, sod cutter and pick ax | 1.000 | high |
| C44 | 1 | 1 | 제거 | remove out | 1.000 | high |
| C45 | 1 | 1 | 스프링클러 헤드 주변 성장 방지 | prevent unwanted grass from growing adjacent to the sprinkler head | 1.000 | high |

## 4. 작동 방식별 기술현황

| 작동 방식 | 대표 기술동작 | 대표 구현 수단 | 대표 특허 | 특허 수 | 비중 |
|---|---|---|---|---|---|
| 잡초 제거 | remove weeds from the ground | blade | US20210112803A1 | 13 | 13.3% |
| 토양 관통 및 잡초 추출 | penetrate the soil and pull out the weeds | hoeing tool | US20260060160A1 | 11 | 11.2% |
| 불필요한 식물 제거 및 억제 | control undesired plants or inhibit their growth | difluorobutenoic acid amide compound | US20260007131A1 | 9 | 9.2% |
| 상향 인발 추출 | pull weed out of the ground | recurved hook | US20170295712A1 | 8 | 8.2% |
| 기계적 절단 및 인발 | cut through weeds and thick vegetation | front tines having pointed tips and beveled edges | US20130270496A1 | 7 | 7.1% |
| 잡초 제거 및 처리 | remove the weeds | cutting rake part | US20120261148A1 | 7 | 7.1% |
| 토양 침투 식물 제거 | remove vegetation from soil | shaft and helix | US9049812B1 | 6 | 6.1% |
| 뿌리 추출 및 절단 | remove plants including the root from the ground | applied leverage | US20150034889A1 | 6 | 6.1% |
| 전기 에너지 인가 | deliver an electrostatic shock to a single contact point on a weed plant | electrode | US12232489B2 | 4 | 4.1% |
| 절단 | cut through the roots | serrations | US9736972B1 | 4 | 4.1% |
| 잡초 식물 부위의 물리적 파괴 | sever the weed's foliage from the stem | bottom cutting edge | US20120103640A1 | 3 | 3.1% |
| 절단 | sever plant growth on the surface and beneath the soil surface | span element having an acute cutting edge | US20220400605A1 | 3 | 3.1% |
| 제초제 살포 | apply herbicides on a field | work units | US11134608B2 | 3 | 3.1% |
| 토양으로부터 식물 추출 | remove loosened plant from the soil | weed pulling device | US20230200273A1 | 3 | 3.1% |
| 좁은 영역 내 잡초 끼워넣기 및 제거 | wedge undesirable growth within the narrow region for enabling the removal | narrow region | US20130081832A1 | 2 | 2.0% |
| 줄기 파지 | engage a claw to a stem | by hand | US20230147964A1 | 2 | 2.0% |
| 토양 들어올림 및 긁어내기 | hoeing the ground | work units | US11134608B2 | 2 | 2.0% |
| 지향성 에너지 빔 조향 | steer focused microwave beam direction to align target area with target weed plant | processing unit | US12256725B2 | 2 | 2.0% |
| 뿌리 밀착 및 절단 | close around the root | prong assembly and tubular housing | US7281740B1 | 2 | 2.0% |
| 해당 없음 | heat and dry out the roots | ventilation holes | US20170290324A1 | 2 | 2.0% |
| 식물과의 물리적 접촉 | contacting an undesired plant | herbicidal mixture | US12714105B2 | 2 | 2.0% |
| 마이크로파 방사 생성 | provide a device adapted for generating microwave radiation | device adapted for generating microwave radiation | US20250008942A1 | 2 | 2.0% |
| 압착 및 평탄화 | crush and terminate cover crops or plants materials | rolling-crimping cylindrical drum | US20170208730A1 | 2 | 2.0% |
| 하향식 오목 공동 배치 | leave remediation agent in the concave cavity to remediate aquatic vegetation | remediation agent | US20180139948A1 | 1 | 1.0% |
| 수생 식물 절단 및 이송 | cut aquatic vegetation in the body of water | vegetation cutting system | US10602663B2 | 1 | 1.0% |
| 입상 초산 칼슘 마그네슘 노출 | diminish broadleaf weed through exposure to the calcium magnesium acetate | calcium magnesium acetate | US20110232180A1 | 1 | 1.0% |
| 덩굴을 수집 구역으로 유도 | direct multiple vines into the vine collection area | vine slide surface | US11596140B2 | 1 | 1.0% |
| 줄기 절단 | cut Phragmite or open stalk reeds at a location of between | mechanical cutting | US10561136B2 | 1 | 1.0% |
| 기계적 손상 가함 | apply mechanical damage | damage means | US10772316B2 | 1 | 1.0% |
| 온수 분사 | inject water with a temperature of at least 60° C | nozzle | US12225895B2 | 1 | 1.0% |
| 원통형 구멍 절삭 | cut a cylindrical shaped hole | plurality of prongs | US20140027136A1 | 1 | 1.0% |
| 팽압 손실을 통한 세포 파열 | cause weed plant to lose turgor pressure by causing cells with water to burst | electrode | US12232489B2 | 1 | 1.0% |
| 소작 | scorching | flame blower | US20050262761A1 | 1 | 1.0% |
| 레이저 빔 방출 | emit a laser beam to damage a target | laser device | US20150075066A1 | 1 | 1.0% |
| 상향 리프팅 | force point upwards and lift the implanted object | square elongated tubing | US20170311531A1 | 1 | 1.0% |
| 접촉 전극 간 전압 인가 | apply a voltage between the at least one contact electrode | voltage source | US20220202004A1 | 1 | 1.0% |
| 윈치 기반 견인 및 제거 | pull or move vines toward the winch and remove vines from the tree | winch | US20240324582A1 | 1 | 1.0% |
| 냉동 토양 조사 | irradiating frozen soil comprising invasive alien plants, pests, weeds and/or grass | microwave radiation | US20250008942A1 | 1 | 1.0% |
| 외부 금속 부품 래핑 | wrap outer metal component about one or more sections | by hand | US20250057145A1 | 1 | 1.0% |
| 플레이트 간 파지 | positioning the plant between the first gripping plate and the second gripping plate | first gripping plate and second gripping plate | US20250072307A1 | 1 | 1.0% |
| 디플루오로부텐산 아미드 화합물 적용 | apply an effective amount of a difluorobutenoic acid amide compound | not_specified | US20260007131A1 | 1 | 1.0% |
| 회전 | rotate to clear brush | cutting member | US20260020555A1 | 1 | 1.0% |
| 복합 정원 도구 기능 | combines functionality of gardening hoe, sod cutter and pick ax | hoe blade | US8555993B2 | 1 | 1.0% |
| 제거 | remove out | removable handle and removing plate | US8813862B2 | 1 | 1.0% |
| 스프링클러 헤드 주변 성장 방지 | prevent unwanted grass from growing adjacent to the sprinkler head | herbicide | US9149825B1 | 1 | 1.0% |

비중은 전체 98건 대비이며, 한 특허가 여러 작동 방식에 들어갈 수 있다.

## 5. 작동 방식과 구현 수단

| 작동 방식 | 활용 가능한 구현 수단 | 고유 수단 수 | 관련 특허 수 |
|---|---|---|---|
| 잡초 제거 | two or more straight prongs, work units, pronged shaft and fulcrum, helical drill elements and shaft, cutting edge, scooping portion, weed pulling tool, pair of opposing cutter blades, tines, blade, hook-shaped hand tool portion, cutter | 12 | 13 |
| 토양 관통 및 잡초 추출 | interchangeable cultivator blades, by hand, blade, poker, pointed tine, helix, hoeing tool, robotic arm, coiled fingers, working head | 10 | 11 |
| 불필요한 식물 제거 및 억제 | wear means, pulling means, bristles, picarbutrazox and a herbicidal ingredient, garden tool, applicator electrode and return electrode, suspension concentrate agrochemical composition, microwave radiation, burner tip, difluorobutenoic acid amide compound | 10 | 9 |
| 상향 인발 추출 | hollow tine, recurved hook, claw, helix, weed pulling assembly, prong assembly, rotating members in contact, operator handle | 8 | 8 |
| 기계적 절단 및 인발 | bristles/blades, cutting mechanism, cutting blade, rotatable weeder unit, front tines having pointed tips and beveled edges, weed collecting screw, first roller and second roller | 7 | 7 |
| 토양 침투 식물 제거 | first blade and second blade, weeding blade, first hoe portion, first rod and second rod, shaft and helix, separated coils of the helix, tines | 7 | 6 |
| 잡초 제거 및 처리 | cutting rake part, work tool, motorized cutting subsystem, star wheel with fingers, spiral weed chopping knife, rollers, tool | 7 | 7 |
| 뿌리 추출 및 절단 | forward cutting portion, multipurpose tool, weeding wheel, applied leverage, blade, lower side comprising six tines | 6 | 6 |
| 전기 에너지 인가 | electrode, electrodes, rotary cutter, RF energy | 4 | 4 |
| 잡초 식물 부위의 물리적 파괴 | concentrated light at a focal position, laser beam, bottom cutting edge, weed stomping bit | 4 | 3 |
| 절단 | serrated cutting disks, high speed cutting strings, beveled cutting edge, serrations | 4 | 4 |
| 절단 | edges and corners, span element having an acute cutting edge, blade | 3 | 3 |
| 좁은 영역 내 잡초 끼워넣기 및 제거 | crack cleaning tool, narrow region, tool | 3 | 2 |
| 제초제 살포 | work units, glufosinate or a salt thereof and at least one different her, drainage holes | 3 | 3 |
| 토양으로부터 식물 추출 | by hand, weed pulling device, ejector rod | 3 | 3 |
| 하향식 오목 공동 배치 | housing, remediation agent | 2 | 1 |
| 줄기 파지 | leveraged pair of opposed jaws, by hand | 2 | 2 |
| 수생 식물 절단 및 이송 | vegetation cutting system, conveyor | 2 | 1 |
| 토양 들어올림 및 긁어내기 | work units, plurality of prongs | 2 | 2 |
| 지향성 에너지 빔 조향 | processing unit, directed energy system | 2 | 2 |
| 입상 초산 칼슘 마그네슘 노출 | granular calcium magnesium acetate, calcium magnesium acetate | 2 | 1 |
| 뿌리 밀착 및 절단 | jagged profile with teeth, prong assembly and tubular housing | 2 | 2 |
| 해당 없음 | ventilation holes, inner fabric layer | 2 | 2 |
| 식물과의 물리적 접촉 | herbicidal mixture, weeding knife | 2 | 2 |
| 마이크로파 방사 생성 | microwave generator, device adapted for generating microwave radiation | 2 | 2 |
| 압착 및 평탄화 | rolling-crimping cylindrical drum, crop roller | 2 | 2 |
| 덩굴을 수집 구역으로 유도 | vine slide surface | 1 | 1 |
| 줄기 절단 | mechanical cutting | 1 | 1 |
| 기계적 손상 가함 | damage means | 1 | 1 |
| 온수 분사 | nozzle | 1 | 1 |
| 원통형 구멍 절삭 | plurality of prongs | 1 | 1 |
| 팽압 손실을 통한 세포 파열 | electrode | 1 | 1 |
| 소작 | flame blower | 1 | 1 |
| 레이저 빔 방출 | laser device | 1 | 1 |
| 상향 리프팅 | square elongated tubing | 1 | 1 |
| 접촉 전극 간 전압 인가 | voltage source | 1 | 1 |
| 윈치 기반 견인 및 제거 | winch | 1 | 1 |
| 냉동 토양 조사 | microwave radiation | 1 | 1 |
| 외부 금속 부품 래핑 | by hand | 1 | 1 |
| 플레이트 간 파지 | first gripping plate and second gripping plate | 1 | 1 |
| 디플루오로부텐산 아미드 화합물 적용 | not_specified | 1 | 1 |
| 회전 | cutting member | 1 | 1 |
| 복합 정원 도구 기능 | hoe blade | 1 | 1 |
| 제거 | removable handle and removing plate | 1 | 1 |
| 스프링클러 헤드 주변 성장 방지 | herbicide | 1 | 1 |

수단 문자열은 동일 문자열만 중복 제거했다. 추적표는 `06_means_trace.csv`다.

## 6. 작동 방식별 수요 충족 관계

| 작동 방식 | Direct | Substitute | Partial | 전체 고유 특허 수 |
|---|---|---|---|---|
| 잡초 제거 | 0 | 0 | 13 | 13 |
| 토양 관통 및 잡초 추출 | 0 | 3 | 8 | 11 |
| 불필요한 식물 제거 및 억제 | 0 | 7 | 2 | 9 |
| 상향 인발 추출 | 1 | 2 | 5 | 8 |
| 기계적 절단 및 인발 | 0 | 2 | 5 | 7 |
| 토양 침투 식물 제거 | 1 | 1 | 4 | 6 |
| 잡초 제거 및 처리 | 1 | 1 | 5 | 7 |
| 뿌리 추출 및 절단 | 0 | 1 | 5 | 6 |
| 전기 에너지 인가 | 0 | 3 | 1 | 4 |
| 잡초 식물 부위의 물리적 파괴 | 0 | 3 | 0 | 3 |
| 절단 | 1 | 0 | 3 | 4 |
| 절단 | 0 | 0 | 3 | 3 |
| 좁은 영역 내 잡초 끼워넣기 및 제거 | 0 | 0 | 2 | 2 |
| 제초제 살포 | 0 | 2 | 1 | 3 |
| 토양으로부터 식물 추출 | 0 | 3 | 0 | 3 |
| 하향식 오목 공동 배치 | 0 | 1 | 0 | 1 |
| 줄기 파지 | 0 | 1 | 1 | 2 |
| 수생 식물 절단 및 이송 | 0 | 0 | 1 | 1 |
| 토양 들어올림 및 긁어내기 | 0 | 0 | 2 | 2 |
| 지향성 에너지 빔 조향 | 0 | 2 | 0 | 2 |
| 입상 초산 칼슘 마그네슘 노출 | 0 | 1 | 0 | 1 |
| 뿌리 밀착 및 절단 | 0 | 0 | 2 | 2 |
| 해당 없음 | 0 | 2 | 0 | 2 |
| 식물과의 물리적 접촉 | 0 | 1 | 1 | 2 |
| 마이크로파 방사 생성 | 0 | 2 | 0 | 2 |
| 압착 및 평탄화 | 0 | 2 | 0 | 2 |
| 덩굴을 수집 구역으로 유도 | 0 | 1 | 0 | 1 |
| 줄기 절단 | 0 | 0 | 1 | 1 |
| 기계적 손상 가함 | 0 | 1 | 0 | 1 |
| 온수 분사 | 0 | 1 | 0 | 1 |
| 원통형 구멍 절삭 | 0 | 0 | 1 | 1 |
| 팽압 손실을 통한 세포 파열 | 0 | 1 | 0 | 1 |
| 소작 | 0 | 1 | 0 | 1 |
| 레이저 빔 방출 | 0 | 1 | 0 | 1 |
| 상향 리프팅 | 0 | 1 | 0 | 1 |
| 접촉 전극 간 전압 인가 | 0 | 1 | 0 | 1 |
| 윈치 기반 견인 및 제거 | 0 | 1 | 0 | 1 |
| 냉동 토양 조사 | 0 | 1 | 0 | 1 |
| 외부 금속 부품 래핑 | 0 | 1 | 0 | 1 |
| 플레이트 간 파지 | 0 | 1 | 0 | 1 |
| 디플루오로부텐산 아미드 화합물 적용 | 0 | 1 | 0 | 1 |
| 회전 | 0 | 0 | 1 | 1 |
| 복합 정원 도구 기능 | 0 | 0 | 1 | 1 |
| 제거 | 0 | 0 | 1 | 1 |
| 스프링클러 헤드 주변 성장 방지 | 0 | 1 | 0 | 1 |

관계 이름은 기존 Method C `W1_relation`을 그대로 썼다.

## 7. 기술적 일관성 검토

이질적이거나 명명이 불분명한 군집:

- `C03` 불필요한 식물 제거 및 억제 (coherence=low, intra=0.622996, min=0.491996)
  - control undesired plants or inhibit their growth
  - selective removal of undesirable plants
  - remove weeds and other unwanted plants
  - damage undesirable plants
  - kill unwanted plants
  - kill a plant or attenuate plant growth
  - control weeds, pests and diseases in plants
  - engage plants such as weeds
- `C23` 해당 없음 (coherence=low, intra=0.570444, min=0.570444)
  - heat and dry out the roots
  - hold the liquid directly against the plant

유사도가 높은데 서로 다른 군집으로 나뉜 사례:

- US10327371B2#1 (C01) ↔ US20220400605A1#1 (C03), cosine=0.802
  - remove various weeds and grasses
  - remove weeds and other unwanted plants
- US20220400605A1#1 (C03) ↔ US20150264855A1#1 (C01), cosine=0.823
  - remove weeds and other unwanted plants
  - remove weeds and weed roots

## 8. action_phrase 군집을 읽으면

선정 방법은 complete linkage 거리 임계값 0.55, 군집 45개, Silhouette 0.134, 평균 군집 내 유사도 0.611, 안정성 ARI 0.562이다. 0.134는 군집이 서로 멀리 떨어졌다는 뜻은 아니다.

`action_phrase`는 카드 `evidence.quote`에서 도구·주어를 빼고 동작·대상·장소를 남긴 구절이다. 평균 단어 수는 인용 12.9개에서 구절 7.2개로 줄었다. 기존 `means`는 바꾸지 않았고, 군집 입력에도 넣지 않았다. Gemma 출력은 고치지 않았다.

### 물리적 작동이 비교적 갈린 군집

| 군집 | Gemma 명칭 | 실루엣 | 읽히는 작동 |
|---|---|---:|---|
| C21 | 입상 초산 칼슘 마그네슘 노출 | 0.698 | 광엽 잡초 잎에 입상 약제를 묻힘 |
| C20 | 지향성 에너지 빔 조향 | 0.305 | 표적 잡초에 에너지 빔을 맞춤 |
| C14 | 제초제 살포 | 0.303 | 제초제를 뿌리거나 땅으로 스며들게 함 |
| C17 | 줄기 파지 | 0.259 | 줄기를 집거나 고정함 |
| C25 | 마이크로파 방사 생성 | 0.225 | 마이크로파를 만들어 잡초 생육을 억제 |
| C13 | 좁은 영역 내 잡초 끼워넣기 및 제거 | 0.216 | 틈새의 불필요한 생육을 끼워 제거 |
| C04 | 상향 인발 추출 | 0.159 | 잡초나 뿌리를 위로 뽑아 올림 |
| C19 | 토양 들어올림 및 긁어내기 | 0.132 | 괭이질하거나 흙덩이를 들어 올림 |
| C08 | 뿌리 추출 및 절단 | 0.109 | 뿌리를 포함해 뽑거나 뿌리를 자름 |

C21의 두 구절은 같은 특허 `US20110232180A1`이다. C13도 대표 구절 두 개가 `US20130081832A1`이다.

### 아직 한 군집에 다른 작동이 남은 사례

- `C01` 잡초 제거, 단위 14, 실루엣 0.244. 지면에서 잡초를 제거하는 구절이 중심이지만 `loosen soil or remove weeds`, `apparatus for removing weeds`, `cut, collect and dispose of weeds`도 같이 있다.
- `C03` 불필요한 식물 제거 및 억제, 단위 10, 실루엣 0.094, coherence low. 제거·사멸·성장 억제와 `engage plants such as weeds`가 한 군집이다.
- `C05` 기계적 절단 및 인발, 단위 7, 실루엣 -0.004, coherence medium. 절단·지면 슬라이스와 `engage weeds and draw into the grooves`, `pull out weeds between rows`가 같이 있다.
- `C07` 잡초 제거 및 처리, 단위 7, 실루엣 0.288, coherence medium. `remove the weeds`가 중심이지만 chop, uproot, compress, cut, engage가 한 군집이다.
- `C02` 토양 관통 및 잡초 추출, 단위 11, 실루엣 0.075. 흙을 뚫고 뽑는 구절이 중심이지만 `placed adjacent to a weed`와 `positioning a duct over a weed within soil`도 같이 있다.
- `C10` 잡초 식물 부위의 물리적 파괴, 단위 4, 실루엣 0.203, coherence medium. 잎 절단, 줄기 압착, 사멸이 같이 있다.
- `C23` 해당 없음, 단위 2, coherence low. `heat and dry out the roots`와 `hold the liquid directly against the plant`를 Gemma가 공통 작동으로 보지 않았다.

뽑아 올리는 구절은 한 군집에 모이지 않았다. 위로 당기는 인발은 C04, 흙을 뚫고 뽑는 동작은 C02, 뿌리째 제거는 C08, 느슨해진 식물 배출은 C15에 있다. 절단도 뿌리 절단 C11, 지표·지중 절단 C12, 갈대 절단 C28로 나뉘었다.

Gemma 명칭은 저장값을 고치지 않았다. C11과 C12는 둘 다 `절단`으로 나왔고, C23 `해당 없음`과 C03 coherence low는 그대로 두었다. C44 `remove out`는 단독 군집이다.

## 9. 카드 속성 기술현황

대상은 8절에서 물리적 작동이 비교적 잘 갈린다고 본 군집이다. `C21` 입상 초산 칼슘 마그네슘 노출, `C20` 지향성 에너지 빔 조향, `C14` 제초제 살포, `C17` 줄기 파지, `C25` 마이크로파 방사 생성, `C13` 좁은 영역 내 잡초 끼워넣기 및 제거, `C04` 상향 인발 추출, `C19` 토양 들어올림 및 긁어내기, `C08` 뿌리 추출 및 절단.

구현 수단은 다시 군집화하지 않았다. 특허 카드에 이미 있는 `form_factor`(장치 형태), `power_source`(동력원), `host_dependency`(모기계 의존성), `operating_environment`(작업 환경), `infrastructure_requirements`(필요 인프라)를 그대로 썼다.

집계 규칙:

- 관련 특허는 군집 안의 고유 특허 수다. 한 특허가 여러 군집에 있으면 각 군집에서 한 번씩 센다.
- 대표 구현 수단은 군집 중심에 가까운 action_phrase 3개의 카드 `means`다. 동일 문자열만 빼고, 동의어는 합치지 않았다. 카드가 `not_specified` 또는 `none stated`로 둔 값도 그대로 적었다.
- 장치 형태와 모기계 의존성은 특허당 값 하나다. 열의 합은 관련 특허 수와 같다.
- 동력원·작업 환경·필요 인프라는 카드가 복수 값을 허용한다. 한 특허가 값마다 해당 열에 1건으로 들어가므로, 열의 합이 관련 특허 수보다 클 수 있다.
- 미명시와 `none_stated`는 빼지 않았다. 이 구간에 한 번도 나오지 않은 허용값은 열에서 생략했다.

이 군집들에 등장하는 고유 특허는 24건이다. 군집별 관련 특허를 더한 값은 28건이다.
작업 환경이 둘 이상인 특허: `US20110278030A1`.

### 9.1 장치 형태

열 이름은 카드 허용값의 한국어 표기다. `handheld_tool` 손도구, `tractor_mounted_or_towed` 트랙터 장착·견인, `self_propelled_harvester` 자주식, `component_only` 부품, `not_specified` 형태 미명시.

| 군집 | 작동 방식 | 관련 특허 | 대표 구현 수단 | 손도구 | 트랙터 장착·견인 | 자주식 | 부품 | 형태 미명시 |
|---|---|---|---|---|---|---|---|---|
| C21 | 입상 초산 칼슘 마그네슘 노출 | 1 | `calcium magnesium acetate`, `granular calcium magnesium acetate` | 0 | 0 | 0 | 0 | 1 |
| C20 | 지향성 에너지 빔 조향 | 2 | `processing unit`, `directed energy system` | 0 | 0 | 0 | 2 | 0 |
| C14 | 제초제 살포 | 3 | `work units`, `drainage holes`, `glufosinate or a salt thereof and at least one different her` | 0 | 0 | 1 | 1 | 1 |
| C17 | 줄기 파지 | 2 | `by hand`, `leveraged pair of opposed jaws` | 2 | 0 | 0 | 0 | 0 |
| C25 | 마이크로파 방사 생성 | 2 | `device adapted for generating microwave radiation`, `microwave generator` | 0 | 0 | 0 | 1 | 1 |
| C13 | 좁은 영역 내 잡초 끼워넣기 및 제거 | 2 | `narrow region`, `tool`, `crack cleaning tool` | 2 | 0 | 0 | 0 | 0 |
| C04 | 상향 인발 추출 | 8 | `recurved hook`, `prong assembly`, `claw` | 5 | 1 | 0 | 1 | 1 |
| C19 | 토양 들어올림 및 긁어내기 | 2 | `work units`, `plurality of prongs` | 1 | 0 | 1 | 0 | 0 |
| C08 | 뿌리 추출 및 절단 | 6 | `applied leverage`, `blade`, `weeding wheel` | 5 | 1 | 0 | 0 | 0 |

군집별 관련 특허 28건 가운데 형태 미명시는 4건이다. `C21` 입상 초산 칼슘 마그네슘 노출: 형태 미명시 1. `C20` 지향성 에너지 빔 조향: 부품 2. `C14` 제초제 살포: 자주식 1, 부품 1, 형태 미명시 1. `C17` 줄기 파지: 손도구 2. `C25` 마이크로파 방사 생성: 부품 1, 형태 미명시 1. `C13` 좁은 영역 내 잡초 끼워넣기 및 제거: 손도구 2. `C04` 상향 인발 추출: 손도구 5, 트랙터 장착·견인 1, 부품 1, 형태 미명시 1. `C19` 토양 들어올림 및 긁어내기: 손도구 1, 자주식 1. `C08` 뿌리 추출 및 절단: 손도구 5, 트랙터 장착·견인 1.

### 9.2 동력원

대표 구현 수단은 9.1과 같다.

인력은 장치 형태가 아니라 동력원이다. `human_power` 인력, `not_specified` 동력 미명시.

| 군집 | 작동 방식 | 관련 특허 | 인력 | 동력 미명시 |
|---|---|---|---|---|
| C21 | 입상 초산 칼슘 마그네슘 노출 | 1 | 0 | 1 |
| C20 | 지향성 에너지 빔 조향 | 2 | 0 | 2 |
| C14 | 제초제 살포 | 3 | 0 | 3 |
| C17 | 줄기 파지 | 2 | 1 | 1 |
| C25 | 마이크로파 방사 생성 | 2 | 0 | 2 |
| C13 | 좁은 영역 내 잡초 끼워넣기 및 제거 | 2 | 2 | 0 |
| C04 | 상향 인발 추출 | 8 | 5 | 3 |
| C19 | 토양 들어올림 및 긁어내기 | 2 | 1 | 1 |
| C08 | 뿌리 추출 및 절단 | 6 | 4 | 2 |

동력 미명시 칸의 합은 15이다. 복수 동력원을 허용하므로 이 합은 고유 특허 수가 아니다. `C21`: 동력 미명시 1. `C20`: 동력 미명시 2. `C14`: 동력 미명시 3. `C17`: 인력 1, 동력 미명시 1. `C25`: 동력 미명시 2. `C13`: 인력 2. `C04`: 인력 5, 동력 미명시 3. `C19`: 인력 1, 동력 미명시 1. `C08`: 인력 4, 동력 미명시 2.

### 9.3 모기계 의존성

대표 구현 수단은 9.1과 같다.

`standalone` 독립, `general_attachment` 범용 부착, `specific_platform` 특정 모기계.

| 군집 | 작동 방식 | 관련 특허 | 독립 | 범용 부착 | 특정 모기계 |
|---|---|---|---|---|---|
| C21 | 입상 초산 칼슘 마그네슘 노출 | 1 | 1 | 0 | 0 |
| C20 | 지향성 에너지 빔 조향 | 2 | 0 | 1 | 1 |
| C14 | 제초제 살포 | 3 | 2 | 0 | 1 |
| C17 | 줄기 파지 | 2 | 2 | 0 | 0 |
| C25 | 마이크로파 방사 생성 | 2 | 1 | 1 | 0 |
| C13 | 좁은 영역 내 잡초 끼워넣기 및 제거 | 2 | 2 | 0 | 0 |
| C04 | 상향 인발 추출 | 8 | 6 | 1 | 1 |
| C19 | 토양 들어올림 및 긁어내기 | 2 | 2 | 0 | 0 |
| C08 | 뿌리 추출 및 절단 | 6 | 5 | 1 | 0 |

이 군집들에서는 의존성 미명시가 나오지 않았다. `C21` 입상 초산 칼슘 마그네슘 노출: 독립 1. `C20` 지향성 에너지 빔 조향: 범용 부착 1, 특정 모기계 1. `C14` 제초제 살포: 독립 2, 특정 모기계 1. `C17` 줄기 파지: 독립 2. `C25` 마이크로파 방사 생성: 독립 1, 범용 부착 1. `C13` 좁은 영역 내 잡초 끼워넣기 및 제거: 독립 2. `C04` 상향 인발 추출: 독립 6, 범용 부착 1, 특정 모기계 1. `C19` 토양 들어올림 및 긁어내기: 독립 2. `C08` 뿌리 추출 및 절단: 독립 5, 범용 부착 1.

### 9.4 작업 환경

대표 구현 수단은 9.1과 같다.

`open_field` 노지, `orchard` 과수원, `vineyard` 포도원, `other` 기타 환경, `not_specified` 환경 미명시.

| 군집 | 작동 방식 | 관련 특허 | 노지 | 과수원 | 포도원 | 기타 환경 | 환경 미명시 |
|---|---|---|---|---|---|---|---|
| C21 | 입상 초산 칼슘 마그네슘 노출 | 1 | 1 | 0 | 0 | 0 | 0 |
| C20 | 지향성 에너지 빔 조향 | 2 | 1 | 0 | 0 | 0 | 1 |
| C14 | 제초제 살포 | 3 | 1 | 0 | 0 | 0 | 2 |
| C17 | 줄기 파지 | 2 | 2 | 0 | 0 | 0 | 0 |
| C25 | 마이크로파 방사 생성 | 2 | 2 | 0 | 0 | 0 | 0 |
| C13 | 좁은 영역 내 잡초 끼워넣기 및 제거 | 2 | 0 | 0 | 0 | 2 | 0 |
| C04 | 상향 인발 추출 | 8 | 7 | 0 | 0 | 0 | 1 |
| C19 | 토양 들어올림 및 긁어내기 | 2 | 2 | 0 | 0 | 0 | 0 |
| C08 | 뿌리 추출 및 절단 | 6 | 4 | 1 | 1 | 0 | 1 |

`C21` 입상 초산 칼슘 마그네슘 노출: 노지 1. `C20` 지향성 에너지 빔 조향: 노지 1, 환경 미명시 1. `C14` 제초제 살포: 노지 1, 환경 미명시 2. `C17` 줄기 파지: 노지 2. `C25` 마이크로파 방사 생성: 노지 2. `C13` 좁은 영역 내 잡초 끼워넣기 및 제거: 기타 환경 2. `C04` 상향 인발 추출: 노지 7, 환경 미명시 1. `C19` 토양 들어올림 및 긁어내기: 노지 2. `C08` 뿌리 추출 및 절단: 노지 4, 과수원 1, 포도원 1, 환경 미명시 1.

### 9.5 필요 인프라

대표 구현 수단은 9.1과 같다.

이 군집들에 나온 값은 `row_or_bed_layout` 이랑·줄, `none_stated` 인프라 명시 없음뿐이다. 지주·수관, 레일·궤도, 정밀측위, 네트워크, 기타 인프라는 나오지 않았다.

| 군집 | 작동 방식 | 관련 특허 | 이랑·줄 | 인프라 명시 없음 |
|---|---|---|---|---|
| C21 | 입상 초산 칼슘 마그네슘 노출 | 1 | 0 | 1 |
| C20 | 지향성 에너지 빔 조향 | 2 | 0 | 2 |
| C14 | 제초제 살포 | 3 | 1 | 2 |
| C17 | 줄기 파지 | 2 | 0 | 2 |
| C25 | 마이크로파 방사 생성 | 2 | 0 | 2 |
| C13 | 좁은 영역 내 잡초 끼워넣기 및 제거 | 2 | 0 | 2 |
| C04 | 상향 인발 추출 | 8 | 1 | 7 |
| C19 | 토양 들어올림 및 긁어내기 | 2 | 1 | 1 |
| C08 | 뿌리 추출 및 절단 | 6 | 1 | 5 |

인프라 명시 없음 칸의 합은 24이다. `C21` 입상 초산 칼슘 마그네슘 노출: 인프라 명시 없음 1. `C20` 지향성 에너지 빔 조향: 인프라 명시 없음 2. `C14` 제초제 살포: 이랑·줄 1, 인프라 명시 없음 2. `C17` 줄기 파지: 인프라 명시 없음 2. `C25` 마이크로파 방사 생성: 인프라 명시 없음 2. `C13` 좁은 영역 내 잡초 끼워넣기 및 제거: 인프라 명시 없음 2. `C04` 상향 인발 추출: 이랑·줄 1, 인프라 명시 없음 7. `C19` 토양 들어올림 및 긁어내기: 이랑·줄 1, 인프라 명시 없음 1. `C08` 뿌리 추출 및 절단: 이랑·줄 1, 인프라 명시 없음 5.

산출: `07_stable_card_status.csv`, `07_stable_center_means.csv`, `07_stable_patent_attributes.csv`, 그리고 속성표 CSV.

## 10. 산출 파일


- 실행 코드: `04_src/weeding_card/run_w1_evidence_cluster_action_phrase.py`
- action_phrase 목록: `01_paper/2026-winter/function-mapping/w1-evidence-action-phrase.md`
- 파라미터: `00_params.json`
- 기능 테이블: `01_functions.csv`
- 임베딩·유사도: `02_unit_embeddings.npy`, `02_function_embeddings.npy`, `02_function_similarity.npy`, `02_function_neighbors_top5.csv`
- 군집 비교·상세: `03_cluster_method_compare.csv`, `03_cluster_detail.csv`, `03_cluster_members.csv`
- Gemma 명명: `04_gemma_names.json`, `04_gemma_names.csv`
- 통합 테이블: `05_integrated.csv`
- 기술현황: `06_status_by_mechanism.csv`, `06_means_by_mechanism.csv`, `06_demand_by_mechanism.csv`
- 8절 군집 카드 속성: `07_stable_card_status.csv`, `07_stable_center_means.csv`, `07_stable_patent_attributes.csv`, `07_stable_form_factor.csv`, `07_stable_power_source.csv`, `07_stable_host_dependency.csv`, `07_stable_operating_environment.csv`, `07_stable_infrastructure_requirements.csv`
- 9절 군집 집계 코드: `04_src/weeding_card/build_w1_action_phrase_card_status.py`
- 그림: `figures/`
- GitHub 확인용 표: [w1-us-tables/](w1-us-tables/)

