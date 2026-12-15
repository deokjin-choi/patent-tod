# 데이터

특허 원자료와 분석 중간 결과를 두는 폴더입니다.
용량이 커서 Git에는 올리지 않습니다.

- `edge_ai/` — Edge AI 특허와 그 지식그래프. 안의 파일 배치는 옮기기 전과 같다.
- `agri/` — 농식품으로 좁힌 Lens 내보내기. `wipo-agri.csv`와, 그 파일이 나온 검색식 기록 `wipo-agri.txt`. 제초의 중국 simple family 는 `cn-weeding-patents-2004-2026-simplefamily.csv`, 중국을 뺀 같은 식은 `not-cn-weeding-patents-2004-2026-simplefamily.csv`, 같은 식에 손·축력·보행형 단어를 더한 파일은 `weeding-patents-detail-2004-2026-simplefamily.csv`이다. 검색식은 각각 같은 이름의 `.txt`에 있다. W1–W3 기능 매핑용 검색은 `weeding-w1w2w3-2004-2026-simplefamily.txt`에 있다. 손 필터는 없고, 세부 분류와 분류 문 AND 키워드의 합집합이다. CPC 파일은 `w1-w3-cpc.csv`이고, 그 식과 건수는 `w1-w3-cpc.txt`에 있다. IPC 검색은 나중에 한다. IPC 식은 검색 기록에 적어 두었다. 읽는 노트는 `01_paper/2026-winter/function-mapping/weeding-w1w2w3-search.md`이다. 소농 가구 자료는 `agri/lsms-worldbank/`에 두고, 읽는 노트는 `01_paper/2026-winter/social-needs/`에 둔다.
