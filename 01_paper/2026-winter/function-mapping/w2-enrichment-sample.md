# W2 기능 보완 표본 (CPC ∩ / 키워드)

> 2026-12-14. 이미 받은 `w1-w3-cpc.csv`(43,808) 제목·초록에서 다시 골랐다. Lens 재검색이 아니다.
> 배경: [w2-cpc-vs-llm-note.md](w2-cpc-vs-llm-note.md). 파일럿: [w1-w3-cpc-pilot-sample.md](w1-w3-cpc-pilot-sample.md).
> 표본: `05_data/agri/w1-w3-cpc/w2_enrichment/w2_enrichment_sample.csv`.
> 추출: `04_src/weeding_card/build_w2_enrichment_sample.py`.

## 1. 왜 다시 고르나

파일럿의 W2 CPC 층(`A01B13/02*`, `A01B39/14`)은 두둑·토양 작업은 많지만 기능 W2(잡초 매몰) Related는 거의 없었다.
CPC만으로는 잡초 목적 객체가 빠진 문헌이 대부분이다. 같은 코퍼스에서 **잡초·매몰·북주기 키워드**를 끼워 재현율을 보완한다.
방법 C 프롬프트·모델은 파일럿과 동일하다. 파일럿에 이미 넣은 Lens ID는 제외한다.

## 2. 선정 규칙 (합집합, 우선순위 배정)

| 규칙 | 조건 | 역할 |
|---|---|---|
| R1 | 제목·초록 `bury|buried|burial|burying` **그리고** `weed*` | 매몰+잡초 (정밀) |
| R2 | `ridging|hilling|earthing-up|earth-up` **그리고** `weed*` | 북주기·배토 말+잡초 |
| R3 | CPC `A01B39/18`·`A01M21/02`·`A01B39/20`·`A01B39/22` **그리고** (R 계열 또는 bury 계열) | 기계 제초 CPC에서 W2 언어 |
| R4 | CPC `A01B13/02*`·`A01B39/14` **그리고** `weed*` | 두둑 CPC∩잡초 (대부분 파일럿에 있음) |

한 문헌이 여러 규칙에 걸리면 primary는 R1>R2>R3>R4 순이다. `rules_hit`에 걸린 규칙을 모두 적는다.
단독 `ridge`/`banking`/`row`는 쓰지 않는다.

## 3. 건수

- 합집합(파일럿 포함): **952**
- 그중 파일럿과 겹침(제외): **106**
- **보완 표본(돌릴 것): 846**
- 원문 JSON 없음: **0**

primary_rule 분포 (보완 표본):

| primary | n |
|---|---:|
| `R1_bury_weed` | 259 |
| `R2_ridging_weed` | 551 |
| `R3_mech_ridging_or_bury` | 36 |

## 4. 실행

```bash
conda run -n scenario-space python -u 04_src/weeding_card/run_pilot_c_pipeline.py \
  --sample-csv 05_data/agri/w1-w3-cpc/w2_enrichment/w2_enrichment_for_pipeline.csv \
  --root 05_data/agri/w1-w3-cpc/w2_enrichment \
  --stage all
```

산출: 같은 폴더의 `card_v5/`, `fulfillment_facts/`, `fulfillment_c/`, `pilot_c_map.csv` 등.

## 5. 보완 표본 C 결과 (2026-12-15 종료)

C 유효 **844** / 표본 846 (실패 2). Related = Direct+Substitute+Partial.

| | Direct | Substitute | Partial | Uncertain | None | Related |
|---|---:|---:|---:|---:|---:|---:|
| W1 | 3 | 40 | 147 | 374 | 280 | 190 |
| W2 | 0 | 11 | 22 | 248 | 563 | **33** |
| W3 | 6 | 2 | 2 | 400 | 434 | 10 |

W2 Related 33건의 primary: R1 22 · R2 11.  
파일럿과 합친 1차 종합은 [w1-w3-c-mapping-results.md](w1-w3-c-mapping-results.md).
