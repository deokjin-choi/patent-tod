# Blind human judgments — W3

Task: selective weeding between crop plants, sparing the crop.

- **direct**: inter-plant (포기 사이) weeds removed **and** adjacent crop spared (same mechanical/cultural action).
- **substitute**: same pair of outcomes by other principle (herbicide smear/spot spray, flame/plasma, hot water) with selectivity + sparing.
- **partial**: only one of the two W3 requirements (e.g. inter-row/furrow only with crop guides; crop leapfrog without intra-plant selection).
- **none**: lawn/road/broadcast/non-selective, irrigation, planting/soil-prep only, or non-crop climber control.
- **uncertain**: bare “weeding” without locus or sparing evidence.

Blind to C/Gemma labels. Pack text used first; fulltext under `05_data/agri/w1-w3-cpc/fulltext/` when needed.

## Relation counts (n=20)

| relation   | n |
|------------|--:|
| direct     | 6 |
| substitute | 3 |
| partial    | 4 |
| none       | 6 |
| uncertain  | 1 |

## Per-item notes

| id | gid | relation | brief |
|----|-----|----------|-------|
| S041 | CN105659951A | direct | Planting-width equal-interval impurity/weed uprooting; crop growth guaranteed. |
| S042 | CN110050528A | direct | Rice 株间 weeding + 避苗. |
| S043 | CN119837104B | none | UAV climber removal; not crop inter-plant weeding. |
| S044 | IT201800006719A1 | direct | On-row hoe opens at seedling. |
| S045 | KR102246831B1 | direct | Orchard mowing with tree avoidance. |
| S046 | KR20110083926A | direct | Hook hoe for weeds between crops without blade injury. |
| S047 | CN111742824A | none | Irrigation. |
| S048 | RU2582822C1 | none | Ridge seeder. |
| S049 | CN109168410A | direct | Remove weeds around cinnamon plant on schedule. |
| S050 | CN112243825A | none | Broadcast pre/post herbicides. |
| S051 | CN114831104A | substitute | Herbicide smear on grass; seedlings spared. |
| S052 | CN117562039A | substitute | Vision spot-spray weeds vs crops. |
| S053 | CN121926183A | substitute | Image-guided plasma/flame; avoid seedling damage. |
| S054 | KR20120066412A | partial | Flame between furrows + crop guides (줄/고랑, not 포기 사이). |
| S055 | US11324212B2 | partial | Hooded hot water between plant rows. |
| S056 | WO2025006467A2 | none | Broadcast mesotrione over soybeans. |
| S057 | CN107278411A | uncertain | Potato culture lists “weeding” only. |
| S058 | CN110149817A | partial | Paddy crawler weeding; rice leapfrog, no 株间 toolpath. |
| S059 | CN111247889A | none | Soil preparation machine. |
| S060 | CN114375626A | partial | Post-emergence cultivator weeding/ridging (inter-row style). |

## Borderline calls

- **S041**: translation is rough; treated equal-interval uprooting keyed to planting width + crop-growth guarantee as direct W3, not mere thinning theater.
- **S045**: orchard floor mowing is agricultural crop-sparing between trees, not road/lawn broadcast → direct (not none).
- **S049**: “weeds around the plant” is cultural 포기-주변 weeding with crop left → direct rather than bare-phrase uncertain.
- **S054 / S055 / S060**: crop sparing or inter-row weeding without 포기 사이 → partial, not substitute/direct.
- **S058**: leapfrog protects rice from turning; weeding mechanism is continuous crawler thorns → partial, not direct.
