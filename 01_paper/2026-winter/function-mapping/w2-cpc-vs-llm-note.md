# W2: CPC 공급 자리와 LLM 기능 매핑의 괴리

> 2026-12-14. 파일럿 C 결과와 원문 손검증 기록이다. 방법 C 프롬프트를 바꾼 결과가 아니다.
> 공급 지도: [w1-w3-cpc-supply-map.md](w1-w3-cpc-supply-map.md). 파일럿: [w1-w3-cpc-pilot-sample.md](w1-w3-cpc-pilot-sample.md).
> 손검증 표: `05_data/agri/w1-w3-cpc/pilot_sample/w2_human_check_sample.csv`.

## 1. 관찰

W2용으로 잡은 CPC(`A01B13/02*`, `A01B39/14` 등)는 **두둑·토양 작업 공급**을 보여주는 자리로는 타당하다. 그러나 같은 특허에 고정 방법 C를 돌리면 **기능 W2(고랑 흙을 옮겨 잡초를 매몰)** Related는 거의 나오지 않는다.

파일럿(C 유효 2,953건)에서:

| 층 | 표본(대략) | C W2 Related |
|---|---:|---:|
| S1 `A01B13/02*` | 424 | **1** |
| S2 `A01B39/14` | 111 | **2** |
| S4 `A01B39/18` (기계 제초) | 477 | **21** (W2 Related의 절반 이상) |

전체 W2 Related는 Direct 1 · Substitute 11 · Partial 28 = **40건**뿐이다. W1 Related 847, W3 Related 95와 대비된다.

## 2. 손검증 요지 (원문 기준)

- **A/B (CPC는 W2 후보, C는 None/Uncertain):** 표본에서 두둑 성형·배토·고랑 작업은 있으나, 잡초를 묻거나 덮는 서술이 없거나 W2가 아니다. C의 기각이 대체로 맞다.
- **C (S1·S2의 W2 Related 3건):** 관련 있음으로 보는 편이 타당하다.
- **D (S4의 Direct/Substitute):** Direct 1건은 행간 흙을 묘 쪽으로 던져 압초하는 서술로 Direct가 설득력 있다. Substitute 다수는 “잡초는 묻히지만 행위는 흙 이동이 아님”으로 C와 대체로 일치한다. WO 1건은 Substitute가 다소 후할 수 있다.

## 3. 연구에 쓸 수 있는 문장

**CPC가 가리키는 기술 자리와, 특허 텍스트의 현장 기능은 같지 않다.**  
두둑·토양 CPC는 W2 *후보 공급 지도*로는 의미가 있으나, 기능 수행 여부는 LLM(방법 C)이 CPC보다 세밀하게 가른다. 이 파일럿의 A/B 손검증은 그 사례다.

쓸 때 조건:

- C 프롬프트를 고쳐서 맞춘 결과가 아니다.
- 전수 정확도 주장이 아니다. 이후 전문가 약 100쌍 기준 판정으로 보정한다.
- “LLM이 항상 옳다”가 아니라, **CPC만으로 W2 공급을 세면 과대평가된다**는 쪽에 무게를 둔다.

## 4. W2 건수를 늘리려 할 때

Related가 적은 이유를 두 갈래로 둔다.

1. **검색·표본 한계:** 기능 W2 문헌이 CPC 두둑 칸 밖(또는 `ridge/hill + weed`, `bury + weed` 키워드 쪽)에 있다.
2. **기술 공급이 얇다:** 모집단 안에서도 기능 W2가 드물다.

다음 조치는 [c-robust-next-plan.md](c-robust-next-plan.md) 단계 1과 같다. **C는 고정**한 채, 이미 매핑한 S1/S2 전수를 다시 돌리지 않는다.  
대신 전체 43,808(또는 미매핑분)에서 **CPC∪키워드**로 W2 후보만 좁혀 같은 파이프라인으로 추가 매핑한다. 예: 제목·초록의 `ridging`/`hilling`/`earthing-up`과 `weed` 근접, `bury`/`burial`과 `weed` 근접(~수십~수백 건 규모).

해석:

- 추가 후에도 Related가 적으면 → 검색을 보강한 뒤에도 기능 W2 공급이 얇다는 **공백 후보**로 간다.
- Related가  meaningfully 늘면 → 이전 CPC 단독 표본의 **재현율 한계**로 적고, 모집단 문장을 갱신한다.

전문가 100쌍 검증은 현재 매핑 집합(또는 보완 후 확정 집합)에서 층화하면 된다. W2 보완 검색과 병행 가능하다.

2026-12-14에 이미 받은 CSV에서 키워드·CPC 합집합으로 보완 표본을 뽑고 같은 C를 돌렸다. 선정은 [w2-enrichment-sample.md](w2-enrichment-sample.md).  
보완 C 유효 844건에서 W2 Related는 **33건**(비율 3.9%). 파일럿 40건과 합치면 W2 Related **73 / 3,797**.  
1차 종합 표는 [w1-w3-c-mapping-results.md](w1-w3-c-mapping-results.md).
