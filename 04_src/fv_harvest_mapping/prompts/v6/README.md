# 카드 프롬프트 v6

v5와 같은 카드 JSON 필드를 쓴다. 달라진 점은 네 가지다.

1. 입력은 Google Patents 기계번역 영어가 아니라 특허 원문 언어다.
2. 원문 카드와 영어 카드를 따로 만든다. 사실 추출, 방법 C, 매핑은 영어 카드만 읽는다.
3. `means`에 `by hand`를 쓰라는 지시를 없앴다. 원문이 수단을 말하지 않으면 `not_specified`다.
4. 영어 카드만 글자 수 제한을 풀어, 번역이 단어 중간에서 잘리지 않게 한다. 원문 카드는 기존 v6 스키마를 유지한다.

파일:

- `card_pass.md`: 원문 카드
- `card_to_english.md`: 원문 카드를 영어 카드로 옮김
- `card_english_repair.md`: 영어 카드에 원문 글자나 잘린 단어·인용이 남으면 보정
- `card_v6.schema.json`: 원문 카드. v5와 같은 필드와 글자 수 제한
- `card_v6_english.schema.json`: 영어 카드. 같은 필드·선택지·loc/claim 패턴, 자유 서술 칸의 maxLength 없음
- `labels_v6.json`: v5와 같은 선택지

기본 파이프라인 버전은 아직 v5다. v6 파일럿은 `04_src/weeding_card/run_card_v6_multilingual.py`다.
