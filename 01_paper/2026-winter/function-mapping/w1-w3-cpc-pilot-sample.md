# W1–W3 CPC 파일럿 표본 (3,099)

> 2026-12-10. CPC 공급 지도에서 기능 매핑 C를 먼저 돌릴 표본이다.
> 공급 지도는 [w1-w3-cpc-supply-map.md](w1-w3-cpc-supply-map.md). 원자료는 `05_data/agri/w1-w3-cpc.csv`.
> 표본 파일은 `05_data/agri/w1-w3-cpc/pilot_sample/pilot_sample_3099.csv`.
> 시드 `20261210`. 추출 스크립트 `04_src/weeding_card/sample_w1w3_cpc_pilot.py`.

## 1. 목적

11,245(또는 이 스크립트의 supply 배정 합) 전수가 아니라, W1–W3를 잘 볼 수 있는 CPC 층에서
카드 → 사실 → 방법 C(O-A-R-C + relation)를 먼저 돌린다. C 프롬프트는 고치지 않는다.
이 표본의 C 비율을 43,808 전체 대응률로 읽지 않는다. 층별 포함확률이 CSV에 있다.

## 2. 층과 목표

| 층 | 모집단 | 목표 | 표본 | CN 표본 | 파이프라인 재사용 | 원문 있음 |
|---|---:|---:|---:|---:|---:|---:|
| `S1_ridge_A01B13/02` | 453 | 453 | 453 | 195 | 0 | 453 |
| `S2_hilling_A01B39/14` | 120 | 120 | 120 | 61 | 7 | 120 |
| `S3_handtools` | 637 | 450 | 450 | 59 | 16 | 450 |
| `S4_intercrop_mech_A01B39/18` | 1412 | 500 | 500 | 262 | 26 | 500 |
| `S5_mech_weed_A01M21/02` | 831 | 350 | 350 | 246 | 28 | 350 |
| `S6_soil_work` | 483 | 350 | 350 | 262 | 27 | 350 |
| `S7_fender_A01B39/26` | 36 | 36 | 36 | 24 | 4 | 36 |
| `S8_electric_thermal` | 317 | 200 | 200 | 66 | 6 | 200 |
| `S9_precision_steer_spray` | 902 | 150 | 150 | 52 | 3 | 150 |
| `S10_vision_with_A01` | 80 | 80 | 80 | 45 | 1 | 80 |
| `S11_chem_device_A01M21/043` | 722 | 120 | 120 | 76 | 4 | 120 |
| `S12_chem_A01P13` | 1766 | 60 | 60 | 32 | 0 | 60 |
| `S13_combo_A01B49/04` | 669 | 100 | 100 | 97 | 3 | 100 |
| `S14_method_A01B79/02` | 2418 | 80 | 80 | 76 | 2 | 80 |
| `S15_vision_only` | 2158 | 50 | 50 | 19 | 0 | 50 |

합계 표본 **3,099**. 카드·사실·C를 모두 재사용할 수 있는 행 **127**. 신규 카드가 필요한 행 **2971**.

## 3. 배정 규칙

CPC는 위에서 아래 순으로 한 층에만 넣는다. S1이 S4보다 앞이다.
층 안에서는 CN/비CN을 모집단 비율에 가깝게 나눈 뒤 시드 고정 무작위 추출한다.
모집단이 목표보다 작거나 같으면 전수다.

## 4. 실행

2026-12-10부터 같은 고정 C로 카드 → 사실 → 방법 C(O-A-R-C + Direct 등 relation)를 돌린다.

```bash
conda run -n scenario-space python -u 04_src/weeding_card/run_pilot_c_pipeline.py
```

진행 로그: `05_data/agri/w1-w3-cpc/pilot_sample/pipeline_progress.txt`  
끝나면 `pilot_c_map.csv`, `pilot_c_by_stratum.csv`, `pilot_c_summary.txt`.

## 5. 파일럿 C 결과 요약 (2026-12-12 종료)

C 유효 **2,953**건. Related = Direct+Substitute+Partial.

| | Direct | Substitute | Partial | Uncertain | None | Related |
|---|---:|---:|---:|---:|---:|---:|
| W1 | 53 | 255 | 539 | 937 | 1,169 | 847 |
| W2 | 1 | 11 | 28 | 676 | 2,237 | 40 |
| W3 | 83 | 12 | 0 | 1,246 | 1,612 | 95 |

W2 CPC 층과 C의 괴리·원문 손검증은 [w2-cpc-vs-llm-note.md](w2-cpc-vs-llm-note.md).  
W2 키워드 보완까지 합친 **1차 종합 결과**는 [w1-w3-c-mapping-results.md](w1-w3-c-mapping-results.md).
