# 중국 특허 카드 기능 비교: 영어 기계번역 vs 중국어 원문

> 2026-12-28. 같은 v5 카드 프롬프트로 만든 중국 특허 10건을, 입력 언어만 나눠 기능별로 적었다.
> 영어 카드는 기존 Google Patents `/en` 기계번역 입력이고, 중국어 카드는 `/zh` 원문 입력이다.
> 기능 ID는 카드마다 따로 매겨져 있어, 영어 1번과 중국어 1번이 같은 동작이라는 뜻은 아니다.

역할은 `main`을 Main (핵심), `auxiliary`를 Auxiliary (보조)로 적었다.
수행 주체는 `invention`을 발명, `human`을 사람, `not_specified`를 미기재로 적었다.

---

## CN108124520A

장치. 영어 제목 `dual vertical deep ploughing machine`, 중국어 제목 `一种双立轴深耕机`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | divide → soil (토양 절단) | 발명 | dextrorotation cutter and left-handed cutter (우선회·좌선회 커터) | [P0013] "use the rotary cutting method to reduce the traction power" | 회전 절삭으로 견인 동력을 줄인다고 적혀 있으나, 저장 영어 본문에는 `[P0013]` 번호가 없고 인용도 커터 동작을 직접 말하지 않음 |
| 2 | Auxiliary (보조) | rotate → first and second vertical shaft type深耕机构 (제1·제2 입축 심경기구 회전) | 발명 | speed changer and transfer gear (변속기와 분동 기어) | [C1] "rotating speed is equal, rotation side To on the contrary" | 두 기구의 회전수는 같고 회전 방향은 반대라고 하나, 인용이 기계번역 비문임 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | divide → 土壤 (토양 절단) | 발명 | 旋切刀 (선회 절삭날) | [P0036] "依次被第一把右旋切刀12a、第二把右旋切刀12b、第三把右旋切刀12c、第四把右旋切刀12d、第五把右旋切刀12e、第六把右旋切刀12f分段旋切" | 토양이 우선회 절삭날 여섯 날에 차례로 나뉘어 절삭됨 |
| 2 | Main (핵심) | transport → 切下的土壤 (절삭된 토양 이송) | 발명 | 螺旋绞龙 (나선 오거) | [P0036] "切下的土壤沿螺旋绞龙10上升一段距离后，在离心力的作用下被抛向后方" | 잘린 흙이 나선 오거를 따라 올라간 뒤 원심력으로 뒤로 던져짐 |
| 3 | Main (핵심) | condition → 土壤 (토양 경운) | 발명 | 旋切刀与螺旋绞龙组合 (절삭날과 나선 오거 조합) | [P0014] "利用旋切刀与螺旋绞龙组合，实现土壤的翻耕" | 절삭날과 나선 오거를 함께 써서 토양을 뒤집음 |
| 4 | Auxiliary (보조) | rotate → 第一立轴式深耕机构 (제1 입축 심경기구 회전) | 발명 | 分动器 (분동장치) | [P0035] "经分动器4将动力一分为二分别输出到第一立轴式深耕机构5、第二立轴式深耕机构6" | 분동장치가 동력을 둘로 나눠 두 심경기구에 전달함 |
| 5 | Auxiliary (보조) | rotate → 第二立轴式深耕机构 (제2 입축 심경기구 회전) | 발명 | 分动器 (분동장치) | [P0035] "并分别使其沿相反的方向旋转" | 두 기구를 서로 반대 방향으로 회전시킴 |

---

## CN110800500A

장치. 영어 제목 `vertical planting device for vegetable planting in agricultural greenhouse`, 중국어 제목 `一种农业大棚蔬菜种植用纵向种植装置`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | contain → vegetables (채소 수용) | 발명 | planting unit (식재 유닛) | [C1] "plant unit (3), results unit (4), reinforced unit (5)" | 독립항이 식재·수확·가압 유닛을 나열함. 동작보다 부품 목록에 가까움 |
| 2 | Main (핵심) | separate → vegetable roots from edible parts (뿌리와 가식부 분리) | 발명 | planting unit and harvesting mechanism (식재 유닛과 수확 기구) | [P0027] "can be separated from each other, and the vegetables can be raised" | 수확 때 서로 분리할 수 있다고 하나, 저장 영어 본문에 `[P0027]` 번호가 없음 |
| 3 | Auxiliary (보조) | condition → soil (토양 풀기) | 발명 | strong spring (강한 스프링) | [P0028] "can also将 the soil in the inner cavity of the planting unit be loosened" | 식재 유닛 안 흙을 풀 수 있다고 하나, 인용에 한자가 섞이고 `[P0028]` 번호가 없음 |
| 4 | Auxiliary (보조) | divide → residual vegetable roots (잔뿌리 절단) | 발명 | strong spring (강한 스프링) | [P0028] "can also will the remaining vegetable roots be crushed" | 남은 뿌리를 으깰 수 있다고 하나, 인용이 원문을 고쳐 씀 |
| 5 | Auxiliary (보조) | supply → fertilizer and water (비료와 물 공급) | 사람 | material storage cover (저장 덮개) | [P0022] "can be placed directly on the storage hood, it mainly enters" | 저장 덮개 쪽으로 들어간다고 하나, 두 문장을 붙인 인용이고 번호가 없음 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | contain → vegetables (채소 재배) | 발명 | 种植单元 (식재 유닛) | [P0032] "通过蔬菜口403在指定区域进行蔬菜种植的播种" | 채소 구멍으로 지정 구역에 채소를 파종함 |
| 2 | Auxiliary (보조) | supply → fertilizer and water (비료와 물 공급) | 발명 | 加料单元 (가료 유닛) | [P0032] "在存料罩501的内腔倒入需要的水和肥料" | 저장 덮개 안에 필요한 물과 비료를 넣음 |
| 3 | Main (핵심) | separate → edible part from roots (가식부와 뿌리 분리) | 발명 | 收获单元 (수확 유닛) | [P0020] "在农作物收成的时候便可以将蔬菜的根部与可食用部分相互分离" | 수확 때 채소 뿌리와 먹을 수 있는 부분을 서로 분리함 |
| 4 | Auxiliary (보조) | divide → soil and roots (흙과 뿌리 절단) | 발명 | 强力弹簧 (강력 스프링) | [P0011] "在强力弹簧发生动作的时候便可以将结块的土壤破碎以及蔬菜根须截断" | 강력 스프링이 움직일 때 굳은 흙을 부수고 채소 잔뿌리를 자름 |
| 5 | Auxiliary (보조) | translate → 种植箱 (식재 상자 이동) | 사람 | 操作盘 and 把手 (조작판과 손잡이) | [P0032] "通过把手7转动操作盘6.操作盘6带动推送盘8向下运动" | 손잡이로 조작판을 돌리면 밀어내는 원판이 아래로 움직임 |

---

## CN104472151A

방법. 영어 제목 `implantation methods for honeysuckle`, 중국어 제목 `金银花的种植方法`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | position → honeysuckle (금은화 정식) | 사람 | by hand (손작업) | [C1] "carry out honeysuckle transplanting, often before transplanting per muly evenly apply" | 금은화를 옮겨 심는다고 하나, 인용에 수단은 없고 `by hand`는 원문에 없음 |
| 2 | Auxiliary (보조) | supply → fertilizer (비료 공급) | 사람 | by hand (손작업) | [C1] "evenly apply farmyard manure 2000 ~ 3000kg, and phosphorus potassium complex fertilizer" | 퇴비와 인산칼륨 복합비료를 고르게 준다고 하나, 손작업 표현은 없음 |
| 3 | Auxiliary (보조) | remove → weeds (잡초 제거) | 사람 | by hand (손작업) | [C1] "transplant second month and start weeding, weeds are with seeing with removing" | 옮겨 심은 다음 달부터 보이는 대로 김맨다고 하나, 기계번역 비문이고 손작업 표현은 없음 |
| 4 | Main (핵심) | divide → branch (가지 절단) | 사람 | by hand (손작업) | [C1] "ground cuts off and gives over to trunk, all the other branches" | 지면에서 잘라 줄기로 남기고 나머지 가지를 친다고 하나, 손작업 표현은 없음 |
| 5 | Main (핵심) | divide → top (끝순 절단) | 사람 | by hand (손작업) | [C1] "be that the spray bar that 40-60cm newly takes out then is pinched" | 40–60cm 새 가지를 적심한다고 하나, `spray bar`는 기계번역이고 손작업 표현은 없음 |
| 6 | Auxiliary (보조) | remove → disease and insect pest (병해충 방제) | 사람 | biologic product and chemical pesticide (생물제제와 화학 농약) | [C1] "scientifical use high-efficiency low-toxicity biologic product and low toxicity and low residue" | 저독 생물제제와 저잔류 화학 농약을 쓰라고 함 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | position → 金银花 (금은화 정식) | 사람 | 穴栽 (구덩이 심기) | [C1] "采用穴距为1.8m×1.5m进行穴栽" | 포기 사이 1.8m×1.5m로 구덩이를 파고 심음 |
| 2 | Main (핵심) | supply → fertilizer (비료 공급) | 사람 | 撒施 (흩어 뿌림) | [C1] "移栽前每亩均匀施撒农家肥2000～3000kg" | 옮겨 심기 전 무당 퇴비 2000–3000kg을 고르게 뿌림 |
| 3 | Auxiliary (보조) | remove → weeds (잡초 제거) | 사람 | by hand (손작업) | [C1] "移栽第二个月开始除草，杂草随见随除" | 옮겨 심은 둘째 달부터 보이는 대로 김맴. 원문에 손작업 표현은 없음 |
| 4 | Main (핵심) | shape → tree form (수형 정리) | 사람 | 棚架 (덕장) | [C1] "开始架设棚架，整理树形" | 이듬해 봄 덕장을 세우고 나무 모양을 잡음 |
| 5 | Main (핵심) | divide → branches (가지 절단) | 사람 | by hand (손작업) | [C1] "将当年生长健壮的枝条留2-3根" | 그해 튼튼한 가지 2–3개만 남김. 원문에 손작업 표현은 없음 |
| 6 | Main (핵심) | divide → flower branches (꽃가지 절단) | 사람 | by hand (손작업) | [C1] "将长度为40-60cm当年新抽的花枝条打顶" | 길이 40–60cm인 그해 꽃가지를 적심함. 원문에 손작업 표현은 없음 |
| 7 | Auxiliary (보조) | condition → pests and diseases (병해충 관리) | 사람 | 生物制剂和低毒低残留化学农药 (생물제제와 저독 저잔류 화학 농약) | [C1] "及时对病虫害进行防治" | 병해충을 제때 방제함. 약제 이름은 같은 독립항에 있음 |

---

## CN104996207A

방법. 영어 제목 `prevention and controls for pseudo-ginseng thrips`, 중국어 제목 `一种三七蓟马的防治方法`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Auxiliary (보조) | condition → soil (토양 개량) | 발명 | microorganism fertilizer (미생물 비료) | [P0030] "microorganism fertilizer effectively can improve soil structure and soil" | 미생물 비료가 토양 구조를 개선한다고 함 |
| 2 | Auxiliary (보조) | remove → water (물 빼기) | 발명 | field of draining (배수 포장) | [C1] "select loose, the good field of draining, drain the water away in time" | 배수가 좋은 밭을 고르고 고인 물을 빼라고 하나, `field of draining`은 `排水良好`의 기계번역임 |
| 3 | Main (핵심) | remove → onion thrips (파총채벌레 제거) | 발명 | Imidacloprid soluble concentrates (이미다클로프리드 액제) | [C1] "200 grams per liter Imidacloprid soluble concentrates, 4000 times of liquid are sprayed" | 이미다클로프리드 액제 4000배액을 뿌림 |
| 4 | Main (핵심) | remove → onion thrips (파총채벌레 제거) | 발명 | plant extractss (식물 추출물) | [C1] "field sprays the plant extractss such as matrine, jervine, Osthole, jamaicin, nimbin" | 마트린 등 식물 추출물을 뿌림. `plant extractss`는 철자 오류를 그대로 옮김 |
| 5 | Main (핵심) | remove → onion thrips (파총채벌레 제거) | 발명 | hunt stinkbug predation (사냥 노린재 포식) | [C1] "conservation and utilization little Hua spring and magnificent Ju hunt stinkbug predation onion thrips" | 천적을 보호해 총채벌레를 잡아먹게 한다고 하나, 천적 이름이 기계번역으로 깨짐 |
| 6 | Auxiliary (보조) | remove → weeds (잡초 제거) | 사람 | by hand (손작업) | [C1] "Do rural area health well, remove weeds in field, reduce worm source" | 포장 위생을 지키고 잡초를 없애 벌레 발생원을 줄임. 손작업 표현은 없음 |
| 7 | Main (핵심) | remove → pseudo-ginseng thrips (삼칠 총채벌레 제거) | 발명 | deltamethrin milk oil (델타메트린 유제) | [C1] "With the 1500 times of liquid spraying controls of 25 grams per liter deltamethrin milk oil" | 델타메트린 1500배액을 뿌림. `milk oil`은 `乳油`의 기계번역임 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | condition → soil (토양 개량) | 발명 | 地福来微生物肥 and 沃益多微生物肥 (디푸라이·워이둬 미생물 비료) | [P0030] "采用地福来微生物肥可以有效的改善土壤结构和土壤的生物菌落" | 디푸라이 미생물 비료가 토양 구조와 미생물 군집을 개선함 |
| 2 | Main (핵심) | remove → 烟蓟马 (파총채벌레 제거) | 발명 | 吡虫啉可溶液剂 and 植物提取物 (이미다클로프리드 액제와 식물 추출물) | [C1] "喷施苦参碱、藜芦碱、蛇床子素、小檗碱、印楝素等植物提取物来防治烟蓟马" | 마트린 등 식물 추출물을 뿌려 파총채벌레를 방제함 |
| 3 | Main (핵심) | remove → 烟蓟马 (파총채벌레 제거) | 발명 | 小花春 and 华姖猎蝽 (작은꽃노린재와 화희사냥노린재) | [C1] "保护和利用小花春和华姖猎蝽捕食烟蓟马" | 두 천적을 보호·이용해 파총채벌레를 잡아먹게 함 |
| 4 | Auxiliary (보조) | remove → 田间杂草 (포장 잡초 제거) | 사람 | by hand (손작업) | [C1] "搞好田园卫生，清除田间杂草，减少虫源" | 포장 위생을 지키고 잡초를 없애 벌레 발생원을 줄임. 원문에 손작업 표현은 없음 |
| 5 | Main (핵심) | remove → 三七蓟马 (삼칠 총채벌레 제거) | 발명 | 溴氰菊酯乳油 (델타메트린 유제) | [C1] "用25克/升溴氰菊酯乳油1500倍液喷雾防治" | 델타메트린 유제 1500배액을 뿌려 방제함 |

---

## CN106576843A

방법. 영어 제목 `greenhouse cultivation Pericarpium Lagenariae hispidae high yield hangs climing method`, 중국어 제목 `一种大棚栽培瓠子高产的吊蔓方法`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Auxiliary (보조) | condition → blade face (잎 처리) | 사람 | growth inhibitor (생장 억제제) | [C1] "using growth inhibitor, carry out blade face top and spray" | 생장 억제제를 잎 끝에 뿌림 |
| 2 | Main (핵심) | guide → Pericarpium Lagenariae hispidae (박 덩굴 유인) | 사람 | horizontal nylon rope (가로 나일론 줄) | [C1] "progressively the climing whole of Pericarpium Lagenariae hispidae is guided on shelf" | 박 덩굴 전체를 단계적으로 시렁에 올림 |
| 3 | Main (핵심) | secure → climing bottom (덩굴 아랫부분 고정) | 사람 | horizontal nylon rope (가로 나일론 줄) | [C1] "the climing bottom of Pericarpium Lagenariae hispidae is tied up on minimum horizontal nylon rope" | 덩굴 아랫부분을 가장 낮은 가로 줄에 묶음 |
| 4 | Auxiliary (보조) | remove → melon (열매 제거) | 사람 | by hand (손작업) | [C1] "every 2 leaf stays 1 melon" | 잎 두 장마다 열매 하나를 남김. 적과 동작인데 카드가 `remove melon`으로 요약했고 손작업 표현은 없음 |
| 5 | Auxiliary (보조) | supply → liquid manure (물비료 공급) | 사람 | by hand (손작업) | [C1] "carry out a liquid manure for 7-10 days and pour Fill" | 7–10일마다 물비료를 준다고 하나, `pour Fill`은 기계번역이고 손작업 표현은 없음 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Auxiliary (보조) | condition → leaf surface (잎 처리) | 미기재 | 生长抑制剂 (생장 억제제) | [C1] "采用生长抑制剂，进行叶面顶端喷施" | 생장 억제제를 잎 끝에 뿌림 |
| 2 | Main (핵심) | position → 瓠子蔓 (박 덩굴 배치) | 사람 | 塑料丝带 (플라스틱 끈) | [C1] "在纵向用塑料丝带先将瓠子蔓吊在最低一根横向尼龙绳上" | 플라스틱 끈으로 덩굴을 가장 낮은 가로 나일론 줄에 매닮 |
| 3 | Main (핵심) | guide → 瓠子蔓 (박 덩굴 유인) | 사람 | 横向尼龙绳 (가로 나일론 줄) | [C1] "逐步将瓠子蔓全部引向架子上" | 덩굴 전체를 단계적으로 시렁에 올림 |
| 4 | Auxiliary (보조) | condition → 花瓣 (꽃잎 처리) | 사람 | 蘸花处理 (꽃 담금 처리) | [C1] "对花瓣进行蘸花处理" | 꽃잎에 蘸花 처리를 함 |
| 5 | Auxiliary (보조) | supply → 水肥 (물비료 공급) | 사람 | 浇水追肥 (관수와 웃거름) | [C1] "进行浇水追肥，瓠子生长过程中，根椐天气和土壤水分状况7-10天进行一次水肥浇灌" | 물을 주고 웃거름을 하며, 생육 중 7–10일마다 물비료를 줌 |

---

## CN106717420A

방법. 영어 제목 `passion fruit tree fertilizing method`, 중국어 제목 `百香果树施肥方法`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | supply → fertilizer (비료 공급) | 미기재 | by hand (손작업) | [C1] "every plant of passion fruit sapling applies the dilute urea solution" | 나무마다 묽은 요소액을 준다고 하나, 손작업 표현은 없음 |
| 2 | Auxiliary (보조) | position → weeds (잡초 깔기) | 미기재 | by hand (손작업) | [C1] "plantation Ground surface bedding 5-10cm weeds water conservations" | 땅 위에 잡초를 5–10cm 깔아 물을 지킨다고 하나, 기계번역 비문이고 손작업 표현은 없음 |
| 3 | Auxiliary (보조) | transport → water (물 공급) | 미기재 | by hand (손작업) | [C1] "weeds surface is watered moisturizing" | 잡초 위에 물을 주어 습기를 유지함. 손작업 표현은 없음 |
| 4 | Auxiliary (보조) | divide → soil (토양 경운) | 미기재 | by hand (손작업) | [C1] "Winter digs to planting site, turns over Soil" | 겨울에 심는 땅을 갈아엎음. 손작업 표현은 없음 |
| 5 | Auxiliary (보조) | collect → weeds and broken branches (잡초와 잔가지 모으기) | 미기재 | by hand (손작업) | [C1] "imbeds the weeds and the broken branches and fallen leaves" | 잡초와 꺾인 가지, 낙엽을 묻음. 손작업 표현은 없음 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | supply → fertilizers (비료 공급) | 미기재 | by hand (손작업) | [C1] "每株百香果树苗施0 .5%的稀尿素溶液2-3kg或农家肥3-4kg" | 나무마다 0.5% 묽은 요소액 2–3kg 또는 퇴비 3–4kg을 줌. 원문에 손작업 표현은 없음 |
| 2 | Auxiliary (보조) | condition → soil moisture (토양 수분 유지) | 미기재 | weeds (잡초) | [C1] "种植地表面铺盖5-10cm杂草保水" | 심는 땅 위에 잡초를 5–10cm 깔아 물을 지킴 |
| 3 | Auxiliary (보조) | supply → water (물 공급) | 미기재 | by hand (손작업) | [C1] "杂草表面浇水保湿" | 잡초 위에 물을 주어 습기를 유지함. 원문에 손작업 표현은 없음 |
| 4 | Auxiliary (보조) | shape → planting ground (심는 땅 정리) | 미기재 | by hand (손작업) | [C1] "冬季对种植地翻土" | 겨울에 심는 땅을 갈아엎음. 원문에 손작업 표현은 없음 |

---

## CN107173021A

방법. 영어 제목 `mulberry tree woods interplants the cultural method of the peaceful root of purple-flowered peucedan`, 중국어 제목 `桑树林套种宁前胡的栽培方法`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | position → peaceful root of purple-flowered peuceds (전호 자리 선정) | 사람 | by hand (손작업) | [C1] "The gradient is selected at 10 °~40 °, soil is that the hillside mulberry tree woods" | 경사 10–40°의 산비탈 뽕나무를 고름. 장소 선정인데 손작업으로 적음 |
| 2 | Auxiliary (보조) | condition → soil (토양 경운) | 사람 | by hand (손작업) | [C1] "weeds and dry branches and fallen leaves is ploughed under in soil, basal dressing" | 잡초와 마른 가지, 낙엽을 흙에 갈아넣고 밑거름을 줌. 손작업 표현은 없음 |
| 3 | Main (핵심) | import → seeds (씨 뿌리기) | 사람 | by hand (손작업) | [C1] "Peaceful root of purple-flowered peucedanum sowing is carried out between March December" | 12–3월에 전호를 뿌림. 기계번역이 달 순서를 뒤집었고 손작업 표현은 없음 |
| 4 | Auxiliary (보조) | remove → weeds (잡초 제거) | 사람 | by hand (손작업) | [C1] "Annual October to loosened the soil between November and weeding once" | 해마다 10–11월에 흙을 풀고 김을 맴. 손작업 표현은 없음 |
| 5 | Auxiliary (보조) | supply → topdress (웃거름) | 사람 | by hand (손작업) | [C1] "Peaceful root of purple-flowered peucedanum growth period topdresses twice altogether" | 생육기에 웃거름을 두 번 줌. 손작업 표현은 없음 |
| 6 | Auxiliary (보조) | divide → scape (꽃줄기 절단) | 사람 | by hand (손작업) | [C1] "from base portion folding Disconnected scape" | 밑동에서 꽃줄기를 꺾음. 기계번역 비문이고 손작업 표현은 없음 |
| 7 | Main (핵심) | extract → root (뿌리 수확) | 사람 | by hand (손작업) | [C1] "October, to the peaceful root of purple-flowered peucedanum is harvested between November, digs out its root" | 10–11월에 전호를 캐고 뿌리를 들어냄. 손작업 표현은 없음 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Auxiliary (보조) | position → 宁前胡种植地块 (전호 심을 땅 선정) | 사람 | 山坡桑树林 (산비탈 뽕나무밭) | [C1] "选择坡度在10°～40°，土壤为沙壤土或壤土的山坡桑树林为宁前胡种植地块" | 경사 10–40°, 사양토 또는 양토인 산비탈 뽕나무밭을 심을 땅으로 고름 |
| 2 | Auxiliary (보조) | condition → 土壤 (토양 경운) | 사람 | 翻地 (땅 갈기) | [C1] "10月至11月之间对桑树林进行翻地，将杂草和枯枝落叶翻入土中" | 10–11월에 뽕나무밭을 갈아 잡초와 마른 가지, 낙엽을 흙에 넣음 |
| 3 | Main (핵심) | import → 宁前胡种子 (전호 씨 뿌리기) | 사람 | 播种 (파종) | [C1] "12月至次年3月之间进行宁前胡播种" | 12월부터 이듬해 3월 사이에 전호를 뿌림 |
| 4 | Auxiliary (보조) | remove → 杂草 (잡초 제거) | 사람 | 中耕除草 (중경 제초) | [C1] "每年10月至11月之间松土及除草一次" | 해마다 10–11월에 흙을 풀고 김을 한 번 맴 |
| 5 | Auxiliary (보조) | supply → 追肥 (웃거름) | 사람 | 追肥 (웃거름) | [C1] "宁前胡生长期共追肥两次" | 전호 생육기에 웃거름을 모두 두 번 줌 |
| 6 | Auxiliary (보조) | condition → 水分 (수분 관리) | 사람 | 灌溉排水 (관개와 배수) | [C1] "干旱天气时进行浇水，雨季时清沟排涝" | 가물면 물을 주고, 장마에는 도랑을 쳐 물을 뺌 |
| 7 | Main (핵심) | divide → 花茎 (꽃줄기 절단) | 사람 | 折枝打顶 (가지 꺾기와 적심) | [C1] "对出苗早期的宁前胡进行打顶，保留基生叶，从基部折断花茎" | 싹이 난 이른 전호의 끝을 치고, 밑동잎은 남기며 꽃줄기를 밑동에서 꺾음 |
| 8 | Main (핵심) | extract → 宁前胡根部 (전호 뿌리 수확) | 사람 | 采收 (수확) | [C1] "10月至11月之间采收宁前胡，挖出其根部" | 10–11월에 전호를 거두고 뿌리를 캐냄 |

---

## CN109644706A

방법. 영어 제목 `slotting of tea tree educates implantation methods`, 중국어 제목 `一种茶树的插育种植方法`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Auxiliary (보조) | separate → kind branch (삽수 고르기) | 사람 | by hand (손작업) | [C1] "selecting sturdy stem, no disease and pests harm and flourishing tea tree" | 줄기가 굵고 병충해가 없으며 잎이 무성한 차나무를 고름. 손작업 표현은 없음 |
| 2 | Auxiliary (보조) | condition → kind branch (삽수 처리) | 사람 | long regulator (생장 조절제) | [C1] "impregnated in long regulator, thereafter, then it is fixed by being put into soil" | 생장 조절제에 담근 뒤 흙에 꽂아 고정함. `long regulator`는 기계번역 축약임 |
| 3 | Auxiliary (보조) | condition → place cultivated (재배지 정리) | 사람 | by hand (손작업) | [C1] "carries out digging for 8-10cm and buries grass as the place cultivated" | 8–10cm 갈아 풀을 묻고 재배지로 씀. 손작업 표현은 없음 |
| 4 | Auxiliary (보조) | supply → fertilizer (비료 공급) | 사람 | by hand (손작업) | [C1] "base fertilizer is made by the farmyard manure for applying 800-1000 kilograms" | 퇴비 800–1000kg을 밑거름으로 줌. 손작업 표현은 없음 |
| 5 | Main (핵심) | position → pretreatment kind branch (전처리 삽수 심기) | 사람 | by hand (손작업) | [C1] "insertion kind plant hole with soil again Lid, compacting, is watered" | 심는 구멍에 꽂고 흙을 덮고 다진 뒤 물을 줌. 손작업 표현은 없음 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Auxiliary (보조) | separate → 嫩枝 (어린 가지 고르기) | 사람 | by hand (손작업) | [C1] "选择色泽好、枝干直、叶片鲜绿的嫩枝作为种枝" | 빛깔이 좋고 줄기가 곧으며 잎이 선명한 어린 가지를 삽수로 고름. 원문은 `优选`인데 인용이 `选择`으로 바뀌었고, 손작업 표현은 없음 |
| 2 | Auxiliary (보조) | condition → 种枝 (삽수 처리) | 사람 | 植物生长调节剂 (식물 생장 조절제) | [C1] "放入浓度为100-200ppm的植物生长调节剂中浸泡10-20min" | 100–200ppm 식물 생장 조절제에 10–20분 담금 |
| 3 | Auxiliary (보조) | condition → 茶地 (차밭 정리) | 사람 | by hand (손작업) | [C1] "进行8-10cm的翻挖埋草，并打碎硬质土块" | 8–10cm 갈아 풀을 묻고 딱딱한 흙덩이를 부숨. 원문에 손작업 표현은 없음 |
| 4 | Auxiliary (보조) | distribute → 农家肥和复合肥 (퇴비와 복합비료 살포) | 사람 | by hand (손작업) | [C1] "每亩施用800-1000公斤的农家肥做底肥，再按每亩施用20-30公斤的复合肥" | 무당 퇴비 800–1000kg을 밑거름으로 주고, 복합비료 20–30kg을 더 줌. 원문에 손작업 표현은 없음 |
| 5 | Main (핵심) | position → 预处理种枝 (전처리 삽수 심기) | 사람 | by hand (손작업) | [C1] "将步骤S2中预处理种枝按每穴1株插入种植穴内" | 전처리한 삽수를 구멍마다 한 포기씩 꽂음. 원문에 손작업 표현은 없음 |

---

## CN111802202A

방법. 영어 제목 `squatting seedling method for outdoor cultivation of Chinese chives`, 중국어 제목 `一种韭菜露地栽培用蹲苗方法`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | divide → mixed leaves (잡엽 절단) | 발명 | squatting seedling device (쪼그려 기르기 장치) | [C1] "cutting off the mixed leaves around the hotbed chives seedling cluster by adopting a squatting seedling device" | 쪼그려 기르기 장치로 부추 포기 둘레의 잡잎을 자름 |
| 2 | Auxiliary (보조) | position → fertilizers (비료 배치) | 미기재 | by hand (손작업) | [C1] "uniformly spreading fertilizers with the thickness of 0.2-2 cm around each cluster of Chinese chive seedlings" | 포기마다 둘레에 비료를 0.2–2cm 두께로 고르게 뿌림. 손작업 표현은 없음 |
| 3 | Auxiliary (보조) | condition → soil (토양 다지기) | 미기재 | by hand (손작업) | [C1] "compacting the soil, covering straws at the root and reducing irrigation quantity" | 흙을 다지고 뿌리께에 짚을 덮고 물 주는 양을 줄임. 손작업 표현은 없음 |
| 4 | Auxiliary (보조) | remove → mixed roots (잡뿌리 제거) | 미기재 | by hand (손작업) | [C1] "secondary intertillage is carried out, soil is turned at a depth of 2-3 cm and the mixed roots of the Chinese chive seedlings are cut off" | 두 번째 김매기로 흙을 2–3cm 깊이로 갈아 잡뿌리를 자름. 손작업 표현은 없음 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | separate → 韭菜苗杂叶 (부추 잡엽 분리) | 발명 | 蹲苗装置 (쪼그려 기르기 장치) | [C1] "采用蹲苗装置切除韭菜苗簇周围杂叶" | 쪼그려 기르기 장치로 부추 포기 둘레의 잡잎을 잘라 냄 |
| 2 | Main (핵심) | shape → 土壤 (토양 다지기) | 발명 | 滚压轴 (전압 롤러) | [P0055] "利用滚压轴8压实" | 전압 롤러로 흙을 다짐. 독립항에는 없고 본문과 종속항에 있음 |
| 3 | Main (핵심) | divide → 韭菜苗杂根 (부추 잡뿌리 절단) | 발명 | 翻土 (흙 갈기) | [C1] "二次中耕，于远离韭菜苗根部1～2厘米处以2～3cm深度翻土，切断韭菜苗杂根" | 두 번째 김매기로 뿌리에서 1–2cm 떨어진 곳을 2–3cm 깊이로 갈아 잡뿌리를 자름 |
| 4 | Auxiliary (보조) | supply → 肥料 (비료 공급) | 사람 | by hand (손작업) | [C1] "每簇韭菜苗周围均匀撒施厚度为0.2～2cm厚度的肥料" | 포기마다 둘레에 비료를 0.2–2cm 두께로 고르게 뿌림. 원문에 손작업 표현은 없음 |
| 5 | Auxiliary (보조) | transport → 水 (물 공급) | 사람 | by hand (손작업) | [C1] "每日早晚轻浇水一次" | 날마다 아침저녁으로 물을 조금씩 한 번 줌. 원문에 손작업 표현은 없음 |
| 6 | Auxiliary (보조) | remove → 杂草 (잡초 제거) | 사람 | by hand (손작업) | [C1] "施肥，修整排灌沟渠，除草并整平" | 비료를 주고 물길을 고치고 김을 맨 뒤 땅을 평평하게 함. 원문에 손작업 표현은 없음 |

---

## CN110301315A

방법. 영어 제목 `selenium-enriched cultivation method of Pachyrhizua angulatus tissue-cultured seedling`, 중국어 제목 `一种粉葛组培苗的富硒栽培方法`.

### 영어 (기계번역 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | position → kudzu seedlings (칡 모종 정식) | 사람 | mound on the ridge surface (이랑 위 흙더미) | [C1] "Make a mound every 50cm on the ridge surface, and each pile is planted with 1 plant" | 이랑 위에 50cm마다 흙더미를 만들고 포기마다 한 주를 심음 |
| 2 | Auxiliary (보조) | guide → vines (덩굴 유인) | 사람 | poles (지주) | [C1] "erect the poles at a height of 1.5-2m, and stand 1 pole for each plant" | 1.5–2m 높이로 지주를 세우고 포기마다 한 대를 둠 |
| 3 | Auxiliary (보조) | divide → vines (덩굴 절단) | 사람 | by hand (손작업) | [C1] "2 thick vines will be reserved for each stalk as the main vine, and the rest will be cut off" | 포기마다 굵은 덩굴 두 개를 원줄기로 남기고 나머지는 자름. 손작업 표현은 없음 |
| 4 | Auxiliary (보조) | remove → topsoil (겉흙 제거) | 사람 | by hand (손작업) | [C1] "peel off the topsoil at the base of the plant to expose the kudzu head" | 포기 밑동 겉흙을 벗겨 칡 머리를 드러냄. 손작업 표현은 없음 |
| 5 | Main (핵심) | distribute → selenium fertilizer (셀렌 비료 살포) | 사람 | foliar spraying (잎면 살포) | [C1] "spray organic chelated selenium foliar fertilizer once, and use 1000 mL of organic chelated selenium" | 유기 킬레이트 셀렌 잎면 비료를 한 번 뿌림 |
| 6 | Main (핵심) | extract → roots (뿌리 수확) | 사람 | by hand (손작업) | [C1] "Harvest from the end of December to February of the following year" | 12월 말부터 이듬해 2월까지 거둠. 손작업 표현은 없음 |
| 7 | Auxiliary (보조) | measure → selenium content (셀렌 함량 측정) | 사람 | random sampling (무작위 추출) | [C1] "randomly sample from the preserved kudzu to detect the total selenium content" | 보관한 칡에서 무작위로 뽑아 총 셀렌 함량을 잼 |

### 중국어 (원문 입력)

| ID | 역할 (Role) | 기능 (Verb → Object) | 수행 주체 | 수단 (Means) | 원문 근거 (Evidence Quote) | 원문 근거 요약 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Main (핵심) | position → 粉葛组培苗 (갈분 조직배양 모종 정식) | 사람 | by hand (손작업) | [C1] "在垄面每间隔50cm做一个土堆，每堆定植1株粉葛组培苗" | 이랑 위에 50cm마다 흙더미를 만들고 더미마다 모종 한 주를 심음. 원문에 손작업 표현은 없음 |
| 2 | Auxiliary (보조) | remove → 杂草 (잡초 제거) | 사람 | 浅齿耙 (얕은 갈퀴) | [C1] "用浅齿耙中耕松土，中耕松土可结合除草进行" | 얕은 갈퀴로 흙을 풀고, 그 김에 김을 맬 수 있음 |
| 3 | Auxiliary (보조) | guide → 粉葛藤 (갈분 덩굴 유인) | 사람 | 杆 (지주) | [C1] "将粉葛藤引上杆，使藤蔓在四周均匀分布" | 덩굴을 지주에 올려 사방으로 고르게 퍼지게 함 |
| 4 | Auxiliary (보조) | divide → 藤蔓 (덩굴 절단) | 사람 | by hand (손작업) | [C1] "每蔸选留2枝粗壮藤蔓作主蔓，其余全部剪除" | 포기마다 굵은 덩굴 두 개를 원줄기로 남기고 나머지는 모두 잘라 냄. 원문에 손작업 표현은 없음 |
| 5 | Main (핵심) | separate → 葛根头 (갈근 머리 드러내기) | 사람 | by hand (손작업) | [C1] "扒开植株基部表土，露出葛根头，避免接触土壤" | 포기 밑동 겉흙을 헤쳐 갈근 머리를 드러내고 흙에 닿지 않게 함. 원문에 손작업 표현은 없음 |
| 6 | Main (핵심) | supply → 硒肥 (셀렌 비료 공급) | 사람 | by hand (손작업) | [C1] "喷施1次有机螯合硒叶面肥" | 유기 킬레이트 셀렌 잎면 비료를 한 번 뿌림. 원문은 살포를 말하는데 수단은 손작업으로 적음 |
| 7 | Main (핵심) | extract → 块根 (덩이뿌리 수확) | 사람 | by hand (손작업) | [C1] "以12月底到翌年2月采收" | 12월 말부터 이듬해 2월까지 거둠. 원문에 손작업 표현은 없음 |
| 8 | Auxiliary (보조) | measure → 全硒含量 (총 셀렌 함량 측정) | 사람 | by hand (손작업) | [C1] "随机抽样，检测粉葛的全硒含量" | 무작위로 뽑아 갈분의 총 셀렌 함량을 잼. 원문은 추출 검사를 말하는데 수단은 손작업으로 적음 |
