# W2 evidence 기반 기술 동작 추출과 분포 분석

> 2026-12-24. 방법 C로 W2의 Direct / Substitute / Partial은 이미 정해져 있다.
> 이 문서는 그다음 작업의 절차다. 방법 C `evidence.quote`만으로 각 특허의 기술 동작을 뽑고, 그 동작을 모아 전체 분포를 본다.
> 관계 이름은 다시 매기지 않는다. 팩트 칸은 쓰지 않는다.
> 현재 적용 대상은 1차 W2 Related 73건이다. 아래 단계는 이후 수천 건 `evidence`에도 같은 순서로 쓴다.
> 특허별 C 칸과 인용은 [w2-related-c-card.md](w2-related-c-card.md)에 있다.

## 1. 목적과 입력

목적은 두 가지다.

1. 특허 1건의 `evidence.quote`에서 기술 동작을 뽑는다.
2. 그 동작을 모아 W2 Related의 기술 동작 분포를 본다.

입력은 방법 C의 저장 값이다.

| 칸 | 쓰는 곳 |
|---|---|
| `W2_relation` | Direct / Substitute / Partial. 분포를 관계별로 나눌 때 유지 |
| `object_match`, `action_match`, `outcome_match` | C 판정. 동작 추출의 입력이 아님 |
| `evidence.loc`, `evidence.quote` | 기술 동작 추출의 입력 |
| `reason` | 동작 추출의 입력이 아님. 필요하면 나중에 C 판정 이유로만 봄 |

`evidence.quote`는 카드에서 복사한 특허 문장이다. 한 특허에 인용이 1개 또는 2개 있다. 현재 73건은 인용 1개 49건, 2개 24건이다.

동작 추출 단위는 특허가 아니라 `evidence.quote` 1건이다. 특허 단위 분포는 그 특허에 속한 인용 결과를 합쳐서 만든다.

## 2. 산출 위치

아직 실행하지 않았다. 실행하면 아래처럼 둔다.

| 단계 | 산출 |
|---|---|
| 1단계 | 인용별 `action_phrase`, `target`, `location` JSON |
| 2단계 | 동작구 임베딩, 클러스터, 대표 문장 |
| 3단계 | Taxonomy 초안과 연구자가 고정한 라벨 정의 |
| 4단계 | 확정 라벨로 매핑한 전수 JSON |
| 분포 | 라벨 × `W2_relation` 집계 |

## 3. 1단계. 전수 동사·동작구 추출

수천 건을 통째로 요약하지 않는다. 각 `evidence.quote`마다 짧은 JSON만 뽑는다.

뽑는 칸은 아래다.

| 칸 | 내용 |
|---|---|
| `google_id` | 특허번호 |
| `loc` | `evidence.loc` |
| `quote` | `evidence.quote` 원문 |
| `action_phrase` | 핵심 동작구 1~2개 |
| `target` | 동작의 대상 |
| `location` | 동작의 위치 |

예:

```json
{
  "google_id": "CN106717181A",
  "loc": "[P0030]",
  "quote": "weeds cut by the weeding knife are rolled and buried in the mud by the weeding pedal",
  "action_phrase": ["cut weeds", "roll and bury in mud"],
  "target": "weeds",
  "location": "mud"
}
```

이 단계는 문장이 짧다. 로컬 LLM `gemma4:31b-it-q4_K_M`으로 전수 처리할 수 있다. 출력은 원문 구절을 유지하고, 인용에 없는 동작을 보태지 않는다.

인용에 동작이 없으면 `action_phrase`를 비우고, 이후 단계에서 `UNCLEAR`로 보낸다.

## 4. 2단계. 임베딩 군집화로 대표 샘플 압축

1단계의 `action_phrase`를 그대로 다음 LLM에 넣지 않는다. Sentence-Transformers 등으로 임베딩한 뒤 클러스터로 묶는다.

| 규모 | 클러스터 수 |
|---|---|
| 현재 73건 | 인용 수가 작다. 전수를 읽어도 된다. 같은 절차를 시험할 때는 8~12개 |
| 수천 건 | 15~25개 |

각 클러스터에서 중심에 가까운 대표 문장 3~5개만 남긴다. 수천 건이면 대표 문장은 대략 50~100개다. 클러스터 빈도는 함께 남긴다.

이 단계의 목적은 다양성을 유지한 채, 3단계에서 사람이 볼 크기로 줄이는 것이다. 클러스터 이름을 최종 기술 라벨로 쓰지 않는다.

## 5. 3단계. Taxonomy 초안 생성 후 연구자가 1회 확정

압축된 대표 동작구와 클러스터 빈도를 LLM에 주고, Taxonomy 초안을 만들게 한다.

초안에 들어갈 것은 아래다.

- 서로 겹치지 않는 표준 동작 라벨 6~10개
- 각 라벨의 포함 규칙과 제외 규칙
- `OTHER` 또는 `UNCLEAR` 라벨 1개

LLM 초안은 그대로 쓰지 않는다. 연구자가 연구 목적에 맞게 라벨 이름과 정의를 고친 뒤 고정한다. 고정한 뒤에는 4단계 매핑 중에 라벨을 바꾸지 않는다.

`OTHER` / `UNCLEAR`는 억지 분류를 막기 위해 반드시 둔다. 인용에 동작이 없거나, 번역이 깨져 동작을 특정할 수 없으면 이 라벨로 보낸다.

라벨 예는 초안일 뿐이며, 확정 목록이 아니다. 실제 이름은 대표 동작구를 본 뒤 정한다.

## 6. 4단계. 확정 Taxonomy로 전수 매핑

확정한 라벨 목록과 정의를 프롬프트에 고정한다. 그다음 수천 건의 `evidence`를 1건씩, 또는 소량 배치로 다시 매핑한다.

출력은 고정 JSON으로 둔다.

| 칸 | 내용 |
|---|---|
| `google_id` | 특허번호 |
| `loc` | 인용 위치 |
| `quote` | 원문 |
| `labels` | 복수 라벨 배열 |
| `primary_action` | 가장 중심이 되는 동작 1개 |
| `raw_quote_match` | 라벨의 근거가 된 원문 구절 |
| `confidence` | 매핑 확신. 표본 검수에 사용 |

한 인용에 동작이 두 개 이상이면 라벨을 하나만 강제하지 않는다. 예: `cut by knife`와 `buried in mud`가 같이 있으면 `["CUT_PULL", "PRESS_IN"]`처럼 배열로 둔다. 분포를 한 줄로 볼 때만 `primary_action`을 쓴다.

특허 단위로 볼 때는 그 특허의 모든 인용 `labels`를 합친다. 같은 라벨이 두 인용에 나와도 특허 1건으로 센다.

## 7. 분포를 보는 방법

4단계가 끝난 뒤에만 집계한다.

| 표 | 내용 |
|---|---|
| 라벨 빈도 | 확정 라벨별 특허 건수. 복수 라벨이면 한 특허가 여러 라벨에 들어감 |
| `primary_action` 빈도 | 특허당 대표 동작 1개 |
| 라벨 × `W2_relation` | Direct / Substitute / Partial 안에서 어떤 동작이 많은지 |
| `OTHER` / `UNCLEAR` | 인용만으로 동작이 닫히지 않은 건 |

관계 이름은 방법 C 값을 유지한다. 동작 라벨로 Direct / Substitute / Partial을 다시 만들지 않는다.

## 8. 사람이 확인할 지점

| 시점 | 확인 |
|---|---|
| 1단계 뒤 | 표본에서 `action_phrase`가 인용 구절과 맞는지 |
| 3단계 | Taxonomy 이름, 포함/제외 규칙, `OTHER` / `UNCLEAR` |
| 4단계 뒤 | `confidence`가 낮은 건과 `UNCLEAR` 표본 |
| 분포 작성 전 | 복수 라벨 집계와 `primary_action` 집계를 섞지 않았는지 |

## 9. 이 절차가 하지 않는 것

- 방법 C의 Direct / Substitute / Partial 재판정
- 팩트 칸 `W2_soil_displaced` 등으로 동작을 다시 나누기
- 카드 전체나 원문 전체를 다시 읽고 새 기술 설명을 만들기
- 3단계 LLM 초안을 연구자 확정 없이 최종 라벨로 쓰기
