# 소농의 사회적 수요

> 2026-11-19. LSMS-ISA 조화 패널로 소농의 사회적 수요를 읽는 작업 노트다.
> 논문에 확정된 결과가 아니다. 수요 공간을 체계적으로 탐색한 결과로 쓰지 않는다.
> 원자료는 `05_data/agri/lsms-worldbank/`. 회의에서 나온 앞단 요구는 `02_meetings/2026-11-16-result(by-e-mail).md`에 있다.

이 폴더는 사회적 수요의 주체와 부담을 자료로 확인하는 노트를 쌓는다. 특허의 기능 공간은 `04_src/fv_harvest_mapping/`에 둔다. 가구·필지 자료와, 그 노동 합계를 작업으로 나누는 문헌 노트를 같이 둔다. 문헌 노트의 일수를 가구 자료의 결과로 합치지 않는다.

지금 쓰는 읽기 순서는 다음과 같다.

1. 주체는 농사를 짓는 가구 가운데 경지가 작고 소비가 낮은 가구로 둔다. 판매 비중은 주체를 가르지 않는다.
2. 부담은 그 가구에서 더 무거운 생산 조건으로 본다. 지금까지 소비가 낮은 쪽과 같이 움직인 것은 가족 노동이다.
3. 판매 비중은 그 다음에, 같은 부담이 수확을 집에 남기는 가구에 있는지 일부를 파는 가구에 있는지만 가른다.

## 노트

| 파일 | 내용 |
|---|---|
| [2026-11-19-labor-contrast.md](2026-11-19-labor-contrast.md) | 땅이 작고 소비가 낮으며 가족 노동이 무거운 농가와 대조 농가의 비교. 판매 비중으로 다시 가른 가족 노동, 작물별 수확량·가치, 고용 차이로 적은 TOD 후보. 한 차례 대조이고, 아래 보고서의 정의와 같지 않다. |
| [data_audit.md](data_audit.md) | 파일 구조, 키, 회차별 결측, 노동 강도 분모, 나이지리아 소비 분위. |
| [group_definition.md](group_definition.md) | 목표집단과 세 비교집단. 노동일/ha가 경지와 함께 움직이는 검증. |
| [analysis_log.md](analysis_log.md) | 라운드별 가설, 결과, 기준 수정, 중단 이유. |
| [social_needs_report.md](social_needs_report.md) | 최종 보고서. |
| [social_needs_data_overview.md](social_needs_data_overview.md) | 지도교수 미팅용. 접근의 변화, LSMS-ISA 자료의 출처·범위·구성, UIO에서의 위치. |
| [crop_operations.md](crop_operations.md) | 작물 생산의 작업 순서. 킬로사 마을의 작업별 시간, 골로모티의 옥수수·땅콩 인일, LSMS-ISA가 필지 노동을 나눈 세 칸. |
| [weeding_operations.md](weeding_operations.md) | 제초 작업의 현장 방식, 노동 부담, 기존 기계화의 한계, 품팔이와의 구분. 팔롬베, 탄자니아 남부·음베야, 중부 말라위. |
| [social_needs_functional_requirements_why_weed.md](social_needs_functional_requirements_why_weed.md) | 가구 대조에서 제초 기능 W1–W3로 이어지는 경로. |
| [africa-smallholder-weeding-constraints.md](africa-smallholder-weeding-constraints.md) | 이후 TOD의 CONSTRAIN에 쓸 소농 제약, 필터, 후보 가설. 기회를 확정하지 않는다. |
| [results/](results/) | 표(`tables/`)와 그림(`figures/`). |

재현 코드는 `04_src/social_needs/`에 있다.
