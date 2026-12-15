# W1–W3 기능 매핑용 특허 검색식

> 2026-12-07. CPC 파일은 받았다. `05_data/agri/w1-w3-cpc.csv`. 화면은 44,108 simple families, 파일은 43,808행이다. IPC 검색은 나중에 한다. IPC 식은 3절에 적어 두었다.
> 첫 Lens 조회는 식이 깨져 폐기한다. 키워드만 OR로 연 고친 식은 204,970건이 나와 본 집합으로 쓰지 않는다. 본 검색은 세부 분류와, 분류 문 AND 키워드의 합집합이다. CPC와 IPC는 각각 한 식이다.
> 기능 매핑의 질문은 특허 기술이 W1·W2·W3를 수행하거나 다른 원리로 대체하는가다. 소농의 경지·동력·손도구는 매핑 뒤에 거른다.
> 이전 상세 식은 같은 손·보행형 단어를 검색 단계에서 AND로 걸었다. 그 식의 기록은 `05_data/agri/weeding-patents-detail-2004-2026-simplefamily.txt`.
> 기간, simple family, 패밀리당 대표 문헌 하나, Lens 문법은 기존 제초 수집과 같다.

## 1. 이 식이 고치는 점

이전 본 매핑 집합은 넓은 제초 식에 `manual`, `handheld`, `walk-behind` 등을 AND로 붙여 3,366건이 되었다. 그 결과 W1은 일부만 남고, W2·W3를 찾는 단어는 식에 없었으며, 남은 문헌도 손·보행형이라는 말로 한 번 더 줄었다.

이번 식은 세 가지를 바꾼다.

1. 손·보행형 단어를 검색 조건에서 뺀다. 그 필터는 매핑 뒤 CONSTRAIN에서 쓴다.
2. W1의 기존 제초 그물을 유지하고, 기계 제초 분류를 `A01M21/02`에서 `A01M21*`로 넓히며, 손괭이 분류와 hoe 단어를 더한다.
3. W2의 두둑·북주기 조건과 W3의 포기 사이·이랑 사이 조건을 같은 식 안에 OR로 넣는다.

본 매핑의 모집단은 이 한 식의 결과다. 한 문헌이 W1 조건으로 들어왔는지 W2 조건으로 들어왔는지는 받은 뒤 표시만 하고, 매핑은 세 작업을 모두 묻는다.

## 2. 수집 규칙

- 데이터베이스: Lens
- 단위: simple family. 패밀리당 대표 문헌 하나
- 최우선일: `2004-01-01`부터 `2026-11-23`까지. 기존 제초 파일과 같다
- 관할 필터: 없음. 중국을 빼지 않는다
- 문헌 종류: 기존 제초 내보내기와 같이, 받은 뒤 Document Type을 기록한다. 검색식에서 종류를 빼지 않는다
- Lens 문법: 여는 괄호 바로 뒤에 괄호를 두지 않는다. 분류의 슬래시는 `\/`로 적는다
- 한 번에 받을 수 있는 상한은 약 5만 건이다. 화면 건수가 5만보다 큰데 파일이 5만이면 잘린 것이다. 그때는 기존처럼 관할 또는 최우선일 연도로 나눠 받는다
- 결과는 이 수집 집합에 한정해 해석한다

소농 필터로 나중에 쓸 단어는 검색식에 넣지 않는다. 기록만 한다.

```
manual OR handheld OR hand-push OR hand-operated OR push-type OR animal-drawn OR bullock-drawn OR ox-drawn OR walk-behind OR pedestrian
```

이 단어는 제목·초록에만 본다. 이전 상세 식과 같은 목록이다.

## 3. 논리 식과, Lens에 넣는 짧은 식

논리 식은 하나다. 최우선일 안에서, 세부 분류이거나, 분류 문과 W1·W2·W3 키워드를 함께 만족하는 문헌이다.

분류 문은 `A01*`와, 기존 넓은 집합에서 제초 기능이 `A01` 없이 붙어 있던 분류다. `G05B*`, `G05D*`, `G06K*`, `G06N*`, `G06T*`, `G06V*`, `B23K*`, `B25J*`, `B64C*`, `B64U*`, `H04W*`.

IPC는 남긴다. 기존 넓은 제초 집합 57,225건 가운데 24,977건은 이 분류 문이 IPC에만 있고 CPC에는 없다. 그중 22,478건은 내보낸 CPC 칸이 비어 있다. 관할은 중국 21,789건, 일본 1,712건이 많다. 제목에 Weeder, Weeding robot이 있는 문헌이 이 안에 있다. CPC만 검색하면 이 문헌이 빠진다.

Lens 검색창은 여는 괄호 바로 뒤에 괄호가 오면 거절한다. 빈칸을 넣어도 같은 거절이 났다. CPC 세부 분류는 모두 `A01*` 안에 있으므로, CPC 식은 분류 문을 앞에 AND로 두고 그 안에서 세부 분류 또는 키워드를 본다. 이 한 줄에는 여는 괄호 바로 뒤의 괄호가 없다. IPC 식도 같은 구조이고, 분류 필드만 `class_ipcr.symbol`이다. 받은 뒤 Lens ID 또는 simple family가 같은 행을 하나로 남긴다.

W1은 기존 제초 분류와 weed·hoe 단어다. `A01M21*`는 기계 제초 `A01M21/02`와 증기·약액·불·전기 제초 장치 `A01M21/04`를 함께 넣는다. 손괭이 `A01B1/06*`는 `1/08`, `1/10`, `1/12`, `1/14`를 포함한다. `A01B39*`는 이랑 사이 제초 `A01B39/18`과 작물 사이 두둑·고랑 `A01B39/14`를 포함한다.

W2는 두둑 쟁기 `A01B13/02*`와 ridging, hilling, earth-up이다. `ridge`와 `banking`만으로는 산등성이, 금융의 banking까지 들어온다. weed가 같은 문헌에 있으면 W1의 weed 조건으로 이미 들어온다.

W3는 inter-row, intra-row, between plants, seedling avoiding 같은 위치 말이다. weed를 쓰는 문헌은 W1 조건으로도 들어온다. 위치 말만 있고 weed가 없는 문헌을 이 OR가 보완한다. 하이픈이 있는 말은 따옴표로 묶는다. `in-row`는 넣지 않는다. Lens는 `in`을 불용어로 빼고 하이픈에서 단어를 가르므로, 따옴표 없는 `in-row`는 `row`만 남긴다.

`A01N` 제초제 조성물은 분류로 넣지 않는다. 제목·초록·청구항에 weed가 있으면 단어 조건으로 들어온다.

CPC 식. 분류 문이 있는 문헌 가운데, 세부 분류이거나 키워드가 있는 문헌이다.

```
earliest_priority_claim_date:[2004-01-01 TO 2026-11-23] AND class_cpc.symbol:(A01* OR G05B* OR G05D* OR G06K* OR G06N* OR G06T* OR G06V* OR B23K* OR B25J* OR B64C* OR B64U* OR H04W*) AND (class_cpc.symbol:A01B39* OR class_cpc.symbol:A01M21* OR class_cpc.symbol:A01B1\/16* OR class_cpc.symbol:A01B1\/06* OR class_cpc.symbol:A01B13\/02* OR title:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding") OR abstract:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding") OR claim:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding"))
```

IPC 식. CPC 식과 같고, 분류 필드만 `class_ipcr.symbol`이다.

```
earliest_priority_claim_date:[2004-01-01 TO 2026-11-23] AND class_ipcr.symbol:(A01* OR G05B* OR G05D* OR G06K* OR G06N* OR G06T* OR G06V* OR B23K* OR B25J* OR B64C* OR B64U* OR H04W*) AND (class_ipcr.symbol:A01B39* OR class_ipcr.symbol:A01M21* OR class_ipcr.symbol:A01B1\/16* OR class_ipcr.symbol:A01B1\/06* OR class_ipcr.symbol:A01B13\/02* OR title:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding") OR abstract:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding") OR claim:(weed* OR weeder* OR weeding OR hoe OR hoes OR hoeing OR ridging OR hilling OR "earth-up" OR "earth up" OR "earthing up" OR "earthing-up" OR "inter-row" OR "intra-row" OR "in-row weeding" OR "in row weeding" OR "inter-plant" OR interplant OR "intra-plant" OR "inter-seedling" OR intertill* OR "between plants" OR "between crop" OR "between crops" OR "selective weeding" OR "seedling avoiding" OR "seedling-avoiding"))
```

한 식의 화면 건수가 5만을 넘으면 그 식만 관할 또는 최우선일 연도로 나눠 받는다.

`ridging`, `hilling`은 잡초라는 말 없이 두둑 작업을 적은 문헌을 가져온다. `interplant`는 간작 재배와 포기 사이 제초를 함께 잡을 수 있다. 매핑 단계에서 해당 작업이 아니면 None이 된다. 검색은 그 판단을 미리 하지 않는다.

## 4. 기존 집합과의 관계

이미 받아 둔 넓은 제초 집합 57,225건은 이 식의 부분집합에 가깝다. 다만 기존 넓은 식은 `A01M21/02*`만 넣었고, 손괭이 `A01B1/06*`, hoe 단어, W2·W3 단어, `A01B13/02*`가 없다. 기존 CSV만 다시 쓰면 이번 검색을 대신하지 못한다.

기존 넓은 집합 안에서, 상세 필터 때문에 본 매핑 밖에 있던 문헌의 규모는 아래와 같다. 이 숫자는 새 식의 Lens 건수가 아니다. 손 필터를 빼면 이미 받은 넓은 집합만으로도 회수가 얼마나 돌아오는지를 보는 값이다.

| 기존 넓은 집합 안의 표시 | 넓은 집합 | 상세 집합 밖 |
|---|---:|---:|
| `A01B39/18` 이랑 사이 기계 제초 | 3,841 | 3,531 |
| `A01B39/14` 작물 사이 두둑·고랑 | 499 | 478 |
| `A01M21/04` 약액·열·전기 제초 장치 | 2,526 | 2,338 |
| `A01B1/06` 손괭이 | 195 | 182 |
| `A01B13/02` 두둑 쟁기 | 119 | 118 |
| W2 보완 단어. ridging, hilling, earth-up 등 | 1,652 | 1,558 |
| W3 보완 단어. inter-row, intra-row, between plants 등 | 1,381 | 1,289 |

상세 집합 3,366건은 이 집합의 일부로 남는다. 이전 C 결과 3,328건은 새 모집단의 부분집합으로 대조할 수 있다. 새 문헌만 같은 고정 C로 매핑하면 된다.

## 5. 첫 조회와 고친 식

2026-12-07에 따옴표 없는 `in-row`가 들어간 식을 Lens에 넣었다. 관할 필터에 China 472,565, United States 390,026이 보였고, 출원인에 삼성전자, BOE, IBM이 앞에 나왔다. 이 결과는 버린다.

원인은 W3 보완 단어다. Lens 검색 문법은 Elasticsearch 질의 문법이다. `-`는 제외 연산에 쓰이고, 하이픈은 단어를 가른다. 불용어 목록에 `in`이 있다. 그래서 `in-row`는 `in`이 빠진 뒤 `row`가 된다. 그 `row`가 OR 조건에 들어가면, 디스플레이·메모리의 row를 말하는 특허가 대량으로 들어온다. 삼성전자, BOE, IBM이 앞에 오는 결과와 맞다.

고친 식은 `in-row`를 빼고, `"in-row weeding"`처럼 제초 말을 붙였으며, 하이픈 용어를 따옴표로 묶었다. 그 식을 다시 넣었을 때 화면 건수는 204,970이었다. 키워드가 분류 없이 OR로 열려 있어, 이 건수도 본 집합으로 쓰지 않는다.

그다음 분류 문과 키워드를 AND로 묶은 식을 한 줄로 펼쳤더니, 키워드가 반복되어 Lens 검색창이 받지 못했다. 세부 분류와 분류 문을 한 줄에 합친 CPC 식은 `OR ( (` 때문에 문법 오류가 났다. 본 검색의 CPC 식은 3절의 한 줄이다.

2026-12-07에 그 CPC 식을 넣었다. 화면은 44,108 patents, 44,108 simple families이고, Grouped by Simple Families가 켜져 있다. Lens가 읽은 식은 분류 문 AND (세부 분류 OR 제목 OR 초록 OR 청구항)이다. 첫 화면은 intra-row weeding, inter-row hoe, seedling avoiding, earthing up hoe, inter-plant weeding이다. 출원인 상위는 Dow AgroSciences, Syngenta, Sumitomo Chemical, Bayer, Monsanto, BASF이다. 이 출원인 구성은 기존 넓은 집합의 CPC 쪽에서도 같았다. 전자 기업이 상위에 오던 깨진 식과는 다르다. 관할 숫자의 합은 44,108보다 크다. 한 패밀리가 여러 관할에 걸쳐 있어, 그 숫자는 패밀리 수가 아니다. 이 CPC 결과는 CPC 쪽 수집으로 쓴다. 받은 파일은 `05_data/agri/w1-w3-cpc.csv`이고, 식과 파일의 대응은 `05_data/agri/w1-w3-cpc.txt`에 있다. 파일은 43,808행이다. 화면 44,108보다 300행 적다. IPC 검색은 나중에 한다. IPC 식은 3절에 있다.

## 6. Lens에서 받은 뒤 적을 것

CPC 파일은 받았다. IPC는 나중에 받는다.

| 항목 | 값 |
|---|---|
| CPC 식 화면 건수 | 44,108 simple families |
| CPC 파일 | `05_data/agri/w1-w3-cpc.csv`. 43,808행 |
| IPC 식 화면 건수 | 나중에 |
| IPC 파일 | 아직 없음 |
| 합친 뒤 simple family 건수 | IPC를 받은 뒤 |
| 기존 넓은 제초 집합과 패밀리 겹침 | 24,382 / 57,225 |
| 기존 상세 집합과 패밀리 겹침 | 1,102 / 3,366 |
| CPC 파일 중 기존 넓은 집합 밖 | 20,496 |

A01B·A01M 상세 CPC 분포는 [w1-w3-cpc-a01b-a01m.md](w1-w3-cpc-a01b-a01m.md)에 있다.

## 7. 이 식이 아직 남겨 두는 한계

- 영어 필드 기준이다. 기존 Lens 내보내기의 제목·초록은 영어였다. 번역이 없는 문헌은 분류로만 들어온다.
- `A01N` 조성물 전체는 넣지 않는다.
- 잔디·정원·도로 제초는 weed 단어로 들어온다. 매핑이 None으로 가를 일로 남긴다.
- W3 위치 말을 OR로 넣었으므로, 농업 분류가 없고 weed도 없는 between plants 문헌이 들어올 수 있다. 매핑이 None으로 가른다.
- 분류 문 밖의 키워드 문헌은 이 합집합에 들어오지 않는다. 분류가 비어 있는 대표 문헌과, `E01H`만 있는 도로 제초가 여기에 해당한다.
- CPC 식 또는 IPC 식의 화면 건수가 다시 수십만 건이거나 출원인 상위에 전자 기업이 오면 식이 깨진 것이다.
- 검색 누락은 매핑 정확도와 다른 한계다. 이 식을 받은 뒤에도, 결과는 수집 집합 안에서만 말한다.
