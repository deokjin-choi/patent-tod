# W2 Related Evidence 원문 대조 파일럿

> 2026-12-26. Google Patents 원문 언어 페이지와 영어 페이지를 받아, 카드·팩트·방법 C의 영어 Evidence를 원문 문단에 붙였다.
> 원본 카드·팩트·방법 C와 기존 영어 fulltext는 수정하지 않았다.
> 산출은 `05_data/agri/w1-w3-cpc/w2_evidence_original_pilot/`에 있다.

## 파일럿 대상

| 특허 | 원문 언어 | W2 | 저장 영어 본문 번호 | 원문 문단 수 | Evidence 수 | 정확 일치 | 문장 복원·토큰 | 미일치 | 카드 loc와 실제 문단이 같음 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| [CN106688347A](https://patents.google.com/patent/CN106688347A) | zh | direct | 없음 | 48 | 20 | 16 | 3 | 0 | 1 |
| [CN105659955A](https://patents.google.com/patent/CN105659955A) | zh | substitute | 있음 | 23 | 17 | 17 | 0 | 0 | 17 |
| [KR20220035603A](https://patents.google.com/patent/KR20220035603A) | ko | substitute | 없음 | 59 | 21 | 20 | 1 | 0 | 13 |
| [RU182865U1](https://patents.google.com/patent/RU182865U1) | ru | partial | 없음 | 22 | 12 | 12 | 0 | 0 | 8 |

## 확인된 점

- Google Patents 원문 언어 페이지(`/zh`, `/ko`, `/ru`)에는 번호가 붙은 원문 문단이 있다.
- 번역 특허의 영어 페이지에는 같은 번호의 영어 문단이 있고, 그 안에 원문 `google-src-text`가 같이 있다.
- 기존 수집 파서는 `description-paragraph`만 읽어서, 일부 중국어·한국어·러시아어 특허의 저장 영어 본문이 번호 없는 혼합 문단 하나로 남아 있다.
- 그 특허들의 카드 `loc`는 입력에 `[P0001]` 표시가 없었기 때문에, 실제 원문 문단 번호와 다를 수 있다. 인용 문장으로 다시 찾아야 한다.
- 영어 인용이 저장 당시 번역문과 한 글자도 다르지 않으면 해당 영어 문단을 찾고, 같은 번호의 원문 문단을 붙일 수 있다.
- 저장 영어 본문에 번호가 있으면 그 번호를 우선한다. 현재 Google Patents 영어 번역이 수집 당시와 달라져도, 카드가 읽은 문장으로 문단을 찾을 수 있다.
- 카드·팩트·방법 C가 원문을 조금 바꿔 인용한 경우에는 저장 영어에서 가장 가까운 문장을 되찾은 뒤 그 문장이 있는 문단을 고른다.
- 1:1 대응의 단위는 문장보다 문단이다. Google Patents의 원문 표시가 문단 단위이기 때문이다.

## 파일럿 판단

중국어·한국어·러시아어 특허에서 원문 문단을 받아 영어 Evidence에 붙이는 일은 된다. 이번 4건 70개 인용은 모두 원문 문단까지 연결됐다.
다만 저장 영어 본문에 문단 번호가 없던 특허는 카드 `loc`를 그대로 믿으면 안 된다. CN106688347A의 `[P0033]`은 실제로는 `[P0016]`이고, KR20220035603A의 `[P0014]`는 실제로는 `[P0017]`이다.
영어 번역이 원문 일부를 빠뜨린 인용도 있다. CN106688347A 기능 2의 영어 인용은 저장 영어에 없고, 원문 `[P0016]`의 `封土罩能够防止土垡飞起压苗`에 해당한다. 이런 행은 문장 복원으로 문단은 찾았지만, 영어 인용과 영어 번역이 축자로 같지는 않다.
73건 전체로 넓히기 전에, 번호 없는 저장 본문 22건은 인용 문장으로 문단을 다시 찾고, 축자가 아닌 인용은 따로 표시하는 방식이 필요하다.

## 대조 예시

### CN106688347A · card_function · functions[1]

- 카드 loc: `[P0033]`
- 실제 문단: `[P0016]` · 맞춤 `exact` · 카드 loc 일치 `False`
- 영어 Evidence: rotating cutter head can chop and turn up the surface layer between the rows of crops to remove the weeds between the rows
- 영어 문단: The beneficial effects of the present invention are: the rotating cutter head can chop and turn up the surface layer between the rows of crops to remove the weeds between the rows; Throw the topsoil to the seedlings of the crops to suppress the weeds in the seedlings. The cutting is comprehensive, the soil crushing performance is good, the operation efficiency is high, the weeding is thorough, and it can be combined with subsoiling and topdressing. The promotion prospect is very promising.
- 원문 문단: 本发明的有益效果是：转动的刀盘能够把作物行间的表层切碎翻起而除掉行间的杂草，刀盘上方的封土罩能够防止土垡飞起压苗，又能把适量的表土抛到作物的苗间，压灭苗间的杂草，切割全面，碎土性能好，作业效率高，除草彻底，并且可以与深松追肥相结合，推广前景十分可观。

### CN106688347A · card_function · functions[2]

- 카드 loc: `[P0033]`
- 실제 문단: `[P0016]` · 맞춤 `clause_recovered_sentence` · 카드 loc 일치 `False`
- 영어 Evidence: sealing soil cover can prevent soil clods from flying up and pressing seedlings, and can throw a suitable amount of topsoil into the seedlings of the crops to suppress the weeds in the seedlings
- 영어 문단: The beneficial effects of the present invention are: the rotating cutter head can chop and turn up the surface layer between the rows of crops to remove the weeds between the rows; Throw the topsoil to the seedlings of the crops to suppress the weeds in the seedlings. The cutting is comprehensive, the soil crushing performance is good, the operation efficiency is high, the weeding is thorough, and it can be combined with subsoiling and topdressing. The promotion prospect is very promising.
- 원문 문단: 本发明的有益效果是：转动的刀盘能够把作物行间的表层切碎翻起而除掉行间的杂草，刀盘上方的封土罩能够防止土垡飞起压苗，又能把适量的表土抛到作物的苗间，压灭苗间的杂草，切割全面，碎土性能好，作业效率高，除草彻底，并且可以与深松追肥相结合，推广前景十分可观。

### CN106688347A · method_c · W2

- 카드 loc: `[P0033]`
- 실제 문단: `[P0016]` · 맞춤 `recovered_sentence` · 카드 loc 일치 `False`
- 영어 Evidence: throw a suitable amount of topsoil into the seedlings of the crops to suppress the weeds in the seedlings
- 영어 문단: The beneficial effects of the present invention are: the rotating cutter head can chop and turn up the surface layer between the rows of crops to remove the weeds between the rows; Throw the topsoil to the seedlings of the crops to suppress the weeds in the seedlings. The cutting is comprehensive, the soil crushing performance is good, the operation efficiency is high, the weeding is thorough, and it can be combined with subsoiling and topdressing. The promotion prospect is very promising.
- 원문 문단: 本发明的有益效果是：转动的刀盘能够把作物行间的表层切碎翻起而除掉行间的杂草，刀盘上方的封土罩能够防止土垡飞起压苗，又能把适量的表土抛到作物的苗间，压灭苗间的杂草，切割全面，碎土性能好，作业效率高，除草彻底，并且可以与深松追肥相结合，推广前景十分可观。

### KR20220035603A · card_function · functions[2]

- 카드 loc: `[P0014]`
- 실제 문단: `[P0017]` · 맞춤 `exact` · 카드 loc 일치 `False`
- 영어 Evidence: the rolling body rolls and buries the weeds due to the force pulled by the tow machine
- 영어 문단: In addition, since the rolling body rolls and buries the weeds due to the force pulled by the tow machine, no power is required and the structure is greatly simplified, making manufacturing simple and manufacturing cost low.
- 원문 문단: 또한, 견인기에 의해 견인되는 힘에 의해 구름체가 굴러서 잡초를 매몰시키게 되므로, 동력이 필요하지 않아 그 구조가 매우 단순화 됨으로써 제조가 간편하고, 제조비용이 저렴한 효과가 있다.

### RU182865U1 · card_function · functions[3]

- 카드 loc: `[P0001]`
- 실제 문단: `[P0001]` · 맞춤 `exact` · 카드 loc 일치 `True`
- 영어 Evidence: used in tools for loosening the upper and rolling down the underlying soil layers, leveling its surface and destroying weeds
- 영어 문단: The proposed utility model relates to mechanical engineering and can be used in tools for loosening the upper and rolling down the underlying soil layers, leveling its surface and destroying weeds.
- 원문 문단: Предлагаемая полезная модель относится к машиностроению и может использоваться в орудиях для рыхления верхнего и прикатывания нижележащего слоев почвы, выравнивания ее поверхности и уничтожения сорняков.

### CN105659955A · card_function · functions[1]

- 카드 loc: `[P0023]`
- 실제 문단: `[P0023]` · 맞춤 `stored_exact` · 카드 loc 일치 `True`
- 영어 Evidence: root stubble shredding unit 3 is by the stalk on earth's surface, root stubble, weeds are pulverized
- 영어 문단: During use, change speed gear box 2 is connected for complete machine provides power with power-equipment, transmission gear box 5 drives root stubble shredding unit 3 respectively, broken soil rotary tillage device 4 and suppression limited depth roller 8 work, root stubble shredding unit 3 is by the stalk on earth's surface, root stubble, weeds are pulverized, broken soil rotary tillage device 4 real tillage and by pulverize after stalk, root stubble, weeds are admixed in soil and use as base fertilizer, rotation axis 7 on pressure limited depth roller 8 drives the screw conveyor shaft of can fertilizer 10 to rotate, fertilizer is mixed in soil, dust-proof apparatus for shaping 6 is arranged between broken soil rotary tillage device 4 and suppression shaping depth stop device 8, it is stir up a cloud of dust to control not cause when broken soil rotary tillage device 5 works, dust-proof apparatus for shaping 6 and suppression shaping depth stop device 8 shaping simultaneously can significantly promote grading degree. by regulating, arm 14, connecting lever bearing pin 9 link at facility rear the whole depth stop device 8 of suppression at described frame 1 rear, roll along earth's surface, are in order to the soil of pine of front rotary tillage being stretched tight is suppressed, prevent moisture from evaporating, reach soil moisture conservation. once just can complete to apply fertilizer, the broken stubble of stalk weeds is buried, turn over and operation is suppressed in earth's surface shaping. stalk weeds are removed and need not carry out separately again, significantly promote working efficiency.
- 원문 문단: 使用时，变速齿轮箱2与动力设备连接为整机提供动力，传动齿轮箱5分别带动根茬粉碎装置3、碎土旋耕装置4和镇压限深辊8工作，根茬粉碎装置3将地表上的秸秆、根茬、杂草粉碎，碎土旋耕装置4翻耕土地并将粉碎后的秸秆、根茬、杂草拌入土中作为底肥使用，压限深辊8上的转动轴7带动肥料箱10的螺旋输送轴转动，将肥料混入土壤中，防尘整形装置6设置在碎土旋耕装置4与镇压整形限深装置8之间，是为了控制碎土旋耕装置5工作时不造成尘土飞扬，防尘整形装置6和镇压整形限深装置8同时整形可大幅提升地表平整度。所述机架1后方的镇压整限深装置8通过调节臂14、拐臂销轴9绞接在机具后方，沿地表滚动，是为了将前方旋耕绷松的土壤进行镇压，防止水分蒸发，达到保墒。一次便可完成施肥、秸秆杂草碎茬掩埋、翻耕和地表整形镇压作业。秸秆杂草清除不必再单独进行，大幅提升工作效率。

## 정확 일치가 아닌 인용

| 특허 | 출처 | 키 | 카드 loc | 실제 문단 | 방법 | 영어 Evidence |
|---|---|---|---|---|---|---|
| CN106688347A | card_function | functions[2] | [P0033] | [P0016] | clause_recovered_sentence | sealing soil cover can prevent soil clods from flying up and pressing seedlings, and can throw a suitable amount of topsoil into the seedlings of the crops to suppress the weeds in the seedlings |
| CN106688347A | facts | W2_soil_moves_to_ridge | [P0033] | [P0016] | recovered_sentence | throw a suitable amount of topsoil into the seedlings of the crops |
| CN106688347A | facts | W3_between_crop | [P0033] | [P0016] | recovered_sentence | remove the weeds between the rows of crops |
| CN106688347A | method_c | W2 | [P0033] | [P0016] | recovered_sentence | throw a suitable amount of topsoil into the seedlings of the crops to suppress the weeds in the seedlings |
| KR20220035603A | facts | W2_other_burial_principle | [P0001] | [C1] | recovered_sentence | wheel-shaped rolling body with pressing piece |

## 산출 파일

- 실행 코드: `04_src/weeding_card/pilot_w2_evidence_original.py`
- 원문 파싱: `original/{patent_id}.json`
- 영어·원문 문단 정렬: `aligned/{patent_id}.json`
- Evidence 대조표: `evidence_matches.csv`, `evidence_matches.json`
