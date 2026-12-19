# W2 관련 73건의 작동 원리와 소농 요구 불일치

> 2026-12-19. 대상은 1차 통합 추론의 W2 Related 73건이다. Direct 1, Substitute 22, Partial 50.
> 방식은 방법 C의 W2 인용, 형태·동력·작물은 같은 표본의 v5 카드다. 새 추론은 없다.
> 관계 유형은 유지하고, 분류의 기준은 작동 원리다. 한 특허가 여러 원리를 쓰면 모두 적고, 제초를 실제로 하는 동작을 대표 원리로 둔다. 표에서 별표가 대표 원리다.
> 동력·형태는 카드 값이다. CN118120452A만 원문 검토를 반영해, 이동은 사람 힘이고 작업은 유압 실린더와 회전 구동부로 적는다.
> 확대 추론분은 넣지 않는다. 불일치는 후보와 미확인을 구분한다. 트랙터라는 사실만으로 소농에게 맞지 않는다고 확정하지 않는다.

W2 Banking의 요구는 고랑 흙을 두둑 위와 옆으로 옮겨, 잡초를 누르고 뿌리를 다시 덮고 유기물을 되돌리는 것이다. 팩트 `W2_soil_moves_to_ridge`가 yes인 건은 Direct CN106688347A 하나다.

## 1. 작동 원리

| 원리 | 움직이는 대상 | 상태 변화 |
|---|---|---|
| M1 토양 이동 및 퇴적 | 토양 | 다른 위치에 흙이 쌓임. 복토, 북주기, 배토, 흙 던지기 |
| M2 잡초 압입 및 매몰 | 잡초 | 잡초가 기존 토양 안으로 들어감. 롤러, 케이지, 누름 톱니, 진압 |
| M3 토양 교란 및 혼입 | 토양과 잡초 | 뒤집히거나 섞임. 회전경운, 쟁기, 파묻기 |
| M4 표층 절삭 및 토양 풀기 | 표층 토양과 잡초 | 토양이 풀리고 잡초가 분리됨. 괭이, 평삭, 풀림 삽, 중경 |

W2의 본래 원리는 M1이다. M2·M3·M4는 제초를 다른 물리 변화로 하거나, M1에 붙는 보조 동작이다.

## 2. 73건의 원리 분포

대표 원리 기준: M1 18건, M2 13건, M3 26건, M4 16건. 합 73건.

복수 매핑을 포함하면 한 특허가 두 원리에 들어간다.

| 원리 | 포함 건수 | Direct | Substitute | Partial |
|---|---:|---:|---:|---:|
| M1 토양 이동 | 20 | 1 | 2 | 17 |
| M2 잡초 압입 | 16 | 0 | 12 | 4 |
| M3 토양 교란 | 31 | 0 | 11 | 20 |
| M4 표층 절삭 | 30 | 0 | 1 | 29 |

Direct 1건은 M1이다. Substitute 22건의 대표 원리는 M2와 M3에 모인다. 흙으로 잡초를 덮는 Substitute는 CN115251029A와 CN111418295A이고, 둘 다 고랑이 아니라 쌓아 둔 풀이나 식재 고랑을 메운다. Partial의 M1은 복토·북주기·배토가 있으나, 그 흙이 고랑에서 두둑으로 가 잡초를 덮는 동작까지는 인용이 닫히지 않는다.

## 3. 원리별 구현

형태와 동력은 카드 값이다. 작물이 카드에 없으면 미확인이다.

### M1 토양 이동

| 특허 | 관계 | 구현 | 형태 | 동력 | 대상 |
|---|---|---|---|---|---|
| [CN106688347A](https://patents.google.com/patent/CN106688347A) | Direct | 겉흙을 작물 포기 사이로 던짐 | 트랙터 장착·견인 | 트랙터 | 옥수수, 수수 |
| [CN115251029A](https://patents.google.com/patent/CN115251029A) | Substitute | 파낸 깊은 흙으로 쌓아 둔 스파르티나를 덮음 | 미확인 | 미확인 | 스파르티나 |
| [CN111418295A](https://patents.google.com/patent/CN111418295A) | Substitute | 고랑에 잡초를 넣고 파낸 흙으로 채움 | 미확인 | 미확인 | 기름동백 |
| [CN118120452A](https://patents.google.com/patent/CN118120452A) | Partial | 제초·분쇄 뒤 복토 기구로 잡초 위에 흙을 덮음 | 보행형 | 이동은 사람 힘, 작업은 유압·회전 구동 | 차 |
| [CN110972578A](https://patents.google.com/patent/CN110972578A) | Partial | 배토 날로 두둑 위에 흙을 덮고 흙을 풂 | 트랙터 장착·견인 | 미확인 | 감자 |
| [CN122477806A](https://patents.google.com/patent/CN122477806A) | Partial | 회전 칼날 뒤 복토 기구로 흙을 채워 북줌 | 트랙터 장착·견인 | 미확인 | 미확인 |
| [CN112586136A](https://patents.google.com/patent/CN112586136A) | Partial | 제초 바퀴로 흙 속 잡초를 빼고 성형판으로 북줌 | 트랙터 장착·견인 | 트랙터 | 감자 |
| [CN113597996A](https://patents.google.com/patent/CN113597996A) | Partial | 심경·북주기 중경 쟁기 | 트랙터 장착·견인 | 트랙터 | 옥수수 |
| [CN109257960A](https://patents.google.com/patent/CN109257960A) | Partial | 좌우 보습으로 흙을 떠서 제초하고 북줌 | 부품 | 사람 힘·트랙터 | 고구마, 콩, 옥수수, 유채 |
| [CN105145081A](https://patents.google.com/patent/CN105145081A) | Partial | 표토를 풀고 생육 후기 포기 밑을 북줌 | 미확인 | 미확인 | 박과 |
| [RU2612440C1](https://patents.google.com/patent/RU2612440C1) | Partial | 표토를 보호대로 옮기며 북줌 | 미확인 | 미확인 | 줄뿌림 작물, 콩 |
| [RU2758517C1](https://patents.google.com/patent/RU2758517C1) | Partial | 이랑 표면의 표토를 옆으로 옮김 | 미확인 | 미확인 | 줄뿌림 작물 |
| [CN115316054A](https://patents.google.com/patent/CN115316054A) | Partial | 복토 장치로 고랑 밖에 흙을 덮음 | 트랙터 장착·견인 | 트랙터 | 포도 |
| [CN117678417A](https://patents.google.com/patent/CN117678417A) | Partial | 골 파는 날과 복토판 | 트랙터 장착·견인 | 미확인 | 미확인 |
| [CN120694013A](https://patents.google.com/patent/CN120694013A) | Partial | 매몰 기구로 골을 메우고 다짐 | 트랙터 장착·견인 | 미확인 | 목화 |
| [CN106912202A](https://patents.google.com/patent/CN106912202A) | Partial | 흙 모으는 판으로 흙을 떠 올림 | 손도구 | 사람 힘 | 미확인 |
| [CN108925152A](https://patents.google.com/patent/CN108925152A) | Partial | 나선 날이 흙을 양쪽으로 넘기며 골을 고침 | 승용형 | 엔진 | 미확인 |
| [DE202024000532U1](https://patents.google.com/patent/DE202024000532U1) | Partial | 표토와 잡초층을 바닥으로 넣고 밭의 흙을 밈 (보조) | 미확인 | 미확인 | 미확인 |
| [CN113647240A](https://patents.google.com/patent/CN113647240A) | Partial | 쟁기로 간 뒤 복토 바퀴가 분쇄 잡초 위에 흙을 덮음 | 승용형 | 미확인 | 콩과 잡초, 알팔파, 클로버 |
| [CN109511291A](https://patents.google.com/patent/CN109511291A) | Partial | 평삭기가 표토 아래를 깎고 깎인 흙층이 이동 (보조) | 보행형 | 엔진 | 미확인 |

### M2 잡초 압입

| 특허 | 관계 | 구현 | 형태 | 동력 | 대상 |
|---|---|---|---|---|---|
| [CN106717181A](https://patents.google.com/patent/CN106717181A) | Substitute | 자른 잡초를 제초 페달이 굴려 진흙에 묻음 | 보행형 | 미확인 | 벼 |
| [CN114097322A](https://patents.google.com/patent/CN114097322A) | Substitute | 포기 사이 잡초를 눌러 흙 속에 으깸 | 승용형 | 배터리 | 벼 |
| [CN111345128A](https://patents.google.com/patent/CN111345128A) | Substitute | 제초 케이지가 줄 사이 잡초를 굴려 흙에 넣음 | 미확인 | 사람 힘·트랙터 | 벼 |
| [KR20220035603A](https://patents.google.com/patent/KR20220035603A) | Substitute | 바퀴형 회전체가 구르며 잡초를 묻음 | 트랙터 장착·견인 | 트랙터·사람 힘 | 벼 |
| [CN112470563A](https://patents.google.com/patent/CN112470563A) | Substitute | 제초 바퀴가 찌르고 굴려 묻음 | 부품 | 미확인 | 벼 모 |
| [CN112293392A](https://patents.google.com/patent/CN112293392A) | Substitute | 제초 롤러가 잡초를 진흙에 누름 | 부품 | 미확인 | 벼 |
| [CN112088865A](https://patents.google.com/patent/CN112088865A) | Substitute | 누름 톱니가 뽑힌 풀을 흙에 누름 | 부품 | 미확인 | 미확인 |
| [CN109287257A](https://patents.google.com/patent/CN109287257A) | Substitute | 자른 잡초를 흙으로 다져 묻음 | 승용형 | 미확인 | 미확인 |
| [CN120345408A](https://patents.google.com/patent/CN120345408A) | Substitute | 회전경운 뒤 남은 잡초를 흙 속에 누름 | 미확인 | 미확인 | 미확인 |
| [CN120266622A](https://patents.google.com/patent/CN120266622A) | Substitute | 회전경운 뒤 진압기로 잡초를 흙 아래 넣음 | 미확인 | 미확인 | 미확인 |
| [US20230021925A1](https://patents.google.com/patent/US20230021925A1) | Substitute | 분쇄한 잡초를 포기 사이에 밀어 넣어 묻음 | 트랙터 장착·견인 | 트랙터 | 벼 모 |
| [CN119032701B](https://patents.google.com/patent/CN119032701B) | Substitute | 누름 기구가 그루터기·짚을 이앙 깊이 아래로 누름 | 승용형 | 미확인 | 벼 |
| [CN112586136A](https://patents.google.com/patent/CN112586136A) | Partial | 제초 바퀴로 흙 속 잡초를 빼고 성형판으로 북줌 (보조) | 트랙터 장착·견인 | 트랙터 | 감자 |
| [CN120694013A](https://patents.google.com/patent/CN120694013A) | Partial | 매몰 기구로 골을 메우고 다짐 (보조) | 트랙터 장착·견인 | 미확인 | 목화 |
| [CN116472800A](https://patents.google.com/patent/CN116472800A) | Partial | 자르면서 잡초를 묻고 흙을 누름 | 부품 | 미확인 | 미확인 |
| [CN111802202A](https://patents.google.com/patent/CN111802202A) | Partial | 잡잎을 흙에 섞어 다지고 얕게 뒤집음 (보조) | 미확인 | 미확인 | 부추 |

### M3 토양 교란

| 특허 | 관계 | 구현 | 형태 | 동력 | 대상 |
|---|---|---|---|---|---|
| [CN107896522A](https://patents.google.com/patent/CN107896522A) | Substitute | 회전날이 잡초를 흙과 섞어 묻음 | 보행형 | 엔진 | 미확인 |
| [CN112534983A](https://patents.google.com/patent/CN112534983A) | Substitute | 잡초를 부숴 흙과 섞음 | 승용형 | 배터리 | 미확인 |
| [WO2022132975A1](https://patents.google.com/patent/WO2022132975A1) | Substitute | 중경 삽이 흙을 부수고 잡초를 뒤집음 | 트랙터 장착·견인 | 미확인 | 작물 |
| [CN105659955A](https://patents.google.com/patent/CN105659955A) | Substitute | 회전경운이 분쇄한 잡초를 흙에 섞음 | 트랙터 장착·견인 | 트랙터 | 옥수수, 단수수 |
| [CN110741803A](https://patents.google.com/patent/CN110741803A) | Substitute | 자른 잡초를 갈아 엎은 흙과 섞어 깊이 묻음 | 부품 | 미확인 | 미확인 |
| [CN120345408A](https://patents.google.com/patent/CN120345408A) | Substitute | 회전경운 뒤 남은 잡초를 흙 속에 누름 (보조) | 미확인 | 미확인 | 미확인 |
| [CN120266622A](https://patents.google.com/patent/CN120266622A) | Substitute | 회전경운 뒤 진압기로 잡초를 흙 아래 넣음 (보조) | 미확인 | 미확인 | 미확인 |
| [CN107173021A](https://patents.google.com/patent/CN107173021A) | Substitute | 잡초와 낙엽을 갈아 흙 속에 넣음 | 미확인 | 사람 힘 | 전호, 뽕나무 |
| [CN119121848A](https://patents.google.com/patent/CN119121848A) | Substitute | 스파르티나 식물과 뿌리를 깊이 파묻음 | 미확인 | 미확인 | 스파르티나 |
| [CN111418295A](https://patents.google.com/patent/CN111418295A) | Substitute | 고랑에 잡초를 넣고 파낸 흙으로 채움 (보조) | 미확인 | 미확인 | 기름동백 |
| [CN108293762A](https://patents.google.com/patent/CN108293762A) | Substitute | 뽑은 잡초를 흙에 묻음 | 미확인 | 미확인 | 연근 |
| [CN122477806A](https://patents.google.com/patent/CN122477806A) | Partial | 회전 칼날 뒤 복토 기구로 흙을 채워 북줌 (보조) | 트랙터 장착·견인 | 미확인 | 미확인 |
| [DE202024000532U1](https://patents.google.com/patent/DE202024000532U1) | Partial | 표토와 잡초층을 바닥으로 넣고 밭의 흙을 밈 | 미확인 | 미확인 | 미확인 |
| [CN121795165A](https://patents.google.com/patent/CN121795165A) | Partial | 자르고 뽑고 묻으며 표토를 뒤집음 | 미확인 | 미확인 | 벼 |
| [RU2734082C1](https://patents.google.com/patent/RU2734082C1) | Partial | 출아한 모를 흙 속에 갈아 넣음 | 미확인 | 미확인 | 아마란스, 클로버 |
| [CN106717420A](https://patents.google.com/patent/CN106717420A) | Partial | 잡초와 낙엽을 묻고 흙을 뒤집음 | 미확인 | 미확인 | 패션프루트 |
| [CN106954431A](https://patents.google.com/patent/CN106954431A) | Partial | 짚·잡초를 분쇄한 뒤 흙벽을 넘겨 묻음 | 트랙터 장착·견인 | 트랙터 | 옥수수 줄기 |
| [CN107318405A](https://patents.google.com/patent/CN107318405A) | Partial | 푸른 풀을 뒤집어 묻음 | 미확인 | 사람 힘 | 고구마, 배 |
| [CN107493894A](https://patents.google.com/patent/CN107493894A) | Partial | 보호대를 깊게 갈아 낙엽과 잡초를 묻음 | 미확인 | 미확인 | 감자, 고무나무 |
| [CN108012598A](https://patents.google.com/patent/CN108012598A) | Partial | 얕은 층을 넘긴 뒤 주 쟁기로 땅속에 넣음 | 트랙터 장착·견인 | 트랙터 | 미확인 |
| [CN109644706A](https://patents.google.com/patent/CN109644706A) | Partial | 8–10cm 파서 풀을 묻음 | 미확인 | 사람 힘 | 차 |
| [CN113303046A](https://patents.google.com/patent/CN113303046A) | Partial | 쇄토·그루터기 매몰 날이 흙을 부수며 묻음 | 트랙터 장착·견인 | 미확인 | 논 |
| [CN113647240A](https://patents.google.com/patent/CN113647240A) | Partial | 쟁기로 간 뒤 복토 바퀴가 분쇄 잡초 위에 흙을 덮음 (보조) | 승용형 | 미확인 | 콩과 잡초, 알팔파, 클로버 |
| [CN114846925A](https://patents.google.com/patent/CN114846925A) | Partial | 두둑 측벽의 잡초를 뒤집으며 떼고 흙을 부숨 | 트랙터 장착·견인 | 미확인 | 고구마 |
| [CN117501865A](https://patents.google.com/patent/CN117501865A) | Partial | 흙을 파서 뒤집으며 제초 | 부품 | 미확인 | 키가 큰 작물 |
| [CN114793499A](https://patents.google.com/patent/CN114793499A) | Partial | 깊게 풀고 뒤집으며 두둑 가운데 잡초를 양옆으로 밈 | 부품 | 미확인 | 미확인 |
| [CN113243268A](https://patents.google.com/patent/CN113243268A) | Partial | 로터리로 갈아 제초 | 미확인 | 미확인 | 시호 |
| [CN118525714A](https://patents.google.com/patent/CN118525714A) | Partial | 외래 풀을 깊게 갈고 부숨 | 미확인 | 미확인 | 악어풀, 한련초 |
| [CN110214660A](https://patents.google.com/patent/CN110214660A) | Partial | 이듬해 흙 전체를 다시 뒤집음 | 미확인 | 미확인 | 전호 |
| [CN111802202A](https://patents.google.com/patent/CN111802202A) | Partial | 잡잎을 흙에 섞어 다지고 얕게 뒤집음 | 미확인 | 미확인 | 부추 |
| [CN111990143A](https://patents.google.com/patent/CN111990143A) | Partial | 10–15cm 깊이로 기계 경운·제초 | 미확인 | 미확인 | 호두, 사과, 배, 복숭아 |

### M4 표층 절삭

| 특허 | 관계 | 구현 | 형태 | 동력 | 대상 |
|---|---|---|---|---|---|
| [WO2022132975A1](https://patents.google.com/patent/WO2022132975A1) | Substitute | 중경 삽이 흙을 부수고 잡초를 뒤집음 (보조) | 트랙터 장착·견인 | 미확인 | 작물 |
| [CN118120452A](https://patents.google.com/patent/CN118120452A) | Partial | 제초·분쇄 뒤 복토 기구로 잡초 위에 흙을 덮음 (보조) | 보행형 | 이동은 사람 힘, 작업은 유압·회전 구동 | 차 |
| [CN110972578A](https://patents.google.com/patent/CN110972578A) | Partial | 배토 날로 두둑 위에 흙을 덮고 흙을 풂 (보조) | 트랙터 장착·견인 | 미확인 | 감자 |
| [CN113597996A](https://patents.google.com/patent/CN113597996A) | Partial | 심경·북주기 중경 쟁기 (보조) | 트랙터 장착·견인 | 트랙터 | 옥수수 |
| [CN109257960A](https://patents.google.com/patent/CN109257960A) | Partial | 좌우 보습으로 흙을 떠서 제초하고 북줌 (보조) | 부품 | 사람 힘·트랙터 | 고구마, 콩, 옥수수, 유채 |
| [CN105145081A](https://patents.google.com/patent/CN105145081A) | Partial | 표토를 풀고 생육 후기 포기 밑을 북줌 (보조) | 미확인 | 미확인 | 박과 |
| [CN117678417A](https://patents.google.com/patent/CN117678417A) | Partial | 골 파는 날과 복토판 (보조) | 트랙터 장착·견인 | 미확인 | 미확인 |
| [CN121795165A](https://patents.google.com/patent/CN121795165A) | Partial | 자르고 뽑고 묻으며 표토를 뒤집음 (보조) | 미확인 | 미확인 | 벼 |
| [CN116472800A](https://patents.google.com/patent/CN116472800A) | Partial | 자르면서 잡초를 묻고 흙을 누름 (보조) | 부품 | 미확인 | 미확인 |
| [CN106954431A](https://patents.google.com/patent/CN106954431A) | Partial | 짚·잡초를 분쇄한 뒤 흙벽을 넘겨 묻음 (보조) | 트랙터 장착·견인 | 트랙터 | 옥수수 줄기 |
| [CN113303046A](https://patents.google.com/patent/CN113303046A) | Partial | 쇄토·그루터기 매몰 날이 흙을 부수며 묻음 (보조) | 트랙터 장착·견인 | 미확인 | 논 |
| [CN108496420A](https://patents.google.com/patent/CN108496420A) | Partial | 풀기·제초·파종을 하는 다목적 괭이 | 손도구 | 사람 힘 | 미확인 |
| [RU2731983C1](https://patents.google.com/patent/RU2731983C1) | Partial | 과수 아래 흙을 풀고 잡초를 다룸 | 손도구 | 사람 힘 | 과수·장과 |
| [CN107079623A](https://patents.google.com/patent/CN107079623A) | Partial | 제초하면서 흙을 품 | 손도구 | 엔진 | 약초, 화훼 |
| [CN118661487A](https://patents.google.com/patent/CN118661487A) | Partial | 풀림 삽으로 땅을 부수고 품 | 보행형 | 사람 힘 | 배추 |
| [CN107667577A](https://patents.google.com/patent/CN107667577A) | Partial | 얕은 갈기와 제초 | 보행형 | 사람 힘 | 작물, 과수, 채소, 화훼 |
| [CN112335495A](https://patents.google.com/patent/CN112335495A) | Partial | 모 시기에 제초와 흙 풀기를 반복 | 미확인 | 사람 힘 | 삽주 |
| [CN109511291A](https://patents.google.com/patent/CN109511291A) | Partial | 평삭기가 표토 아래를 깎고 깎인 흙층이 이동 | 보행형 | 엔진 | 미확인 |
| [CN105874931A](https://patents.google.com/patent/CN105874931A) | Partial | 김매기 바퀴를 돌림 | 보행형 | 배터리 | 미확인 |
| [CN105453728A](https://patents.google.com/patent/CN105453728A) | Partial | 전기 괭이로 제초하고 흙을 품 | 승용형 | 배터리 | 미확인 |
| [CN108650900A](https://patents.google.com/patent/CN108650900A) | Partial | 고랑 흙을 풀고 김을 맴 | 트랙터 장착·견인 | 배터리 | 고구마 |
| [CN114846925A](https://patents.google.com/patent/CN114846925A) | Partial | 두둑 측벽의 잡초를 뒤집으며 떼고 흙을 부숨 (보조) | 트랙터 장착·견인 | 미확인 | 고구마 |
| [CZ36480U1](https://patents.google.com/patent/CZ36480U1) | Partial | 두둑 측면을 풀고 고랑 바닥 잡초를 제거 | 트랙터 장착·견인 | 미확인 | 감자 |
| [CN117501865A](https://patents.google.com/patent/CN117501865A) | Partial | 흙을 파서 뒤집으며 제초 (보조) | 부품 | 미확인 | 키가 큰 작물 |
| [CN114793499A](https://patents.google.com/patent/CN114793499A) | Partial | 깊게 풀고 뒤집으며 두둑 가운데 잡초를 양옆으로 밈 (보조) | 부품 | 미확인 | 미확인 |
| [RU182865U1](https://patents.google.com/patent/RU182865U1) | Partial | 위층 흙을 풀고 아래층을 굴려 내림 | 부품 | 미확인 | 미확인 |
| [CN107182995A](https://patents.google.com/patent/CN107182995A) | Partial | 땅을 깨는 제초 보습 | 승용형 | 엔진 | 미확인 |
| [CN117501874A](https://patents.google.com/patent/CN117501874A) | Partial | 여러 풀림 날이 흙을 나눔 | 미확인 | 미확인 | 차 |
| [CN105746481A](https://patents.google.com/patent/CN105746481A) | Partial | 표적 살포와 함께 땅을 팜 | 승용형 | 배터리 | 미확인 |
| [CN110140459A](https://patents.google.com/patent/CN110140459A) | Partial | 풀림 날과 제초 날 | 미확인 | 미확인 | 과수 |

M1 안에서도 구현은 갈린다. 흙을 던지는 것은 CN106688347A, 복토 기구는 CN118120452A와 CN115316054A, 배토 날은 CN110972578A, 보습은 CN109257960A, 흙 수집판은 CN106912202A, 나선 날은 CN108925152A다. 같은 원리라도 트랙터 장착, 보행형, 손도구, 승용 엔진이 함께 있다.

## 4. 수요와 기술의 불일치

| 코드 | 의미 | 이 파일에서 붙이는 기준 |
|---|---|---|
| G1 | 필요한 작업이나 결과의 일부만 충족 | 고랑 흙을 두둑으로 옮기는 동작이 인용에서 닫히지 않으면 후보. 결과 칸이 unclear이면 G1 미확인 |
| G2 | 목표 소농의 동력 접근과 다를 가능성 | 트랙터·엔진·배터리가 카드에 있으면 후보. 사람 힘만 있으면 해당 없음. 동력이 비면 미확인 |
| G3 | 장치 규모나 형태가 소농 작업과 다를 가능성 | 트랙터 장착·승용형이면 후보. 손도구·보행형이면 해당 없음. 부품만이거나 형태가 비면 미확인 |
| G4 | 작물·토양·재배 환경이 다름 | 기준은 옥수수 재배와 두둑 banking이다. 카드나 인용이 다른 작물, 또는 논·과수·차밭·포도원·갯벌·염류 토양을 말하면 후보. 옥수수와 두둑이 함께 적히면 해당 없음. 작물이나 두둑 여부가 없으면 미확인 |

후보는 가능성이다. 트랙터 장착이어도 소농이 그 동력을 쓸 수 있는지는 이 자료로 확인하지 않았다.

| 코드 | 후보 | 미확인 |
|---|---:|---:|
| G1 | 35 | 37 |
| G2 | 22 | 42 |
| G3 | 27 | 35 |
| G4 | 48 | 23 |

G1 해당 없음은 Direct 1건이다. G4 해당 없음은 옥수수와 두둑이 함께 적힌 CN113597996A, CN106954431A 2건이다.

## 5. 특허별 통합

| 특허 | 관계 | 작동 원리 | 구현 | 동력·형태 | 불일치 |
|---|---|---|---|---|---|
| [CN106688347A](https://patents.google.com/patent/CN106688347A) | Direct | M1 | 겉흙을 작물 포기 사이로 던짐 | 트랙터 · 트랙터 장착·견인 | G2 후보·G3 후보·G4 미확인 |
| [CN106717181A](https://patents.google.com/patent/CN106717181A) | Substitute | M2 | 자른 잡초를 제초 페달이 굴려 진흙에 묻음 | 미확인 · 보행형 | G1 후보·G2 미확인·G4 후보 |
| [CN114097322A](https://patents.google.com/patent/CN114097322A) | Substitute | M2 | 포기 사이 잡초를 눌러 흙 속에 으깸 | 배터리 · 승용형 | G1 후보·G2 후보·G3 후보·G4 후보 |
| [CN111345128A](https://patents.google.com/patent/CN111345128A) | Substitute | M2 | 제초 케이지가 줄 사이 잡초를 굴려 흙에 넣음 | 사람 힘·트랙터 · 미확인 | G1 후보·G2 후보·G3 미확인·G4 후보 |
| [KR20220035603A](https://patents.google.com/patent/KR20220035603A) | Substitute | M2 | 바퀴형 회전체가 구르며 잡초를 묻음 | 트랙터·사람 힘 · 트랙터 장착·견인 | G1 후보·G2 후보·G3 후보·G4 후보 |
| [CN112470563A](https://patents.google.com/patent/CN112470563A) | Substitute | M2 | 제초 바퀴가 찌르고 굴려 묻음 | 미확인 · 부품 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN112293392A](https://patents.google.com/patent/CN112293392A) | Substitute | M2 | 제초 롤러가 잡초를 진흙에 누름 | 미확인 · 부품 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN112088865A](https://patents.google.com/patent/CN112088865A) | Substitute | M2 | 누름 톱니가 뽑힌 풀을 흙에 누름 | 미확인 · 부품 | G1 후보·G2 미확인·G3 미확인·G4 미확인 |
| [CN109287257A](https://patents.google.com/patent/CN109287257A) | Substitute | M2 | 자른 잡초를 흙으로 다져 묻음 | 미확인 · 승용형 | G1 후보·G2 미확인·G3 후보·G4 미확인 |
| [CN107896522A](https://patents.google.com/patent/CN107896522A) | Substitute | M3 | 회전날이 잡초를 흙과 섞어 묻음 | 엔진 · 보행형 | G1 후보·G2 후보·G4 미확인 |
| [CN112534983A](https://patents.google.com/patent/CN112534983A) | Substitute | M3 | 잡초를 부숴 흙과 섞음 | 배터리 · 승용형 | G1 후보·G2 후보·G3 후보·G4 미확인 |
| [WO2022132975A1](https://patents.google.com/patent/WO2022132975A1) | Substitute | M3*·M4 | 중경 삽이 흙을 부수고 잡초를 뒤집음 | 미확인 · 트랙터 장착·견인 | G1 후보·G2 미확인·G3 후보·G4 미확인 |
| [CN105659955A](https://patents.google.com/patent/CN105659955A) | Substitute | M3 | 회전경운이 분쇄한 잡초를 흙에 섞음 | 트랙터 · 트랙터 장착·견인 | G1 후보·G2 후보·G3 후보·G4 후보 |
| [CN110741803A](https://patents.google.com/patent/CN110741803A) | Substitute | M3 | 자른 잡초를 갈아 엎은 흙과 섞어 깊이 묻음 | 미확인 · 부품 | G1 후보·G2 미확인·G3 미확인·G4 미확인 |
| [CN120345408A](https://patents.google.com/patent/CN120345408A) | Substitute | M3·M2* | 회전경운 뒤 남은 잡초를 흙 속에 누름 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 미확인 |
| [CN120266622A](https://patents.google.com/patent/CN120266622A) | Substitute | M3·M2* | 회전경운 뒤 진압기로 잡초를 흙 아래 넣음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN107173021A](https://patents.google.com/patent/CN107173021A) | Substitute | M3 | 잡초와 낙엽을 갈아 흙 속에 넣음 | 사람 힘 · 미확인 | G1 후보·G3 미확인·G4 후보 |
| [CN119121848A](https://patents.google.com/patent/CN119121848A) | Substitute | M3 | 스파르티나 식물과 뿌리를 깊이 파묻음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN115251029A](https://patents.google.com/patent/CN115251029A) | Substitute | M1 | 파낸 깊은 흙으로 쌓아 둔 스파르티나를 덮음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN111418295A](https://patents.google.com/patent/CN111418295A) | Substitute | M1*·M3 | 고랑에 잡초를 넣고 파낸 흙으로 채움 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN108293762A](https://patents.google.com/patent/CN108293762A) | Substitute | M3 | 뽑은 잡초를 흙에 묻음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [US20230021925A1](https://patents.google.com/patent/US20230021925A1) | Substitute | M2 | 분쇄한 잡초를 포기 사이에 밀어 넣어 묻음 | 트랙터 · 트랙터 장착·견인 | G1 후보·G2 후보·G3 후보·G4 후보 |
| [CN119032701B](https://patents.google.com/patent/CN119032701B) | Substitute | M2 | 누름 기구가 그루터기·짚을 이앙 깊이 아래로 누름 | 미확인 · 승용형 | G1 후보·G2 미확인·G3 후보·G4 후보 |
| [CN118120452A](https://patents.google.com/patent/CN118120452A) | Partial | M1*·M4 | 제초·분쇄 뒤 복토 기구로 잡초 위에 흙을 덮음 | 이동은 사람 힘, 작업은 유압·회전 구동 · 보행형 | G1 후보·G2 미확인·G4 후보 |
| [CN110972578A](https://patents.google.com/patent/CN110972578A) | Partial | M1*·M4 | 배토 날로 두둑 위에 흙을 덮고 흙을 풂 | 미확인 · 트랙터 장착·견인 | G1 미확인·G2 미확인·G3 후보·G4 후보 |
| [CN122477806A](https://patents.google.com/patent/CN122477806A) | Partial | M1*·M3 | 회전 칼날 뒤 복토 기구로 흙을 채워 북줌 | 미확인 · 트랙터 장착·견인 | G1 미확인·G2 미확인·G3 후보·G4 미확인 |
| [CN112586136A](https://patents.google.com/patent/CN112586136A) | Partial | M1*·M2 | 제초 바퀴로 흙 속 잡초를 빼고 성형판으로 북줌 | 트랙터 · 트랙터 장착·견인 | G1 미확인·G2 후보·G3 후보·G4 후보 |
| [CN113597996A](https://patents.google.com/patent/CN113597996A) | Partial | M1*·M4 | 심경·북주기 중경 쟁기 | 트랙터 · 트랙터 장착·견인 | G1 미확인·G2 후보·G3 후보·G4 해당 없음 |
| [CN109257960A](https://patents.google.com/patent/CN109257960A) | Partial | M1*·M4 | 좌우 보습으로 흙을 떠서 제초하고 북줌 | 사람 힘·트랙터 · 부품 | G1 미확인·G2 후보·G3 미확인·G4 후보 |
| [CN105145081A](https://patents.google.com/patent/CN105145081A) | Partial | M1*·M4 | 표토를 풀고 생육 후기 포기 밑을 북줌 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 후보 |
| [RU2612440C1](https://patents.google.com/patent/RU2612440C1) | Partial | M1 | 표토를 보호대로 옮기며 북줌 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 후보 |
| [RU2758517C1](https://patents.google.com/patent/RU2758517C1) | Partial | M1 | 이랑 표면의 표토를 옆으로 옮김 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 미확인 |
| [CN115316054A](https://patents.google.com/patent/CN115316054A) | Partial | M1 | 복토 장치로 고랑 밖에 흙을 덮음 | 트랙터 · 트랙터 장착·견인 | G1 미확인·G2 후보·G3 후보·G4 후보 |
| [CN117678417A](https://patents.google.com/patent/CN117678417A) | Partial | M1*·M4 | 골 파는 날과 복토판 | 미확인 · 트랙터 장착·견인 | G1 미확인·G2 미확인·G3 후보·G4 미확인 |
| [CN120694013A](https://patents.google.com/patent/CN120694013A) | Partial | M1*·M2 | 매몰 기구로 골을 메우고 다짐 | 미확인 · 트랙터 장착·견인 | G1 미확인·G2 미확인·G3 후보·G4 후보 |
| [CN106912202A](https://patents.google.com/patent/CN106912202A) | Partial | M1 | 흙 모으는 판으로 흙을 떠 올림 | 사람 힘 · 손도구 | G1 미확인·G4 미확인 |
| [CN108925152A](https://patents.google.com/patent/CN108925152A) | Partial | M1 | 나선 날이 흙을 양쪽으로 넘기며 골을 고침 | 엔진 · 승용형 | G1 미확인·G2 후보·G3 후보·G4 미확인 |
| [DE202024000532U1](https://patents.google.com/patent/DE202024000532U1) | Partial | M3*·M1 | 표토와 잡초층을 바닥으로 넣고 밭의 흙을 밈 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 미확인 |
| [CN121795165A](https://patents.google.com/patent/CN121795165A) | Partial | M3*·M4 | 자르고 뽑고 묻으며 표토를 뒤집음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN116472800A](https://patents.google.com/patent/CN116472800A) | Partial | M2*·M4 | 자르면서 잡초를 묻고 흙을 누름 | 미확인 · 부품 | G1 후보·G2 미확인·G3 미확인·G4 미확인 |
| [RU2734082C1](https://patents.google.com/patent/RU2734082C1) | Partial | M3 | 출아한 모를 흙 속에 갈아 넣음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN106717420A](https://patents.google.com/patent/CN106717420A) | Partial | M3 | 잡초와 낙엽을 묻고 흙을 뒤집음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN106954431A](https://patents.google.com/patent/CN106954431A) | Partial | M3*·M4 | 짚·잡초를 분쇄한 뒤 흙벽을 넘겨 묻음 | 트랙터 · 트랙터 장착·견인 | G1 후보·G2 후보·G3 후보·G4 해당 없음 |
| [CN107318405A](https://patents.google.com/patent/CN107318405A) | Partial | M3 | 푸른 풀을 뒤집어 묻음 | 사람 힘 · 미확인 | G1 후보·G3 미확인·G4 후보 |
| [CN107493894A](https://patents.google.com/patent/CN107493894A) | Partial | M3 | 보호대를 깊게 갈아 낙엽과 잡초를 묻음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN108012598A](https://patents.google.com/patent/CN108012598A) | Partial | M3 | 얕은 층을 넘긴 뒤 주 쟁기로 땅속에 넣음 | 트랙터 · 트랙터 장착·견인 | G1 후보·G2 후보·G3 후보·G4 미확인 |
| [CN109644706A](https://patents.google.com/patent/CN109644706A) | Partial | M3 | 8–10cm 파서 풀을 묻음 | 사람 힘 · 미확인 | G1 후보·G3 미확인·G4 후보 |
| [CN113303046A](https://patents.google.com/patent/CN113303046A) | Partial | M3*·M4 | 쇄토·그루터기 매몰 날이 흙을 부수며 묻음 | 미확인 · 트랙터 장착·견인 | G1 미확인·G2 미확인·G3 후보·G4 후보 |
| [CN113647240A](https://patents.google.com/patent/CN113647240A) | Partial | M1*·M3 | 쟁기로 간 뒤 복토 바퀴가 분쇄 잡초 위에 흙을 덮음 | 미확인 · 승용형 | G1 후보·G2 미확인·G3 후보·G4 후보 |
| [CN108496420A](https://patents.google.com/patent/CN108496420A) | Partial | M4 | 풀기·제초·파종을 하는 다목적 괭이 | 사람 힘 · 손도구 | G1 미확인·G4 미확인 |
| [RU2731983C1](https://patents.google.com/patent/RU2731983C1) | Partial | M4 | 과수 아래 흙을 풀고 잡초를 다룸 | 사람 힘 · 손도구 | G1 미확인·G4 후보 |
| [CN107079623A](https://patents.google.com/patent/CN107079623A) | Partial | M4 | 제초하면서 흙을 품 | 엔진 · 손도구 | G1 미확인·G2 후보·G4 후보 |
| [CN118661487A](https://patents.google.com/patent/CN118661487A) | Partial | M4 | 풀림 삽으로 땅을 부수고 품 | 사람 힘 · 보행형 | G1 미확인·G4 후보 |
| [CN107667577A](https://patents.google.com/patent/CN107667577A) | Partial | M4 | 얕은 갈기와 제초 | 사람 힘 · 보행형 | G1 미확인·G4 후보 |
| [CN112335495A](https://patents.google.com/patent/CN112335495A) | Partial | M4 | 모 시기에 제초와 흙 풀기를 반복 | 사람 힘 · 미확인 | G1 미확인·G3 미확인·G4 후보 |
| [CN109511291A](https://patents.google.com/patent/CN109511291A) | Partial | M4*·M1 | 평삭기가 표토 아래를 깎고 깎인 흙층이 이동 | 엔진 · 보행형 | G1 미확인·G2 후보·G4 미확인 |
| [CN105874931A](https://patents.google.com/patent/CN105874931A) | Partial | M4 | 김매기 바퀴를 돌림 | 배터리 · 보행형 | G1 미확인·G2 후보·G4 후보 |
| [CN105453728A](https://patents.google.com/patent/CN105453728A) | Partial | M4 | 전기 괭이로 제초하고 흙을 품 | 배터리 · 승용형 | G1 미확인·G2 후보·G3 후보·G4 후보 |
| [CN108650900A](https://patents.google.com/patent/CN108650900A) | Partial | M4 | 고랑 흙을 풀고 김을 맴 | 배터리 · 트랙터 장착·견인 | G1 미확인·G2 후보·G3 후보·G4 후보 |
| [CN114846925A](https://patents.google.com/patent/CN114846925A) | Partial | M3*·M4 | 두둑 측벽의 잡초를 뒤집으며 떼고 흙을 부숨 | 미확인 · 트랙터 장착·견인 | G1 미확인·G2 미확인·G3 후보·G4 후보 |
| [CZ36480U1](https://patents.google.com/patent/CZ36480U1) | Partial | M4 | 두둑 측면을 풀고 고랑 바닥 잡초를 제거 | 미확인 · 트랙터 장착·견인 | G1 미확인·G2 미확인·G3 후보·G4 후보 |
| [CN117501865A](https://patents.google.com/patent/CN117501865A) | Partial | M3*·M4 | 흙을 파서 뒤집으며 제초 | 미확인 · 부품 | G1 미확인·G2 미확인·G3 미확인·G4 미확인 |
| [CN114793499A](https://patents.google.com/patent/CN114793499A) | Partial | M3*·M4 | 깊게 풀고 뒤집으며 두둑 가운데 잡초를 양옆으로 밈 | 미확인 · 부품 | G1 미확인·G2 미확인·G3 미확인·G4 미확인 |
| [RU182865U1](https://patents.google.com/patent/RU182865U1) | Partial | M4 | 위층 흙을 풀고 아래층을 굴려 내림 | 미확인 · 부품 | G1 미확인·G2 미확인·G3 미확인·G4 미확인 |
| [CN107182995A](https://patents.google.com/patent/CN107182995A) | Partial | M4 | 땅을 깨는 제초 보습 | 엔진 · 승용형 | G1 미확인·G2 후보·G3 후보·G4 미확인 |
| [CN117501874A](https://patents.google.com/patent/CN117501874A) | Partial | M4 | 여러 풀림 날이 흙을 나눔 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 후보 |
| [CN105746481A](https://patents.google.com/patent/CN105746481A) | Partial | M4 | 표적 살포와 함께 땅을 팜 | 배터리 · 승용형 | G1 미확인·G2 후보·G3 후보·G4 미확인 |
| [CN113243268A](https://patents.google.com/patent/CN113243268A) | Partial | M3 | 로터리로 갈아 제초 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 후보 |
| [CN118525714A](https://patents.google.com/patent/CN118525714A) | Partial | M3 | 외래 풀을 깊게 갈고 부숨 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 후보 |
| [CN110140459A](https://patents.google.com/patent/CN110140459A) | Partial | M4 | 풀림 날과 제초 날 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 후보 |
| [CN110214660A](https://patents.google.com/patent/CN110214660A) | Partial | M3 | 이듬해 흙 전체를 다시 뒤집음 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 후보 |
| [CN111802202A](https://patents.google.com/patent/CN111802202A) | Partial | M3*·M2 | 잡잎을 흙에 섞어 다지고 얕게 뒤집음 | 미확인 · 미확인 | G1 후보·G2 미확인·G3 미확인·G4 후보 |
| [CN111990143A](https://patents.google.com/patent/CN111990143A) | Partial | M3 | 10–15cm 깊이로 기계 경운·제초 | 미확인 · 미확인 | G1 미확인·G2 미확인·G3 미확인·G4 후보 |

원리 칸의 별표는 대표 원리다. 불일치 칸은 4절 기준의 후보와 미확인이다.