# W1 Related 미국 98건 상위 원리 기술현황과 TOD 후보

> 2026-12-28. 입력은 W1 Related 미국 특허 98건과 action_phrase 군집 45개다.
> 45개 미시 군집은 다시 묶거나 기능을 재분류하지 않았다. 상위 원리는 군집 단위로 Gemma가 고정 규칙에 따라 판정했다.
> 한 군집의 기능은 그 군집의 상위 원리를 같이 받는다.
> 모델은 `gemma4:31b-it-q4_K_M`, 온도 0, think 끔. 원본 카드와 기존 군집 파일은 수정하지 않았다.
> TOD 칸은 후보와 CONSTRAIN 표시다. 기회를 확정하지 않는다.
> GitHub에서 바로 볼 표는 [w1-us-tables](w1-us-tables/)에 있다. 군집 원리 매핑은 [09_cluster_principle_map.csv](w1-us-tables/09_cluster_principle_map.csv), TOD 후보는 [09_tod_candidates.csv](w1-us-tables/09_tod_candidates.csv)다.

## 1. 방법

- 1층은 기존 `hac_complete` 거리 임계값 0.55의 동작 군집 45개다.
- 2층은 군집마다 P1–P6 하나를 붙인 해석 층이다. 군집을 합친 새 클러스터가 아니다.
- 판정 입력은 군집의 Gemma 명칭, 대표 action_phrase, 구성원 action_phrase 목록이다.
- 한 특허가 여러 군집에 있으면 여러 원리에 들어갈 수 있다. 비중은 고유 특허 수다.
- 사람이 45개 군집을 직접 배정하지 않았다. 이후 특허가 늘어도 같은 스크립트를 군집 목록에 다시 돌린다.
- Gemma 판정 뒤 군집 단위 감사에서 C09 혼재 표시, C31·C32·C39 원리를 고쳤다. 기능 단위로 다시 분류하지 않았다.

| 코드 | 상위 원리 |
|---|---|
| P1 | 토양 작업·뿌리 절단·인발 |
| P2 | 지상부 절단·파쇄·압착 |
| P3 | 비기계 에너지·열 |
| P4 | 화학·약제 |
| P5 | 동작 불충분 구절 |
| P6 | W1 현장 밖 대상·환경 |

각 상위 원리 아래는 1차로 나눈 action_phrase 군집이다. 군집을 합친 새 이름이 아니다.

```
P1 토양 작업·뿌리 절단·인발
--- C01 잡초 제거
--- C02 토양 관통 및 잡초 추출
--- C04 상향 인발 추출
--- C06 토양 침투 식물 제거
--- C08 뿌리 추출 및 절단
--- C11 절단
--- C12 절단
--- C15 토양으로부터 식물 추출
--- C19 토양 들어올림 및 긁어내기
--- C22 뿌리 밀착 및 절단
--- C31 원통형 구멍 절삭
--- C35 상향 리프팅
--- C43 복합 정원 도구 기능

P2 지상부 절단·파쇄·압착
--- C05 기계적 절단 및 인발
--- C10 잡초 식물 부위의 물리적 파괴
--- C26 압착 및 평탄화
--- C28 줄기 절단
--- C42 회전

P3 비기계 에너지·열
--- C09 전기 에너지 인가
--- C20 지향성 에너지 빔 조향
--- C23 해당 없음
--- C25 마이크로파 방사 생성
--- C30 온수 분사
--- C32 팽압 손실을 통한 세포 파열
--- C33 소작
--- C34 레이저 빔 방출
--- C36 접촉 전극 간 전압 인가
--- C38 냉동 토양 조사

P4 화학·약제
--- C14 제초제 살포
--- C21 입상 초산 칼슘 마그네슘 노출
--- C41 디플루오로부텐산 아미드 화합물 적용

P5 동작 불충분 구절
--- C03 불필요한 식물 제거 및 억제
--- C07 잡초 제거 및 처리
--- C17 줄기 파지
--- C24 식물과의 물리적 접촉
--- C27 덩굴을 수집 구역으로 유도
--- C29 기계적 손상 가함
--- C39 외부 금속 부품 래핑
--- C40 플레이트 간 파지
--- C44 제거

P6 W1 현장 밖 대상·환경
--- C13 좁은 영역 내 잡초 끼워넣기 및 제거
--- C16 하향식 오목 공동 배치
--- C18 수생 식물 절단 및 이송
--- C37 윈치 기반 견인 및 제거
--- C45 스프링클러 헤드 주변 성장 방지
```

비중은 두 기준으로 같이 본다. 기능은 군집 하나에만 들어가므로 기능 비중 합은 100%다. 특허는 여러 기능이 서로 다른 군집·원리에 들어갈 수 있어 특허 비중은 중복을 허용한다.

![상위 원리와 1차 군집의 전체 비중](w1-landscape-tod-figures/principle_cluster_share_heatmap.png)

진한 행은 상위 원리다. 그 아래 행은 그 원리에 들어간 1차 군집이다. 칸의 숫자는 건수와 전체 대비 비중이다. 기능 분모는 137, 특허 분모는 98이다. 같은 수치는 [09_share_heatmap.csv](w1-us-tables/09_share_heatmap.csv)에 있다.

## 2. 특허 기준 현황

- 특허 98건. Direct 3, Substitute 40, Partial 55.
- 군집에 들어간 특허 96건. 미배정 US12295358B2, US20240196772A1.
- 장치 형태: 손도구 42, 부품 31, 형태 미명시 9, 트랙터 장착·견인 8, 자주식 5, 이동 로봇 2, 보행형 1.
- 여러 원리에 걸친 특허 19건. 혼재 표시 군집 C01, C05, C07, C09, C10, C12, C23.
- 낮은 신뢰도 군집 C23.

Direct 3건:
- `US20190021206A1` Finger weeding tool for a soil cultivation device, method for mechanically fighting weeds in row plantings / 군집 C07 / 원리 P5 / component_only / CONSTRAIN hold
- `US20210235607A1` Plant weeding device / 군집 C06 / 원리 P1 / handheld_tool / CONSTRAIN hold
- `US9736972B1` Weed extraction tool / 군집 C04|C11 / 원리 P1 / handheld_tool / CONSTRAIN pass

## 3. 상위 원리별 기술현황

| principle_id | principle_ko | n_clusters | n_patents | n_functions | direct | substitute | partial |
|---|---|---|---|---|---|---|---|
| P1 | 토양 작업·뿌리 절단·인발 | 13 | 52 | 65 | 2 | 9 | 41 |
| P2 | 지상부 절단·파쇄·압착 | 5 | 14 | 15 | 0 | 7 | 7 |
| P3 | 비기계 에너지·열 | 10 | 13 | 16 | 0 | 12 | 1 |
| P4 | 화학·약제 | 3 | 5 | 6 | 0 | 4 | 1 |
| P5 | 동작 불충분 구절 | 9 | 25 | 26 | 1 | 14 | 10 |
| P6 | W1 현장 밖 대상·환경 | 5 | 6 | 9 | 0 | 3 | 3 |

한 특허가 여러 원리에 있으면 각 원리에서 한 번씩 센다. `n_functions`는 군집 기능 수의 합이라 고유 기능 수와 다를 수 있다.
P1 52건이 가장 크다. Direct 3건 가운데 2건이 P1이다. `US20190021206A1`은 Direct이지만 혼재 군집 C07에 들어가 원리 P5를 받았다. 군집 단위 상속의 한계다.

### 3.1 원리와 장치 형태

| principle_id | n_patents | component_only | self_propelled_harvester | handheld_tool | tractor_mounted_or_towed | not_specified | mobile_robot | walk_behind_or_pushed |
|---|---|---|---|---|---|---|---|---|
| P1 | 52 | 12 | 1 | 32 | 3 | 2 | 1 | 1 |
| P2 | 14 | 6 | 1 | 3 | 3 | 1 | 0 | 0 |
| P3 | 13 | 5 | 0 | 3 | 3 | 2 | 0 | 0 |
| P4 | 5 | 2 | 1 | 0 | 0 | 2 | 0 | 0 |
| P5 | 25 | 10 | 1 | 9 | 1 | 3 | 1 | 0 |
| P6 | 6 | 2 | 1 | 2 | 0 | 1 | 0 | 0 |

P1 손도구 32건이 가장 많다. 중간 형태가 비어 있지 않다. 트랙터·자주식으로 키우는 방향을 TOD로 두지 않는다.

### 3.2 군집과 원리

| cluster_id | mechanism_name_ko | n_patents | principle_id | principle_ko | mixed | confidence | representative_evidence |
|---|---|---|---|---|---|---|---|
| C01 | 잡초 제거 | 13 | P1 | 토양 작업·뿌리 절단·인발 | True | medium | remove weeds from the ground |
| C02 | 토양 관통 및 잡초 추출 | 11 | P1 | 토양 작업·뿌리 절단·인발 | False | high | penetrate the soil and pull out the weeds |
| C03 | 불필요한 식물 제거 및 억제 | 9 | P5 | 동작 불충분 구절 | False | high | control undesired plants or inhibit their growth |
| C04 | 상향 인발 추출 | 8 | P1 | 토양 작업·뿌리 절단·인발 | False | high | pull weed out of the ground |
| C05 | 기계적 절단 및 인발 | 7 | P2 | 지상부 절단·파쇄·압착 | True | medium | cut through weeds and thick vegetation |
| C06 | 토양 침투 식물 제거 | 6 | P1 | 토양 작업·뿌리 절단·인발 | False | high | remove vegetation from soil |
| C07 | 잡초 제거 및 처리 | 7 | P5 | 동작 불충분 구절 | True | medium | remove the weeds |
| C08 | 뿌리 추출 및 절단 | 6 | P1 | 토양 작업·뿌리 절단·인발 | False | high | remove plants including the root from the ground |
| C09 | 전기 에너지 인가 | 4 | P3 | 비기계 에너지·열 | True | medium | deliver an electrostatic shock to a single contact point on a weed plant |
| C10 | 잡초 식물 부위의 물리적 파괴 | 3 | P2 | 지상부 절단·파쇄·압착 | True | medium | sever the weed's foliage from the stem |
| C11 | 절단 | 4 | P1 | 토양 작업·뿌리 절단·인발 | False | high | cut through the roots |
| C12 | 절단 | 3 | P1 | 토양 작업·뿌리 절단·인발 | True | medium | sever plant growth on the surface and beneath the soil surface |
| C13 | 좁은 영역 내 잡초 끼워넣기 및 제거 | 2 | P6 | W1 현장 밖 대상·환경 | False | high | wedge undesirable growth within the narrow region for enabling the removal |
| C14 | 제초제 살포 | 3 | P4 | 화학·약제 | False | high | apply herbicides on a field |
| C15 | 토양으로부터 식물 추출 | 3 | P1 | 토양 작업·뿌리 절단·인발 | False | high | remove loosened plant from the soil |
| C16 | 하향식 오목 공동 배치 | 1 | P6 | W1 현장 밖 대상·환경 | False | high | leave remediation agent in the concave cavity to remediate aquatic vegetation |
| C17 | 줄기 파지 | 2 | P5 | 동작 불충분 구절 | False | high | engage a claw to a stem |
| C18 | 수생 식물 절단 및 이송 | 1 | P6 | W1 현장 밖 대상·환경 | False | high | cut aquatic vegetation in the body of water |
| C19 | 토양 들어올림 및 긁어내기 | 2 | P1 | 토양 작업·뿌리 절단·인발 | False | high | hoeing the ground |
| C20 | 지향성 에너지 빔 조향 | 2 | P3 | 비기계 에너지·열 | False | high | steer focused microwave beam direction to align target area with target weed plant |
| C21 | 입상 초산 칼슘 마그네슘 노출 | 1 | P4 | 화학·약제 | False | high | diminish broadleaf weed through exposure to the calcium magnesium acetate |
| C22 | 뿌리 밀착 및 절단 | 2 | P1 | 토양 작업·뿌리 절단·인발 | False | high | close around the root |
| C23 | 해당 없음 | 2 | P3 | 비기계 에너지·열 | True | low | heat and dry out the roots |
| C24 | 식물과의 물리적 접촉 | 2 | P5 | 동작 불충분 구절 | False | high | contacting an undesired plant |
| C25 | 마이크로파 방사 생성 | 2 | P3 | 비기계 에너지·열 | False | high | provide a device adapted for generating microwave radiation |
| C26 | 압착 및 평탄화 | 2 | P2 | 지상부 절단·파쇄·압착 | False | high | crush and terminate cover crops or plants materials |
| C27 | 덩굴을 수집 구역으로 유도 | 1 | P5 | 동작 불충분 구절 | False | high | direct multiple vines into the vine collection area |
| C28 | 줄기 절단 | 1 | P2 | 지상부 절단·파쇄·압착 | False | high | cut Phragmite or open stalk reeds at a location of between |
| C29 | 기계적 손상 가함 | 1 | P5 | 동작 불충분 구절 | False | high | apply mechanical damage |
| C30 | 온수 분사 | 1 | P3 | 비기계 에너지·열 | False | high | inject water with a temperature of at least 60° C |
| C31 | 원통형 구멍 절삭 | 1 | P1 | 토양 작업·뿌리 절단·인발 | False | medium | cut a cylindrical shaped hole |
| C32 | 팽압 손실을 통한 세포 파열 | 1 | P3 | 비기계 에너지·열 | False | medium | cause weed plant to lose turgor pressure by causing cells with water to burst |
| C33 | 소작 | 1 | P3 | 비기계 에너지·열 | False | high | scorching |
| C34 | 레이저 빔 방출 | 1 | P3 | 비기계 에너지·열 | False | high | emit a laser beam to damage a target |
| C35 | 상향 리프팅 | 1 | P1 | 토양 작업·뿌리 절단·인발 | False | high | force point upwards and lift the implanted object |
| C36 | 접촉 전극 간 전압 인가 | 1 | P3 | 비기계 에너지·열 | False | high | apply a voltage between the at least one contact electrode |
| C37 | 윈치 기반 견인 및 제거 | 1 | P6 | W1 현장 밖 대상·환경 | False | high | pull or move vines toward the winch and remove vines from the tree |
| C38 | 냉동 토양 조사 | 1 | P3 | 비기계 에너지·열 | False | high | irradiating frozen soil comprising invasive alien plants, pests, weeds and/or grass |
| C39 | 외부 금속 부품 래핑 | 1 | P5 | 동작 불충분 구절 | False | medium | wrap outer metal component about one or more sections |
| C40 | 플레이트 간 파지 | 1 | P5 | 동작 불충분 구절 | False | high | positioning the plant between the first gripping plate and the second gripping plate |
| C41 | 디플루오로부텐산 아미드 화합물 적용 | 1 | P4 | 화학·약제 | False | high | apply an effective amount of a difluorobutenoic acid amide compound |
| C42 | 회전 | 1 | P2 | 지상부 절단·파쇄·압착 | False | high | rotate to clear brush |
| C43 | 복합 정원 도구 기능 | 1 | P1 | 토양 작업·뿌리 절단·인발 | False | high | combines functionality of gardening hoe, sod cutter and pick ax |
| C44 | 제거 | 1 | P5 | 동작 불충분 구절 | False | high | remove out |
| C45 | 스프링클러 헤드 주변 성장 방지 | 1 | P6 | W1 현장 밖 대상·환경 | False | high | prevent unwanted grass from growing adjacent to the sprinkler head |

## 4. TOD 후보

후보는 기능 관계와 군집 원리로만 올렸다. 소농 필터는 그 다음에 표시했다.
이번 CONSTRAIN은 카드의 장치 형태와 동력만 본다. 경지 0.2–1 ha, 두둑·고랑, 남는 W3, 사용자, 수리는 아직 특허별로 채우지 않았다.
빈 칸이나 적은 특허 수를 기회로 확정하지 않는다.

| 후보 갈래 | 특허 수 |
|---|---|
| direct_reference | 3 |
| partial_incomplete_action | 55 |
| substitute_alternative | 16 |
| weak_signal | 18 |
| out_of_scope_hold | 5 |
| unclustered_related | 2 |
| related_other | 18 |

CONSTRAINT 표시: pass는 손도구+인력, fail은 트랙터·자주식·로봇 또는 엔진·PTO·전력망, hold는 부품·미명시·배터리 등이다.

- pass 35, hold 43, fail 20

### 4.1 Direct 기준

| patent_id | cluster_ids | principle_ids | form_factor | constrain_overall |
|---|---|---|---|---|
| US20190021206A1 | C07 | P5 | component_only | hold |
| US20210235607A1 | C06 | P1 | handheld_tool | hold |
| US9736972B1 | C04\|C11 | P1 | handheld_tool | pass |

### 4.2 Partial이면서 행위가 닫히지 않은 후보

특허 55건. 이번 98건의 Partial은 모두 `W1_action=incomplete`라서 Partial 전체와 같다.
전체 목록은 `09_tod_candidates.csv`에 있다.
이 가운데 P1 군집을 포함한 특허는 41건이다. CONSTRAINT는 pass 24, hold 12, fail 5다. W1 같은 행위로 닫히지 않은 기계 동작을 여기서 본다.

### 4.3 Substitute 대체 원리

| patent_id | principle_ids | form_factor | constrain_overall | cluster_ids |
|---|---|---|---|---|
| US12225895B2 | P3 | handheld_tool | fail | C30 |
| US12232489B2 | P3 | handheld_tool | fail | C09\|C32 |
| US12256725B2 | P3 | component_only | hold | C20\|C25 |
| US20050262761A1 | P3 | tractor_mounted_or_towed | fail | C33 |
| US20060265946A1 | P3 | tractor_mounted_or_towed | fail | C09 |
| US20110232180A1 | P4 | not_specified | hold | C21 |
| US20150075066A1 | P3 | component_only | hold | C34 |
| US20170290324A1 | P1\|P3 | component_only | hold | C02\|C23 |
| US20210153496A1 | P3 | not_specified | hold | C09 |
| US20220061326A1 | P4 | not_specified | hold | C14 |
| US20220202004A1 | P3 | component_only | hold | C36 |
| US20220361475A1 | P3 | component_only | hold | C20 |
| US20250008942A1 | P3\|P5 | not_specified | hold | C03\|C25\|C38 |
| US20250057145A1 | P3\|P5 | handheld_tool | pass | C23\|C39 |
| US20260007131A1 | P4\|P5 | component_only | hold | C03\|C41 |
| US9149825B1 | P4\|P6 | component_only | hold | C14\|C45 |

### 4.4 약한 신호

| patent_id | principle_ids | singleton_clusters | W1_relation | constrain_overall |
|---|---|---|---|---|
| US10561136B2 | P2 | C28 | partial | hold |
| US10772316B2 | P5 | C29 | substitute | hold |
| US11596140B2 | P5 | C27 | substitute | pass |
| US12225895B2 | P3 | C30 | substitute | fail |
| US12232489B2 | P3 | C32 | substitute | fail |
| US20050262761A1 | P3 | C33 | substitute | fail |
| US20140027136A1 | P1 | C31 | partial | pass |
| US20150075066A1 | P3 | C34 | substitute | hold |
| US20170311531A1 | P1 | C35 | substitute | pass |
| US20220202004A1 | P3 | C36 | substitute | hold |
| US20250008942A1 | P3\|P5 | C38 | substitute | hold |
| US20250057145A1 | P3\|P5 | C39 | substitute | pass |
| US20250072307A1 | P1\|P5 | C40 | substitute | hold |
| US20260007131A1 | P4\|P5 | C41 | substitute | hold |
| US20260020555A1 | P2 | C42 | partial | fail |
| US8555993B2 | P1 | C43 | partial | pass |
| US8813862B2 | P1\|P5 | C44 | partial | hold |
| US9149825B1 | P4\|P6 | C45 | substitute | hold |

## 5. 혼재·낮은 신뢰도·감사 수정

군집은 나누지 않았다. 혼재 군집의 기능은 그 군집의 대표 원리를 같이 받는다.

- `C07` 대표 구절은 `remove the weeds`다. Direct `US20190021206A1`의 `uproot the weeds`도 이 군집에 있어 P5를 받는다.
- `C23`은 열과 액체 접촉이 한 군집이다. 대표 구절 때문에 P3로 두었고, 같은 특허 `US20250057145A1`의 약제 랩은 action_phrase만으로는 P4가 되지 않는다.
- `C24` 구절은 `contacting`/`disturb`라서 P5다. 카드 수단은 제초제와 제초 칼로 갈리지만, 이번 매핑은 기능을 다시 읽지 않았다.
- 감사 수정: C09 혼재 표시, C31 P2→P1, C32 P2→P3, C39 P6→P5. 기록은 `09_cluster_principle_audit.csv`.

### 5.1 혼재·낮은 신뢰도


| cluster_id | principle_id | mixed | confidence | representative_evidence | rationale |
|---|---|---|---|---|---|
| C01 | P1 | True | medium | remove weeds from the ground | The cluster focuses on removing weeds by engaging the root system, pulling, and loosening soil, although it contains some general removal and cutting phrases. |
| C05 | P2 | True | medium | cut through weeds and thick vegetation | The cluster primarily focuses on cutting and grinding foliage and canopy, although it contains some pulling actions. |
| C07 | P5 | True | medium | remove the weeds | The cluster contains a mix of different physical mechanisms including cutting, uprooting, and compressing, but the representative phrase is a generic removal action. |
| C09 | P3 | True | medium | deliver an electrostatic shock to a single contact point on a weed plant | The cluster focuses on the application of non-mechanical energy such as electrostatic shock, electric energy, and RF energy to kill weeds. |
| C10 | P2 | True | medium | sever the weed's foliage from the stem | The representative phrase and description focus on cutting foliage and crushing stalks, which aligns with P2, although some member phrases are underspecified. |
| C12 | P1 | True | medium | sever plant growth on the surface and beneath the soil surface | The representative phrase explicitly includes severing growth beneath the soil surface, which aligns with P1, although other phrases are more generic. |
| C23 | P3 | True | low | heat and dry out the roots | The representative phrase specifies heat, but the member phrases mix thermal energy with liquid application. |

## 6. 산출 파일

- 실행 코드: `04_src/weeding_card/run_w1_landscape_principle.py`
- 프롬프트: `04_src/weeding_card/prompts/w1_cluster_principle.md`
- 특허 마스터: `09_patent_master.csv`
- 군집 매핑: `09_cluster_principle_map.csv`, `09_cluster_principle.json`
- 감사 수정: `09_cluster_principle_audit.csv`
- 군집 원리 상속: `09_member_principle_inherit.csv`
- 기술현황: `09_landscape_principle.csv`, `09_landscape_form.csv`, `09_landscape_power.csv`, `09_landscape_host.csv`, `09_landscape_env.csv`
- TOD 후보: `09_tod_candidates.csv`
- GitHub 확인용 표: [w1-us-tables/](w1-us-tables/)

