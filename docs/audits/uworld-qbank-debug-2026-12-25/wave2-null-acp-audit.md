# Wave 2 — Null `answered_correctly_percent` Audit (2026-12-25)

- **Total affected records:** `648` across `18` collections
- **Filled from source page:** `0`
- **Unresolved (left `null`):** `648`

> **Why all 648 remain unresolved:** All 21 source PDFs under `data/uworld/Source_pdfs/` are 133–134-byte Git LFS pointers in this sandbox (`git-lfs`, `pdftoppm`, and `tesseract` are not installed; PyMuPDF must not be installed locally per `AGENTS.md`). Local `data/uworld/prepared/*/normalized.jsonl` files contain `0` readable `"answered correctly"` strings for these 648 IDs. Per wave-2 rules, **no value was inferred** from `selection_percent[correct_label]`.

## Counts by collection

| Collection | Null `answered_correctly_percent` |
|---|---:|
| Microbiology | 247 |
| Gastrointestinal & Nutrition | 55 |
| Cardiovascular System | 50 |
| Rheumatology, Orthopedics & Sports | 46 |
| Pulmonary & Critical Care | 36 |
| Renal, Urinary Systems & Electrolytes | 34 |
| Dermatology | 30 |
| Psychiatric, Behavioral & Substance Use Disorder | 30 |
| Endocrine, Diabetes & Metabolism | 29 |
| Ethics, Legal & Professional | 22 |
| Immunology | 20 |
| Biochemistry | 12 |
| Ear, Nose & Throat | 10 |
| Pathology (General Principles) | 10 |
| Pregnancy, Childbirth & Puerperium | 6 |
| General Pharmacology | 4 |
| Male Reproductive System | 4 |
| Female Reproductive System & Breast | 3 |

## Full affected ID list (648 records)

Machine-readable ledger with `reviewed_pages`, `source_pdf`, and `option_selection_percents`: `wave2-null-acp-audit.json`.

| ID | Collection | Status | Reviewed pages | Key |
|---|---|---|---|---|
| `uw2024_biochem_1074` | Biochemistry | verified | 127,128,129,130,131,132,133,134,135,136 | D |
| `uw2024_biochem_108893` | Biochemistry | verified | 362,363,364,365,366 | D |
| `uw2024_biochem_1435` | Biochemistry | verified | 664,665,666,667,668 | C |
| `uw2024_biochem_1436` | Biochemistry | verified | 511,512,513,514,515,516 | B |
| `uw2024_biochem_1472` | Biochemistry | verified | 291,292,293,294 | A |
| `uw2024_biochem_1483` | Biochemistry | verified | 685,686,687,688,689 | D |
| `uw2024_biochem_1484` | Biochemistry | verified | 64,65,66,67,68,69 | E |
| `uw2024_biochem_596` | Biochemistry | verified | 626,627,628,629,630,631,632 | D |
| `uw2024_biochem_701` | Biochemistry | verified | 266,267,268,269,270,271,272,273,274 | E |
| `uw2024_biochem_8385` | Biochemistry | verified | 85,86,87,88,89,90,91,92 | E |
| `uw2024_biochem_supp_11960` | Biochemistry | verified | 474,475,476,477,478,479,480,481 | D |
| `uw2024_biochem_supp_1434` | Biochemistry | verified | 441,442,443,444 | A |
| `UWORLD_1014` | Cardiovascular System | verified | 991,992,993,994 | A |
| `UWORLD_109204` | Cardiovascular System | verified | 896,897,898,899,900,901,902,903 | A |
| `UWORLD_1118` | Cardiovascular System | verified | 715,716,717,718 | B |
| `UWORLD_11636` | Cardiovascular System | verified | 2205,2206,2207,2208 | A |
| `UWORLD_1164` | Cardiovascular System | verified | 2007,2008,2009 | B |
| `UWORLD_11780` | Cardiovascular System | verified | 1982,1983,1984,1985 | B |
| `UWORLD_11797` | Cardiovascular System | verified | 148,149,150,151,152,153,154,155,156,157,158 | A |
| `UWORLD_11831` | Cardiovascular System | verified | 352,353,354,355,356,357,358,359,360 | A |
| `UWORLD_11833` | Cardiovascular System | verified | 175,176,177,178,179,180,181,182,183,184,185 | B |
| `UWORLD_11836` | Cardiovascular System | verified | 2000,2001,2002 | C |
| `UWORLD_13600` | Cardiovascular System | verified | 505,506,507,508,509 | C |
| `UWORLD_138` | Cardiovascular System | verified | 1713,1714,1715,1716,1717 | B |
| `UWORLD_148` | Cardiovascular System | verified | 756,757,758,759 | A |
| `UWORLD_14989` | Cardiovascular System | verified | 960,961,962,963,964 | A |
| `UWORLD_15197` | Cardiovascular System | verified | 1848,1849,1850,1851,1852,1853 | B |
| `UWORLD_15269` | Cardiovascular System | verified | 267,268,269,270,271 | B |
| `UWORLD_15868` | Cardiovascular System | verified | 449,450,451,452,453,454,455,456,457,458 | B |
| `UWORLD_15885` | Cardiovascular System | verified | 1729,1730,1731,1732,1733,1734,1735 | B |
| `UWORLD_1589` | Cardiovascular System | verified | 1927,1928,1929,1930 | B |
| `UWORLD_1782` | Cardiovascular System | verified | 2216,2217,2218,2219,2220 | B |
| `UWORLD_18639` | Cardiovascular System | verified | 1761,1762,1763,1764,1765 | B |
| `UWORLD_193` | Cardiovascular System | verified | 821,822,823,824,825,826,827 | A |
| `UWORLD_195` | Cardiovascular System | verified | 1278,1279,1280,1281,1282,1283 | A |
| `UWORLD_19539` | Cardiovascular System | verified | 1018,1019,1020,1021,1022,1023,1024,1025,1026 | A |
| `UWORLD_19605` | Cardiovascular System | verified | 1379,1380,1381,1382,1383,1384,1385 | B |
| `UWORLD_2009` | Cardiovascular System | verified | 2026,2027,2028,2029 | B |
| `UWORLD_203` | Cardiovascular System | verified | 2467,2468,2469,2470,2471,2472,2473,2474,2475,2476,2477 | D |
| `UWORLD_204` | Cardiovascular System | verified | 1954,1955,1956,1957,1958,1959 | B |
| `UWORLD_2070` | Cardiovascular System | verified | 574,575,576,577 | A |
| `UWORLD_2075` | Cardiovascular System | verified | 925,926 | B |
| `UWORLD_20966` | Cardiovascular System | verified | 2536,2537,2538,2539,2540,2541,2542 | B |
| `UWORLD_20986` | Cardiovascular System | verified | 1473,1474,1475,1476 | A |
| `UWORLD_2107` | Cardiovascular System | blocked | 743,744,745,746,747,748,749 | C |
| `UWORLD_2108` | Cardiovascular System | blocked | 2412,2413,2414,2415 | E |
| `UWORLD_228` | Cardiovascular System | verified | 2265,2266,2267,2268,2269 | C |
| `UWORLD_293` | Cardiovascular System | verified | 1867,1868,1869 | B |
| `UWORLD_296` | Cardiovascular System | verified | 1433,1434,1435,1436,1437,1438,1439,1440 | A |
| `UWORLD_36` | Cardiovascular System | verified | 302,303,304,305,306 | B |
| `UWORLD_43` | Cardiovascular System | verified | 2399,2400,2401 | A |
| `UWORLD_449` | Cardiovascular System | verified | 2529,2530,2531,2532,2533,2534,2535 | A |
| `UWORLD_451` | Cardiovascular System | verified | 2385,2386,2387,2388,2389,2390 | D |
| `UWORLD_689` | Cardiovascular System | verified | 62,63,64,65 | B |
| `UWORLD_75` | Cardiovascular System | verified | 2307,2308,2309,2310,2311,2312 | B |
| `UWORLD_7568` | Cardiovascular System | verified | 1965,1966,1967,1968,1969 | A |
| `UWORLD_7618` | Cardiovascular System | verified | 12,13,14 | B |
| `UWORLD_823` | Cardiovascular System | verified | 213,214,215,216,217,218 | D |
| `UWORLD_898` | Cardiovascular System | verified | 1622,1623,1624,1625,1626,1627 | A |
| `UWORLD_939` | Cardiovascular System | verified | 1977,1978,1979,1980,1981 | H |
| `UWORLD_945` | Cardiovascular System | verified | 1889,1890,1891,1892,1893,1894,1895,1896,1897 | C |
| `UWORLD_952` | Cardiovascular System | verified | 2194,2195,2196,2197,2198,2199 | A |
| `UWORLD_10168` | Dermatology | verified | 306,307,308,309,310,311,312,313,314,315,316,317,318,319,320 | E |
| `UWORLD_104` | Dermatology | verified | 279,280,281,282,283,284,285,286,287,288,289,290 | D |
| `UWORLD_1113` | Dermatology | verified | 561,562,563,564,565,566,567,568,569 | B |
| `UWORLD_11662` | Dermatology | verified | 430,431,432,433,434,435,436,437,438 | B |
| `UWORLD_11738` | Dermatology | verified | 912,913,914,915,916,917 | D |
| `UWORLD_11852` | Dermatology | verified | 321,322,323,324,325,326,327,328 | B |
| `UWORLD_1214` | Dermatology | verified | 439,440,441,442,443,444,445,446,447 | B |
| `UWORLD_14488` | Dermatology | verified | 877,878,879,880,881 | B |
| `UWORLD_15026` | Dermatology | verified | 615,616,617,618,619,620,621,622,623,624,625 | B |
| `UWORLD_15363` | Dermatology | verified | 448,449,450,451,452,453,454,455,456,457,458,459,460 | B |
| `UWORLD_15364` | Dermatology | verified | 178,179,180,181,182,183,184,185,186,187,188,189,190,191,192 | C |
| `UWORLD_15431` | Dermatology | verified | 744,745,746,747,748,749,750 | B |
| `UWORLD_15550` | Dermatology | verified | 494,495,496,497,498,499,500,501,502,503 | B |
| `UWORLD_16852` | Dermatology | verified | 220,221,222,223,224,225,226,227 | B |
| `UWORLD_16862` | Dermatology | verified | 147,148,149,150,151 | B |
| `UWORLD_16865` | Dermatology | verified | 421,422,423,424,425,426,427,428,429 | B |
| `UWORLD_17230` | Dermatology | verified | 871,872,873,874,875,876 | C |
| `UWORLD_1860` | Dermatology | verified | 91,92,93 | B |
| `UWORLD_18707` | Dermatology | verified | 577,578,579,580,581,582,583,584 | B |
| `UWORLD_1878` | Dermatology | verified | 291,292,293,294,295,296,297,298,299,300,301 | B |
| `UWORLD_18927` | Dermatology | verified | 636,637,638,639,640,641,642,643,644,645 | B |
| `UWORLD_1960` | Dermatology | verified | 209,210,211,212,213,214,215 | C |
| `UWORLD_2065` | Dermatology | verified | 860,861,862,863,864,865,866,867,868,869,870 | C |
| `UWORLD_21107` | Dermatology | verified | 63,64,65,66,67,68 | B |
| `UWORLD_21462` | Dermatology | verified | 69,70,71,72,73,74,75,76,77,78,79 | C |
| `UWORLD_22603` | Dermatology | verified | 751,752,753,754,755,756,757,758,759 | B |
| `UWORLD_588` | Dermatology | verified | 216,217,218,219 | B |
| `UWORLD_7707` | Dermatology | verified | 245,246,247,248,249 | B |
| `UWORLD_836` | Dermatology | verified | 119,120,121 | B |
| `UWORLD_936` | Dermatology | verified | 273,274,275,276,277,278 | B |
| `UWORLD_15028` | Ear, Nose & Throat | verified | 33,34,35,36,37,38,39,40 | D |
| `UWORLD_1633` | Ear, Nose & Throat | verified | 236,237,238,239,240,241,242 | D |
| `UWORLD_1740` | Ear, Nose & Throat | verified | 161,162,163,164,165,166,167,168 | B |
| `UWORLD_18598` | Ear, Nose & Throat | verified | 41,42,43,44,45,46 | C |
| `UWORLD_18627` | Ear, Nose & Throat | verified | 53,54,55,56 | B |
| `UWORLD_18650` | Ear, Nose & Throat | verified | 97,98,99,100 | B |
| `UWORLD_20706` | Ear, Nose & Throat | verified | 140,141,142,143,144 | B |
| `UWORLD_21127` | Ear, Nose & Throat | verified | 253,254,255,256,257,258,259,260,261 | D |
| `UWORLD_21438` | Ear, Nose & Throat | verified | 206,207,208,209,210,211,212,213 | B |
| `UWORLD_8589` | Ear, Nose & Throat | verified | 101,102,103,104 | B |
| `UWORLD_11040` | Endocrine, Diabetes & Metabolism | verified | 1192,1193,1194 | B |
| `UWORLD_1325` | Endocrine, Diabetes & Metabolism | verified | 711,712,713,714,715 | B |
| `UWORLD_1379` | Endocrine, Diabetes & Metabolism | verified | 967,968,969,970,971,972,973,974,975,976 | C |
| `UWORLD_14952` | Endocrine, Diabetes & Metabolism | verified | 911,912,913,914,915,916,917 | A |
| `UWORLD_15308` | Endocrine, Diabetes & Metabolism | verified | 540,541,542 | B |
| `UWORLD_1540` | Endocrine, Diabetes & Metabolism | verified | 568,569,570,571 | B |
| `UWORLD_19000` | Endocrine, Diabetes & Metabolism | verified | 6,7,8,9,10 | B |
| `UWORLD_19224` | Endocrine, Diabetes & Metabolism | verified | 123,124,125,126 | B |
| `UWORLD_19345` | Endocrine, Diabetes & Metabolism | verified | 726,727,728,729,730,731,732 | A |
| `UWORLD_19746` | Endocrine, Diabetes & Metabolism | verified | 1129,1130,1131,1132,1133 | B |
| `UWORLD_19752` | Endocrine, Diabetes & Metabolism | verified | 135,136,137,138,139,140 | B |
| `UWORLD_19756` | Endocrine, Diabetes & Metabolism | verified | 1006,1007,1008,1009,1010,1011 | A |
| `UWORLD_20449` | Endocrine, Diabetes & Metabolism | verified | 991,992,993,994 | A |
| `UWORLD_206` | Endocrine, Diabetes & Metabolism | verified | 158,159,160,161,162 | B |
| `UWORLD_2080` | Endocrine, Diabetes & Metabolism | verified | 141,142,143,144,145,146,147 | A |
| `UWORLD_210` | Endocrine, Diabetes & Metabolism | verified | 375,376,377,378,379,380,381,382 | A |
| `UWORLD_217` | Endocrine, Diabetes & Metabolism | verified | 801,802,803,804 | D |
| `UWORLD_454` | Endocrine, Diabetes & Metabolism | verified | 1171,1172,1173,1174,1175,1176,1177,1178 | C |
| `UWORLD_601` | Endocrine, Diabetes & Metabolism | verified | 451,452,453 | B |
| `UWORLD_622` | Endocrine, Diabetes & Metabolism | verified | 1029,1030,1031,1032,1033 | A |
| `UWORLD_656` | Endocrine, Diabetes & Metabolism | verified | 1125,1126,1127,1128 | B |
| `UWORLD_771` | Endocrine, Diabetes & Metabolism | verified | 23,24,25,26,27,28,29,30 | D |
| `UWORLD_782` | Endocrine, Diabetes & Metabolism | verified | 697,698,699,700,701 | A |
| `UWORLD_921` | Endocrine, Diabetes & Metabolism | verified | 54,55,56,57,58 | B |
| `UWORLD_922` | Endocrine, Diabetes & Metabolism | verified | 1101,1102,1103,1104 | B |
| `UWORLD_926` | Endocrine, Diabetes & Metabolism | verified | 716,717,718,719,720 | B |
| `UWORLD_934` | Endocrine, Diabetes & Metabolism | verified | 841,842,843,844,845,846 | A |
| `UWORLD_954` | Endocrine, Diabetes & Metabolism | verified | 676,677,678,679,680,681,682,683,684,685 | A |
| `UWORLD_985` | Endocrine, Diabetes & Metabolism | verified | 243,244,245,246,247 | C |
| `UWORLD_10398` | Ethics, Legal & Professional | verified | 56,57,58,59 | C |
| `UWORLD_10449` | Ethics, Legal & Professional | verified | 326,327,328 | B |
| `UWORLD_10468` | Ethics, Legal & Professional | verified | 451,452,453,454 | C |
| `UWORLD_10510` | Ethics, Legal & Professional | verified | 352,353,354,355 | C |
| `UWORLD_105279` | Ethics, Legal & Professional | verified | 256,257,258 | B |
| `UWORLD_10545` | Ethics, Legal & Professional | verified | 338,339,340,341,342 | B |
| `UWORLD_105567` | Ethics, Legal & Professional | verified | 333,334,335,336,337 | D |
| `UWORLD_106757` | Ethics, Legal & Professional | verified | 68,69,70,71 | B |
| `UWORLD_11535` | Ethics, Legal & Professional | verified | 275,276,277 | B |
| `UWORLD_11549` | Ethics, Legal & Professional | verified | 159,160,161,162 | A |
| `UWORLD_1235` | Ethics, Legal & Professional | verified | 316,317,318 | B |
| `UWORLD_14111` | Ethics, Legal & Professional | verified | 393,394,395 | B |
| `UWORLD_18798` | Ethics, Legal & Professional | verified | 100,101,102,103 | B |
| `UWORLD_19055` | Ethics, Legal & Professional | verified | 252,253,254,255 | B |
| `UWORLD_19387` | Ethics, Legal & Professional | verified | 238,239,240,241 | B |
| `UWORLD_19664` | Ethics, Legal & Professional | verified | 432,433,434,435 | B |
| `UWORLD_19842` | Ethics, Legal & Professional | verified | 223,224,225 | B |
| `UWORLD_21177` | Ethics, Legal & Professional | verified | 35,36,37,38 | B |
| `UWORLD_21423` | Ethics, Legal & Professional | verified | 171,172,173,174 | B |
| `UWORLD_21973` | Ethics, Legal & Professional | verified | 319,320,321 | B |
| `UWORLD_22308` | Ethics, Legal & Professional | verified | 151,152,153,154 | B |
| `UWORLD_7767` | Ethics, Legal & Professional | verified | 436,437,438 | B |
| `UWORLD_1015` | Female Reproductive System & Breast | verified | 469,470,471,472,473,474,475,476,477,478,479,480 | D |
| `UWORLD_1810` | Female Reproductive System & Breast | verified | 84,85,86,87,88,89,90 | C |
| `UWORLD_18714` | Female Reproductive System & Breast | verified | 298,299,300,301,302,303 | E |
| `UWORLD_1068` | Gastrointestinal & Nutrition | verified | 236,237,238,239 | A |
| `UWORLD_107582` | Gastrointestinal & Nutrition | verified | 99,100,101,102,103,104,105,106,107,108 | B |
| `UWORLD_108087` | Gastrointestinal & Nutrition | verified | 34,35,36,37 | A |
| `UWORLD_108285` | Gastrointestinal & Nutrition | verified | 67,68,69,70,71,72 | B |
| `UWORLD_11591` | Gastrointestinal & Nutrition | verified | 1577,1578,1579,1580,1581 | B |
| `UWORLD_11803` | Gastrointestinal & Nutrition | verified | 240,241,242,243,244,245 | B |
| `UWORLD_11817` | Gastrointestinal & Nutrition | verified | 1436,1437,1438,1439,1440 | B |
| `UWORLD_128` | Gastrointestinal & Nutrition | verified | 199,200,201,202,203,204 | A |
| `UWORLD_1290` | Gastrointestinal & Nutrition | verified | 1075,1076,1077,1078 | A |
| `UWORLD_1400` | Gastrointestinal & Nutrition | verified | 119,120,121,122,123,124 | C |
| `UWORLD_14880` | Gastrointestinal & Nutrition | verified | 1021,1022,1023,1024,1025 | B |
| `UWORLD_14890` | Gastrointestinal & Nutrition | verified | 313,314,315,316 | A |
| `UWORLD_14891` | Gastrointestinal & Nutrition | verified | 1838,1839,1840,1841,1842,1843,1844 | A |
| `UWORLD_14901` | Gastrointestinal & Nutrition | verified | 1284,1285,1286,1287,1288,1289,1290 | D |
| `UWORLD_14915` | Gastrointestinal & Nutrition | verified | 804,805,806,807 | B |
| `UWORLD_14939` | Gastrointestinal & Nutrition | verified | 1452,1453,1454,1455 | B |
| `UWORLD_1547` | Gastrointestinal & Nutrition | verified | 712,713,714,715,716,717 | B |
| `UWORLD_16175` | Gastrointestinal & Nutrition | verified | 1636,1637,1638,1639,1640 | B |
| `UWORLD_1662` | Gastrointestinal & Nutrition | verified | 796,797,798,799 | B |
| `UWORLD_1783` | Gastrointestinal & Nutrition | verified | 387,388,389,390,391,392,393 | A |
| `UWORLD_1838` | Gastrointestinal & Nutrition | verified | 1656,1657,1658,1659,1660,1661,1662,1663 | B |
| `UWORLD_18549` | Gastrointestinal & Nutrition | verified | 42,43,44,45,46 | A |
| `UWORLD_1927` | Gastrointestinal & Nutrition | verified | 1365,1366,1367,1368,1369,1370,1371,1372,1373 | B |
| `UWORLD_19295` | Gastrointestinal & Nutrition | verified | 1351,1352,1353,1354,1355,1356,1357,1358,1359,1360,1361,1362,1363,1364 | D |
| `UWORLD_19355` | Gastrointestinal & Nutrition | verified | 1334,1335,1336,1337,1338,1339,1340,1341 | B |
| `UWORLD_19701` | Gastrointestinal & Nutrition | verified | 1744,1745,1746,1747,1748,1749,1750,1751 | B |
| `UWORLD_19789` | Gastrointestinal & Nutrition | verified | 253,254,255,256 | A |
| `UWORLD_19981` | Gastrointestinal & Nutrition | verified | 554,555,556,557,558,559,560,561,562,563,564 | B |
| `UWORLD_20079` | Gastrointestinal & Nutrition | verified | 592,593,594,595,596,597 | B |
| `UWORLD_20080` | Gastrointestinal & Nutrition | verified | 808,809,810,811,812,813 | A |
| `UWORLD_2028` | Gastrointestinal & Nutrition | verified | 995,996,997,998,999 | A |
| `UWORLD_20428` | Gastrointestinal & Nutrition | verified | 1026,1027,1028,1029,1030,1031,1032,1033,1034 | A |
| `UWORLD_20693` | Gastrointestinal & Nutrition | verified | 205,206,207,208,209,210,211 | A |
| `UWORLD_21465` | Gastrointestinal & Nutrition | verified | 222,223,224,225,226,227 | A |
| `UWORLD_257` | Gastrointestinal & Nutrition | verified | 904,905,906,907 | B |
| `UWORLD_281` | Gastrointestinal & Nutrition | verified | 460,461,462 | A |
| `UWORLD_282` | Gastrointestinal & Nutrition | verified | 1153,1154,1155,1156,1157,1158 | B |
| `UWORLD_283` | Gastrointestinal & Nutrition | verified | 847,848,849,850 | C |
| `UWORLD_284` | Gastrointestinal & Nutrition | verified | 471,472,473,474,475,476,477 | B |
| `UWORLD_287` | Gastrointestinal & Nutrition | verified | 109,110,111,112,113,114,115,116,117,118 | B |
| `UWORLD_304` | Gastrointestinal & Nutrition | verified | 1770,1771,1772,1773 | B |
| `UWORLD_366` | Gastrointestinal & Nutrition | verified | 1378,1379,1380,1381,1382,1383,1384,1385 | B |
| `UWORLD_370` | Gastrointestinal & Nutrition | verified | 1093,1094,1095,1096,1097,1098 | A |
| `UWORLD_372` | Gastrointestinal & Nutrition | verified | 331,332,333 | D |
| `UWORLD_396` | Gastrointestinal & Nutrition | verified | 410,411,412,413,414 | A |
| `UWORLD_404` | Gastrointestinal & Nutrition | verified | 529,530,531,532,533 | B |
| `UWORLD_405` | Gastrointestinal & Nutrition | verified | 262,263,264,265,266,267,268,269,270,271,272,273 | C |
| `UWORLD_407` | Gastrointestinal & Nutrition | verified | 1706,1707,1708,1709,1710,1711,1712,1713,1714 | C |
| `UWORLD_412` | Gastrointestinal & Nutrition | verified | 1291,1292,1293,1294,1295 | B |
| `UWORLD_416` | Gastrointestinal & Nutrition | verified | 1227,1228,1229,1230,1231,1232,1233,1234 | B |
| `UWORLD_423` | Gastrointestinal & Nutrition | verified | 182,183,184,185 | E |
| `UWORLD_438` | Gastrointestinal & Nutrition | verified | 950,951,952,953,954,955 | A |
| `UWORLD_56` | Gastrointestinal & Nutrition | verified | 1516,1517,1518,1519,1520,1521,1522,1523 | B |
| `UWORLD_77` | Gastrointestinal & Nutrition | verified | 1697,1698,1699,1700,1701 | A |
| `UWORLD_8547` | Gastrointestinal & Nutrition | verified | 317,318,319,320,321,322,323 | A |
| `UWORLD_108666` | General Pharmacology | verified | 197,198,199,200 | C |
| `UWORLD_11740` | General Pharmacology | verified | 31,32,33,34,35 | D |
| `UWORLD_139` | General Pharmacology | verified | 1,2,3,4 | B |
| `UWORLD_18641` | General Pharmacology | verified | 5,6,7,8,9 | C |
| `UWORLD_106668` | Immunology | verified | 313,314,315,316,317,318,319,320 | A |
| `UWORLD_1132` | Immunology | verified | 200,201,202,203,204,205,206,207,208 | B |
| `UWORLD_1155` | Immunology | verified | 490,491,492 | B |
| `UWORLD_11677` | Immunology | verified | 352,353,354,355,356 | B |
| `UWORLD_11872` | Immunology | verified | 321,322,323,324,325 | B |
| `UWORLD_12047` | Immunology | verified | 468,469,470,471,472 | B |
| `UWORLD_12299` | Immunology | verified | 365,366,367,368,369,370 | A |
| `UWORLD_1441` | Immunology | verified | 142,143,144,145,146,147 | A |
| `UWORLD_1613` | Immunology | verified | 251,252,253 | B |
| `UWORLD_1614` | Immunology | verified | 294,295,296,297,298,299,300 | B |
| `UWORLD_17853` | Immunology | verified | 111,112,113,114,115,116 | B |
| `UWORLD_20747` | Immunology | verified | 95,96,97,98,99,100 | B |
| `UWORLD_20767` | Immunology | verified | 42,43,44,45,46,47,48,49 | B |
| `UWORLD_20781` | Immunology | verified | 187,188,189,190,191 | B |
| `UWORLD_21258` | Immunology | verified | 581,582,583,584,585,586,587,588,589,590,591,592 | A |
| `UWORLD_458` | Immunology | verified | 28,29,30,31,32,33,34,35,36 | D |
| `UWORLD_557` | Immunology | verified | 557,558,559,560,561 | A |
| `UWORLD_561` | Immunology | verified | 117,118,119,120 | A |
| `UWORLD_569` | Immunology | verified | 1,2,3,4 | B |
| `UWORLD_741` | Immunology | verified | 66,67,68,69,70 | B |
| `UWORLD_11762` | Male Reproductive System | verified | 268,269,270,271,272,273 | B |
| `UWORLD_343` | Male Reproductive System | verified | 59,60,61,62,63,64,65,66,67 | C |
| `UWORLD_580` | Male Reproductive System | verified | 49,50,51,52 | C |
| `UWORLD_839` | Male Reproductive System | verified | 183,184,185,186,187,188,189,190 | C |
| `UWORLD_1000` | Microbiology | verified | 527,528,529,530 | C |
| `UWORLD_1001` | Microbiology | verified | 418,419,420 | A |
| `UWORLD_1002` | Microbiology | verified | 1449,1450,1451,1452 | C |
| `UWORLD_1003` | Microbiology | verified | 109,110,111 | C |
| `UWORLD_1007` | Microbiology | verified | 1215,1216,1217,1218,1219,1220,1221,1222,1223,1224 | A |
| `UWORLD_1024` | Microbiology | verified | 520,521,522 | D |
| `UWORLD_1025` | Microbiology | verified | 776,777,778 | B |
| `UWORLD_1026` | Microbiology | verified | 594,595,596,597,598,599 | C |
| `UWORLD_10401` | Microbiology | verified | 940,941,942,943,944 | B |
| `UWORLD_1045` | Microbiology | verified | 320,321,322,323 | A |
| `UWORLD_105489` | Microbiology | verified | 1180,1181,1182,1183 | B |
| `UWORLD_105599` | Microbiology | verified | 668,669,670,671,672 | A |
| `UWORLD_105601` | Microbiology | verified | 1307,1308,1309,1310,1311 | E |
| `UWORLD_105676` | Microbiology | verified | 173,174,175,176,177,178 | A |
| `UWORLD_105693` | Microbiology | verified | 772,773,774,775 | A |
| `UWORLD_106389` | Microbiology | verified | 276,277,278 | D |
| `UWORLD_106465` | Microbiology | verified | 711,712,713,714 | D |
| `UWORLD_106575` | Microbiology | verified | 198,199,200,201,202 | C |
| `UWORLD_106713` | Microbiology | verified | 500,501,502,503,504,505 | C |
| `UWORLD_106795` | Microbiology | verified | 384,385,386,387,388 | E |
| `UWORLD_107` | Microbiology | verified | 112,113,114,115,116,117 | C |
| `UWORLD_107139` | Microbiology | verified | 1261,1262,1263,1264,1265,1266 | B |
| `UWORLD_107248` | Microbiology | verified | 491,492,493,494 | A |
| `UWORLD_107368` | Microbiology | verified | 421,422,423,424,425,426,427 | D |
| `UWORLD_107525` | Microbiology | verified | 475,476,477,478 | C |
| `UWORLD_107967` | Microbiology | verified | 329,330,331,332,333 | A |
| `UWORLD_109` | Microbiology | verified | 356,357,358,359,360,361 | B |
| `UWORLD_1091` | Microbiology | verified | 236,237,238,239,240 | A |
| `UWORLD_1092` | Microbiology | verified | 1233,1234,1235,1236 | D |
| `UWORLD_1093` | Microbiology | verified | 910,911,912,913,914 | D |
| `UWORLD_1094` | Microbiology | verified | 1326,1327,1328,1329,1330 | E |
| `UWORLD_1097` | Microbiology | verified | 875,876,877,878,879 | G |
| `UWORLD_1098` | Microbiology | verified | 104,105,106,107,108 | D |
| `UWORLD_1099` | Microbiology | verified | 52,53,54,55 | B |
| `UWORLD_1100` | Microbiology | verified | 118,119,120,121 | B |
| `UWORLD_1101` | Microbiology | verified | 972,973,974,975,976 | A |
| `UWORLD_1103` | Microbiology | verified | 1359,1360,1361,1362 | C |
| `UWORLD_1104` | Microbiology | verified | 681,682,683,684 | C |
| `UWORLD_112` | Microbiology | verified | 945,946,947,948 | D |
| `UWORLD_1135` | Microbiology | verified | 5,6,7,8 | C |
| `UWORLD_11377` | Microbiology | verified | 324,325,326,327,328 | A |
| `UWORLD_1138` | Microbiology | verified | 851,852,853,854,855 | C |
| `UWORLD_1139` | Microbiology | verified | 78,79,80,81,82 | E |
| `UWORLD_11395` | Microbiology | verified | 1115,1116,1117,1118 | C |
| `UWORLD_1140` | Microbiology | verified | 126,127,128,129,130 | A |
| `UWORLD_1141` | Microbiology | verified | 1544,1545,1546,1547,1548 | B |
| `UWORLD_1142` | Microbiology | verified | 1493,1494,1495,1496 | E |
| `UWORLD_11459` | Microbiology | verified | 1390,1391,1392,1393 | A |
| `UWORLD_1146` | Microbiology | verified | 645,646 | E |
| `UWORLD_11514` | Microbiology | verified | 1258,1259,1260 | B |
| `UWORLD_1154` | Microbiology | verified | 647,648,649,650,651,652,653 | A |
| `UWORLD_11590` | Microbiology | verified | 377,378,379,380 | A |
| `UWORLD_11596` | Microbiology | verified | 831,832,833,834 | B |
| `UWORLD_11604` | Microbiology | verified | 144,145,146,147,148,149 | D |
| `UWORLD_11626` | Microbiology | verified | 977,978,979,980 | E |
| `UWORLD_11633` | Microbiology | verified | 1077,1078,1079,1080,1081,1082,1083,1084,1085,1086 | D |
| `UWORLD_11637` | Microbiology | verified | 624,625,626,627,628,629,630 | A |
| `UWORLD_11650` | Microbiology | verified | 991,992,993,994 | E |
| `UWORLD_11670` | Microbiology | verified | 306,307,308,309,310,311 | B |
| `UWORLD_11709` | Microbiology | verified | 1462,1463,1464,1465 | A |
| `UWORLD_11729` | Microbiology | verified | 695,696,697 | E |
| `UWORLD_11812` | Microbiology | verified | 122,123,124,125 | B |
| `UWORLD_11859` | Microbiology | verified | 1176,1177,1178,1179 | B |
| `UWORLD_119` | Microbiology | verified | 856,857,858,859,860,861,862,863,864 | B |
| `UWORLD_11927` | Microbiology | verified | 744,745,746,747,748,749,750,751 | A |
| `UWORLD_1198` | Microbiology | verified | 432,433,434 | D |
| `UWORLD_1223` | Microbiology | verified | 580,581,582 | B |
| `UWORLD_1225` | Microbiology | verified | 1211,1212,1213,1214 | E |
| `UWORLD_1226` | Microbiology | verified | 352,353,354,355 | B |
| `UWORLD_1228` | Microbiology | verified | 1422,1423,1424,1425 | A |
| `UWORLD_12708` | Microbiology | verified | 1,2,3,4 | D |
| `UWORLD_1309` | Microbiology | verified | 756,757,758,759 | B |
| `UWORLD_1310` | Microbiology | verified | 1137,1138,1139,1140 | A |
| `UWORLD_1312` | Microbiology | verified | 203,204,205 | D |
| `UWORLD_1315` | Microbiology | verified | 301,302,303,304,305 | E |
| `UWORLD_1316` | Microbiology | verified | 1163,1164,1165,1166,1167 | E |
| `UWORLD_1374` | Microbiology | verified | 1000,1001,1002,1003,1004 | D |
| `UWORLD_1375` | Microbiology | verified | 41,42,43,44,45 | C |
| `UWORLD_1377` | Microbiology | verified | 58,59,60,61 | A |
| `UWORLD_1388` | Microbiology | verified | 479,480,481,482 | D |
| `UWORLD_1389` | Microbiology | verified | 1508,1509 | D |
| `UWORLD_1390` | Microbiology | verified | 1331,1332,1333,1334 | A |
| `UWORLD_1391` | Microbiology | verified | 1024,1025,1026,1027,1028 | A |
| `UWORLD_1393` | Microbiology | verified | 1267,1268,1269,1270,1271 | B |
| `UWORLD_1394` | Microbiology | verified | 1406,1407,1408,1409 | D |
| `UWORLD_1409` | Microbiology | verified | 1335,1336,1337,1338,1339,1340,1341,1342,1343,1344,1345,1346 | A |
| `UWORLD_1411` | Microbiology | verified | 136,137,138,139 | A |
| `UWORLD_1461` | Microbiology | verified | 14,15,16,17,18,19 | D |
| `UWORLD_1462` | Microbiology | verified | 46,47,48,49,50,51 | B |
| `UWORLD_1463` | Microbiology | verified | 949,950,951 | A |
| `UWORLD_1465` | Microbiology | verified | 654,655,656,657 | B |
| `UWORLD_1466` | Microbiology | verified | 168,169,170,171,172 | D |
| `UWORLD_1469` | Microbiology | verified | 206,207,208,209,210 | E |
| `UWORLD_1471` | Microbiology | verified | 312,313,314 | A |
| `UWORLD_1479` | Microbiology | verified | 131,132,133,134,135 | B |
| `UWORLD_1488` | Microbiology | verified | 231,232,233,234,235 | E |
| `UWORLD_14883` | Microbiology | verified | 963,964,965,966,967,968 | E |
| `UWORLD_14895` | Microbiology | verified | 389,390,391,392 | A |
| `UWORLD_14903` | Microbiology | verified | 1510,1511,1512,1513,1514 | E |
| `UWORLD_14916` | Microbiology | verified | 555,556,557,558,559,560,561,562 | D |
| `UWORLD_14921` | Microbiology | verified | 411,412,413,414 | D |
| `UWORLD_14923` | Microbiology | verified | 523,524,525,526 | B |
| `UWORLD_14934` | Microbiology | verified | 934,935,936,937,938,939 | C |
| `UWORLD_1497` | Microbiology | verified | 469,470,471,472,473,474 | A |
| `UWORLD_1498` | Microbiology | verified | 334,335,336,337 | E |
| `UWORLD_1499` | Microbiology | verified | 613,614,615,616,617,618 | C |
| `UWORLD_15027` | Microbiology | verified | 734,735,736,737 | A |
| `UWORLD_15034` | Microbiology | verified | 453,454,455,456 | F |
| `UWORLD_15057` | Microbiology | verified | 83,84,85,86,87,88 | A |
| `UWORLD_15066` | Microbiology | verified | 1111,1112,1113,1114 | E |
| `UWORLD_15067` | Microbiology | verified | 1040,1041,1042,1043,1044,1045,1046 | B |
| `UWORLD_15068` | Microbiology | verified | 1347,1348,1349,1350,1351,1352,1353,1354 | D |
| `UWORLD_15069` | Microbiology | verified | 1283,1284,1285,1286,1287 | A |
| `UWORLD_15075` | Microbiology | verified | 1444,1445,1446,1447,1448 | C |
| `UWORLD_15076` | Microbiology | verified | 1466,1467,1468,1469,1470,1471,1472,1473,1474,1475,1476 | E |
| `UWORLD_15077` | Microbiology | verified | 461,462,463,464,465,466,467 | C |
| `UWORLD_15107` | Microbiology | verified | 575,576,577,578,579 | D |
| `UWORLD_15169` | Microbiology | verified | 223,224,225,226,227,228,229,230 | E |
| `UWORLD_15177` | Microbiology | verified | 1229,1230,1231,1232 | D |
| `UWORLD_15203` | Microbiology | verified | 1010,1011,1012,1013,1014,1015,1016 | E |
| `UWORLD_15204` | Microbiology | verified | 1524,1525,1526,1527,1528,1529,1530,1531,1532,1533,1534,1535 | D |
| `UWORLD_15210` | Microbiology | verified | 1541,1542,1543 | C |
| `UWORLD_15215` | Microbiology | verified | 1034,1035,1036,1037,1038,1039 | A |
| `UWORLD_15230` | Microbiology | verified | 1312,1313,1314,1315,1316,1317 | E |
| `UWORLD_15243` | Microbiology | verified | 194,195,196,197 | D |
| `UWORLD_15325` | Microbiology | verified | 20,21,22,23,24,25,26,27,28 | B |
| `UWORLD_15347` | Microbiology | verified | 738,739 | A |
| `UWORLD_15362` | Microbiology | verified | 1149,1150,1151,1152,1153,1154,1155,1156,1157,1158,1159,1160,1161,1162 | D |
| `UWORLD_15400` | Microbiology | verified | 1276,1277,1278,1279 | E |
| `UWORLD_15407` | Microbiology | verified | 1401,1402,1403,1404,1405 | C |
| `UWORLD_15418` | Microbiology | verified | 765,766,767,768 | E |
| `UWORLD_15419` | Microbiology | verified | 1105,1106,1107,1108,1109,1110 | C |
| `UWORLD_15421` | Microbiology | verified | 1559,1560,1561,1562 | B |
| `UWORLD_15457` | Microbiology | verified | 984,985,986,987,988,989,990 | B |
| `UWORLD_15490` | Microbiology | verified | 802,803,804,805,806,807,808 | D |
| `UWORLD_15491` | Microbiology | verified | 1482,1483,1484,1485,1486 | A |
| `UWORLD_1550` | Microbiology | verified | 381,382,383 | A |
| `UWORLD_15509` | Microbiology | verified | 347,348,349,350,351 | B |
| `UWORLD_1551` | Microbiology | verified | 969,970,971 | A |
| `UWORLD_15518` | Microbiology | verified | 1246,1247,1248,1249,1250,1251,1252,1253 | D |
| `UWORLD_15543` | Microbiology | verified | 698,699,700,701,702 | C |
| `UWORLD_15549` | Microbiology | verified | 512,513,514,515,516,517,518,519 | D |
| `UWORLD_15565` | Microbiology | verified | 1453,1454,1455,1456,1457,1458,1459,1460,1461 | A |
| `UWORLD_15566` | Microbiology | verified | 703,704,705,706 | A |
| `UWORLD_15578` | Microbiology | verified | 315,316,317,318,319 | D |
| `UWORLD_15588` | Microbiology | verified | 1020,1021,1022,1023 | B |
| `UWORLD_1574` | Microbiology | verified | 932,933 | B |
| `UWORLD_1593` | Microbiology | verified | 403,404,405,406 | B |
| `UWORLD_1594` | Microbiology | verified | 563,564,565,566 | D |
| `UWORLD_1595` | Microbiology | verified | 1398,1399,1400 | B |
| `UWORLD_1596` | Microbiology | verified | 62,63,64,65,66 | E |
| `UWORLD_1642` | Microbiology | verified | 400,401,402 | A |
| `UWORLD_1644` | Microbiology | verified | 251,252,253,254 | B |
| `UWORLD_1645` | Microbiology | verified | 297,298,299,300 | C |
| `UWORLD_1647` | Microbiology | verified | 571,572,573,574 | C |
| `UWORLD_1648` | Microbiology | verified | 1410,1411,1412,1413,1414 | E |
| `UWORLD_1670` | Microbiology | verified | 1047,1048,1049,1050,1051,1052,1053,1054,1055 | B |
| `UWORLD_1672` | Microbiology | verified | 567,568,569,570 | D |
| `UWORLD_1674` | Microbiology | verified | 1520,1521,1522,1523 | C |
| `UWORLD_1676` | Microbiology | verified | 658,659,660,661,662,663,664,665,666,667 | D |
| `UWORLD_1678` | Microbiology | verified | 1145,1146,1147,1148 | D |
| `UWORLD_16855` | Microbiology | verified | 915,916,917,918,919,920,921,922,923,924 | B |
| `UWORLD_1722` | Microbiology | verified | 483,484,485,486 | B |
| `UWORLD_1774` | Microbiology | verified | 1172,1173,1174,1175 | C |
| `UWORLD_1779` | Microbiology | verified | 56,57 | B |
| `UWORLD_18489` | Microbiology | verified | 1318,1319,1320,1321,1322,1323,1324,1325 | E |
| `UWORLD_18521` | Microbiology | verified | 1241,1242,1243,1244,1245 | E |
| `UWORLD_18550` | Microbiology | verified | 241,242,243,244 | B |
| `UWORLD_18594` | Microbiology | verified | 605,606,607,608,609 | C |
| `UWORLD_18620` | Microbiology | verified | 673,674,675,676,677,678,679,680 | D |
| `UWORLD_18624` | Microbiology | verified | 1386,1387,1388,1389 | A |
| `UWORLD_18682` | Microbiology | verified | 407,408,409,410 | C |
| `UWORLD_18779` | Microbiology | verified | 428,429,430,431 | A |
| `UWORLD_1908` | Microbiology | verified | 435,436,437,438,439,440,441,442,443,444 | B |
| `UWORLD_1912` | Microbiology | verified | 67,68,69,70 | D |
| `UWORLD_19196` | Microbiology | verified | 1005,1006,1007,1008,1009 | D |
| `UWORLD_19381` | Microbiology | verified | 1272,1273,1274,1275 | B |
| `UWORLD_19422` | Microbiology | verified | 1363,1364,1365,1366,1367,1368,1369,1370,1371,1372 | E |
| `UWORLD_1949` | Microbiology | verified | 182,183,184,185,186,187,188 | E |
| `UWORLD_1952` | Microbiology | verified | 1208,1209,1210 | A |
| `UWORLD_1959` | Microbiology | verified | 603,604 | C |
| `UWORLD_20014` | Microbiology | verified | 544,545,546,547,548,549 | B |
| `UWORLD_2019` | Microbiology | verified | 1184,1185,1186,1187,1188,1189,1190 | D |
| `UWORLD_20205` | Microbiology | verified | 1119,1120,1121,1122,1123,1124,1125,1126,1127,1128 | C |
| `UWORLD_20207` | Microbiology | verified | 369,370,371,372,373,374,375,376 | D |
| `UWORLD_2082` | Microbiology | verified | 290,291,292,293 | E |
| `UWORLD_2083` | Microbiology | verified | 294,295,296 | A |
| `UWORLD_21018` | Microbiology | verified | 610,611,612 | D |
| `UWORLD_2110` | Microbiology | verified | 506,507,508 | E |
| `UWORLD_2111` | Microbiology | verified | 509,510,511 | B |
| `UWORLD_22124` | Microbiology | verified | 865,866,867,868,869,870,871,872,873,874 | A |
| `UWORLD_22143` | Microbiology | verified | 813,814,815,816,817 | D |
| `UWORLD_22577` | Microbiology | verified | 487,488,489,490 | B |
| `UWORLD_271` | Microbiology | verified | 531,532,533,534 | E |
| `UWORLD_273` | Microbiology | verified | 1237,1238,1239,1240 | A |
| `UWORLD_274` | Microbiology | verified | 960,961,962 | D |
| `UWORLD_275` | Microbiology | verified | 907,908,909 | E |
| `UWORLD_276` | Microbiology | verified | 1017,1018,1019 | E |
| `UWORLD_277` | Microbiology | verified | 1302,1303,1304,1305,1306 | B |
| `UWORLD_373` | Microbiology | verified | 835,836,837 | A |
| `UWORLD_376` | Microbiology | verified | 99,100,101,102,103 | D |
| `UWORLD_377` | Microbiology | verified | 179,180,181 | A |
| `UWORLD_378` | Microbiology | verified | 1515,1516,1517,1518 | C |
| `UWORLD_380` | Microbiology | verified | 1377,1378,1379,1380,1381,1382,1383,1384,1385 | E |
| `UWORLD_390` | Microbiology | verified | 769,770,771 | A |
| `UWORLD_46` | Microbiology | verified | 715,716,717,718 | B |
| `UWORLD_472` | Microbiology | verified | 259,260,261,262 | E |
| `UWORLD_483` | Microbiology | verified | 156,157,158,159,160 | E |
| `UWORLD_560` | Microbiology | verified | 956,957,958,959 | A |
| `UWORLD_60` | Microbiology | verified | 981,982,983 | C |
| `UWORLD_61` | Microbiology | verified | 539,540,541,542,543 | A |
| `UWORLD_642` | Microbiology | verified | 1254,1255,1256,1257 | E |
| `UWORLD_643` | Microbiology | verified | 1100,1101,1102,1103,1104 | F |
| `UWORLD_644` | Microbiology | verified | 1141,1142,1143,1144 | C |
| `UWORLD_6547` | Microbiology | verified | 1288,1289,1290,1291,1292,1293,1294,1295,1296 | B |
| `UWORLD_6731` | Microbiology | verified | 150,151,152,153,154,155 | A |
| `UWORLD_677` | Microbiology | verified | 95,96,97,98 | B |
| `UWORLD_678` | Microbiology | verified | 9,10,11 | C |
| `UWORLD_6781` | Microbiology | verified | 1194,1195,1196,1197 | C |
| `UWORLD_679` | Microbiology | verified | 140,141,142,143 | D |
| `UWORLD_722` | Microbiology | verified | 685,686,687,688,689,690 | D |
| `UWORLD_7229` | Microbiology | verified | 590,591,592,593 | C |
| `UWORLD_723` | Microbiology | verified | 1554,1555,1556,1557,1558 | D |
| `UWORLD_724` | Microbiology | verified | 719,720,721,722,723,724,725 | B |
| `UWORLD_726` | Microbiology | verified | 760,761,762,763,764 | D |
| `UWORLD_728` | Microbiology | verified | 952,953,954,955 | F |
| `UWORLD_736` | Microbiology | verified | 35,36,37,38,39,40 | A |
| `UWORLD_7581` | Microbiology | verified | 1168,1169,1170,1171 | C |
| `UWORLD_760` | Microbiology | verified | 342,343,344,345,346 | C |
| `UWORLD_7650` | Microbiology | verified | 1355,1356,1357,1358 | E |
| `UWORLD_819` | Microbiology | verified | 1061,1062,1063,1064,1065,1066,1067 | B |
| `UWORLD_8282` | Microbiology | verified | 752,753,754,755 | A |
| `UWORLD_8371` | Microbiology | verified | 1394,1395,1396,1397 | D |
| `UWORLD_8533` | Microbiology | verified | 1549,1550,1551,1552,1553 | E |
| `UWORLD_8538` | Microbiology | verified | 740,741,742,743 | A |
| `UWORLD_8541` | Microbiology | verified | 1477,1478,1479,1480,1481 | F |
| `UWORLD_8565` | Microbiology | verified | 1436,1437,1438,1439,1440,1441,1442,1443 | E |
| `UWORLD_8593` | Microbiology | verified | 707,708,709,710 | C |
| `UWORLD_8857` | Microbiology | verified | 1426,1427,1428,1429,1430,1431 | E |
| `UWORLD_953` | Microbiology | verified | 1095,1096,1097,1098,1099 | E |
| `UWORLD_959` | Microbiology | verified | 279,280,281,282,283 | B |
| `UWORLD_963` | Microbiology | verified | 1280,1281,1282 | E |
| `UWORLD_968` | Microbiology | verified | 338,339,340,341 | D |
| `UWORLD_972` | Microbiology | verified | 640,641,642,643 | A |
| `UWORLD_974` | Microbiology | verified | 1225,1226,1227,1228 | E |
| `UWORLD_976` | Microbiology | verified | 1029,1030,1031,1032,1033 | E |
| `UWORLD_977` | Microbiology | verified | 691,692,693,694 | B |
| `UWORLD_105779` | Pathology (General Principles) | verified | 231,232,233,234,235 | A |
| `UWORLD_1160` | Pathology (General Principles) | verified | 159,160,161,162,163,164,165,166,167 | B |
| `UWORLD_11674` | Pathology (General Principles) | verified | 12,13,14,15,16 | E |
| `UWORLD_1611` | Pathology (General Principles) | verified | 168,169,170,171,172,173 | C |
| `UWORLD_1660` | Pathology (General Principles) | verified | 52,53,54,55,56,57 | B |
| `UWORLD_18628` | Pathology (General Principles) | verified | 60,61,62,63,64,65,66 | B |
| `UWORLD_20932` | Pathology (General Principles) | blocked | 2,3,4,5,6,7,8 | D |
| `UWORLD_22637` | Pathology (General Principles) | verified | 216,217,218,219,220,221 | B |
| `UWORLD_313` | Pathology (General Principles) | verified | 123,124 | D |
| `UWORLD_420` | Pathology (General Principles) | verified | 143,144,145,146,147 | E |
| `UWORLD_1464` | Pregnancy, Childbirth & Puerperium | verified | 110,111,112,113,114,115 | B |
| `UWORLD_1688` | Pregnancy, Childbirth & Puerperium | verified | 116,117,118,119,120 | B |
| `UWORLD_19902` | Pregnancy, Childbirth & Puerperium | verified | 161,162,163,164,165,166 | B |
| `UWORLD_334` | Pregnancy, Childbirth & Puerperium | verified | 1,2,3,4,5,6,7,8,9 | B |
| `UWORLD_583` | Pregnancy, Childbirth & Puerperium | verified | 44,45,46,47 | D |
| `UWORLD_791` | Pregnancy, Childbirth & Puerperium | verified | 320,321,322,323,324,325,326,327,328 | B |
| `UWORLD_107784` | Psychiatric, Behavioral & Substance Use Disorder | verified | 717,718,719,720 | D |
| `UWORLD_11732` | Psychiatric, Behavioral & Substance Use Disorder | verified | 365,366,367,368 | B |
| `UWORLD_11809` | Psychiatric, Behavioral & Substance Use Disorder | verified | 578,579,580 | B |
| `UWORLD_11824` | Psychiatric, Behavioral & Substance Use Disorder | verified | 754,755,756,757 | C |
| `UWORLD_11829` | Psychiatric, Behavioral & Substance Use Disorder | verified | 232,233,234,235 | B |
| `UWORLD_11866` | Psychiatric, Behavioral & Substance Use Disorder | verified | 691,692,693,694 | B |
| `UWORLD_1289` | Psychiatric, Behavioral & Substance Use Disorder | verified | 734,735,736 | B |
| `UWORLD_1353` | Psychiatric, Behavioral & Substance Use Disorder | verified | 248,249,250,251,252,253 | G |
| `UWORLD_13994` | Psychiatric, Behavioral & Substance Use Disorder | verified | 29,30,31,32,33,34 | B |
| `UWORLD_1433` | Psychiatric, Behavioral & Substance Use Disorder | verified | 426,427,428,429,430 | B |
| `UWORLD_15254` | Psychiatric, Behavioral & Substance Use Disorder | verified | 585,586,587,588 | B |
| `UWORLD_15284` | Psychiatric, Behavioral & Substance Use Disorder | verified | 622,623,624,625 | E |
| `UWORLD_15348` | Psychiatric, Behavioral & Substance Use Disorder | verified | 84,85,86 | B |
| `UWORLD_15385` | Psychiatric, Behavioral & Substance Use Disorder | verified | 648,649,650 | B |
| `UWORLD_15388` | Psychiatric, Behavioral & Substance Use Disorder | verified | 695,696,697,698 | B |
| `UWORLD_15488` | Psychiatric, Behavioral & Substance Use Disorder | verified | 141,142,143 | C |
| `UWORLD_15499` | Psychiatric, Behavioral & Substance Use Disorder | verified | 745,746,747,748 | B |
| `UWORLD_15609` | Psychiatric, Behavioral & Substance Use Disorder | verified | 360,361,362,363,364 | B |
| `UWORLD_15613` | Psychiatric, Behavioral & Substance Use Disorder | verified | 299,300,301,302 | D |
| `UWORLD_15701` | Psychiatric, Behavioral & Substance Use Disorder | verified | 589,590,591,592 | B |
| `UWORLD_15738` | Psychiatric, Behavioral & Substance Use Disorder | verified | 292,293,294 | B |
| `UWORLD_1781` | Psychiatric, Behavioral & Substance Use Disorder | verified | 283,284,285,286,287 | B |
| `UWORLD_20300` | Psychiatric, Behavioral & Substance Use Disorder | verified | 505,506,507,508,509,510 | B |
| `UWORLD_2046` | Psychiatric, Behavioral & Substance Use Disorder | verified | 468,469,470,471 | A |
| `UWORLD_20474` | Psychiatric, Behavioral & Substance Use Disorder | verified | 20,21,22,23 | B |
| `UWORLD_2048` | Psychiatric, Behavioral & Substance Use Disorder | verified | 166,167,168,169 | B |
| `UWORLD_2051` | Psychiatric, Behavioral & Substance Use Disorder | verified | 65,66,67,68 | C |
| `UWORLD_21433` | Psychiatric, Behavioral & Substance Use Disorder | verified | 356,357,358,359 | B |
| `UWORLD_510` | Psychiatric, Behavioral & Substance Use Disorder | verified | 244,245,246,247 | B |
| `UWORLD_572` | Psychiatric, Behavioral & Substance Use Disorder | verified | 39,40,41,42,43 | B |
| `UWORLD_103` | Pulmonary & Critical Care | verified | 877,878,879,880,881,882 | B |
| `UWORLD_11845` | Pulmonary & Critical Care | verified | 27,28,29,30 | A |
| `UWORLD_1218` | Pulmonary & Critical Care | verified | 110,111,112,113,114,115 | B |
| `UWORLD_1222` | Pulmonary & Critical Care | verified | 134,135,136,137,138,139,140,141 | A |
| `UWORLD_1414` | Pulmonary & Critical Care | verified | 241,242,243,244,245 | B |
| `UWORLD_14926` | Pulmonary & Critical Care | verified | 326,327,328 | A |
| `UWORLD_1514` | Pulmonary & Critical Care | verified | 759,760,761,762,763 | A |
| `UWORLD_15155` | Pulmonary & Critical Care | verified | 822,823,824,825,826 | A |
| `UWORLD_1535` | Pulmonary & Critical Care | verified | 1427,1428,1429,1430,1431,1432 | D |
| `UWORLD_15429` | Pulmonary & Critical Care | verified | 1147,1148,1149,1150,1151,1152,1153 | B |
| `UWORLD_15611` | Pulmonary & Critical Care | verified | 1653,1654,1655,1656,1657 | B |
| `UWORLD_169` | Pulmonary & Critical Care | verified | 151,152,153,154 | B |
| `UWORLD_19287` | Pulmonary & Critical Care | verified | 970,971,972,973,974,975 | A |
| `UWORLD_19341` | Pulmonary & Critical Care | verified | 1244,1245,1246,1247,1248,1249,1250 | B |
| `UWORLD_19617` | Pulmonary & Critical Care | verified | 1637,1638,1639,1640,1641,1642,1643,1644,1645,1646 | C |
| `UWORLD_19625` | Pulmonary & Critical Care | verified | 178,179,180,181,182 | A |
| `UWORLD_19635` | Pulmonary & Critical Care | verified | 612,613,614,615,616,617,618,619,620 | A |
| `UWORLD_2101` | Pulmonary & Critical Care | verified | 844,845,846,847,848,849,850 | A |
| `UWORLD_21505` | Pulmonary & Critical Care | verified | 1233,1234,1235,1236,1237,1238,1239 | B |
| `UWORLD_266` | Pulmonary & Critical Care | verified | 867,868,869,870,871,872,873,874,875,876 | B |
| `UWORLD_269` | Pulmonary & Critical Care | verified | 252,253,254,255 | A |
| `UWORLD_476` | Pulmonary & Critical Care | verified | 985,986,987,988 | A |
| `UWORLD_523` | Pulmonary & Critical Care | verified | 1614,1615,1616,1617,1618,1619 | B |
| `UWORLD_524` | Pulmonary & Critical Care | verified | 556,557,558 | B |
| `UWORLD_528` | Pulmonary & Critical Care | verified | 741,742,743,744,745 | A |
| `UWORLD_529` | Pulmonary & Critical Care | verified | 1284,1285,1286,1287,1288,1289,1290,1291 | D |
| `UWORLD_532` | Pulmonary & Critical Care | verified | 1507,1508,1509,1510,1511,1512 | B |
| `UWORLD_554` | Pulmonary & Critical Care | verified | 1166,1167,1168,1169,1170,1171 | A |
| `UWORLD_564` | Pulmonary & Critical Care | verified | 468,469,470,471,472,473,474,475,476,477 | A |
| `UWORLD_653` | Pulmonary & Critical Care | verified | 48,49,50,51,52,53,54,55,56,57,58,59,60,61 | D |
| `UWORLD_665` | Pulmonary & Critical Care | verified | 573,574,575,576 | B |
| `UWORLD_798` | Pulmonary & Critical Care | verified | 1177,1178,1179,1180,1181,1182 | F |
| `UWORLD_806` | Pulmonary & Critical Care | verified | 15,16,17 | B |
| `UWORLD_903` | Pulmonary & Critical Care | verified | 1076,1077,1078,1079,1080,1081 | A |
| `UWORLD_964` | Pulmonary & Critical Care | verified | 1162,1163,1164,1165 | A |
| `UWORLD_984` | Pulmonary & Critical Care | verified | 1258,1259,1260,1261,1262,1263 | B |
| `UWORLD_106039` | Renal, Urinary Systems & Electrolytes | verified | 1434,1435,1436,1437,1438,1439,1440,1441 | A |
| `UWORLD_12081` | Renal, Urinary Systems & Electrolytes | verified | 240,241,242,243,244,245 | B |
| `UWORLD_15193` | Renal, Urinary Systems & Electrolytes | verified | 609,610,611,612,613,614 | D |
| `UWORLD_15259` | Renal, Urinary Systems & Electrolytes | verified | 17,18,19,20,21,22,23,24,25 | C |
| `UWORLD_15270` | Renal, Urinary Systems & Electrolytes | verified | 526,527,528,529,530,531,532 | G |
| `UWORLD_15280` | Renal, Urinary Systems & Electrolytes | verified | 466,467,468,469,470,471 | B |
| `UWORLD_1533` | Renal, Urinary Systems & Electrolytes | verified | 748,749,750,751,752,753,754,755,756 | B |
| `UWORLD_15353` | Renal, Urinary Systems & Electrolytes | verified | 358,359,360,361,362 | B |
| `UWORLD_16598` | Renal, Urinary Systems & Electrolytes | verified | 742,743,744,745,746,747 | E |
| `UWORLD_17307` | Renal, Urinary Systems & Electrolytes | verified | 730,731,732,733,734,735 | B |
| `UWORLD_1736` | Renal, Urinary Systems & Electrolytes | verified | 522,523,524,525 | B |
| `UWORLD_1804` | Renal, Urinary Systems & Electrolytes | verified | 921,922,923,924,925 | C |
| `UWORLD_18861` | Renal, Urinary Systems & Electrolytes | verified | 589,590,591,592 | B |
| `UWORLD_2011` | Renal, Urinary Systems & Electrolytes | verified | 75,76,77,78,79,80,81,82,83,84,85,86,87,88,89 | B |
| `UWORLD_20178` | Renal, Urinary Systems & Electrolytes | verified | 45,46,47,48,49,50 | C |
| `UWORLD_20243` | Renal, Urinary Systems & Electrolytes | verified | 703,704,705,706,707,708,709 | B |
| `UWORLD_2131` | Renal, Urinary Systems & Electrolytes | verified | 581,582,583,584 | B |
| `UWORLD_22081` | Renal, Urinary Systems & Electrolytes | verified | 765,766,767,768,769,770,771 | C |
| `UWORLD_229` | Renal, Urinary Systems & Electrolytes | verified | 1428,1429,1430 | B |
| `UWORLD_27` | Renal, Urinary Systems & Electrolytes | verified | 301,302,303,304,305,306,307,308,309,310 | E |
| `UWORLD_336` | Renal, Urinary Systems & Electrolytes | verified | 502,503,504,505,506,507 | B |
| `UWORLD_383` | Renal, Urinary Systems & Electrolytes | verified | 828,829,830,831,832 | B |
| `UWORLD_385` | Renal, Urinary Systems & Electrolytes | verified | 1187,1188,1189,1190,1191,1192,1193 | B |
| `UWORLD_455` | Renal, Urinary Systems & Electrolytes | verified | 1398,1399,1400,1401,1402,1403 | B |
| `UWORLD_567` | Renal, Urinary Systems & Electrolytes | verified | 6,7,8,9,10,11 | D |
| `UWORLD_7227` | Renal, Urinary Systems & Electrolytes | verified | 500,501 | B |
| `UWORLD_7242` | Renal, Urinary Systems & Electrolytes | verified | 677,678,679,680,681,682,683,684,685,686 | C |
| `UWORLD_7243` | Renal, Urinary Systems & Electrolytes | blocked | 687,688,689,690,691,692,693,694,695,696,697,698 | C |
| `UWORLD_7571` | Renal, Urinary Systems & Electrolytes | verified | 378,379,380,381,382,383,384,385 | B |
| `UWORLD_7628` | Renal, Urinary Systems & Electrolytes | verified | 1227,1228,1229,1230,1231,1232,1233,1234,1235,1236 | B |
| `UWORLD_818` | Renal, Urinary Systems & Electrolytes | verified | 136,137,138,139,140,141,142,143,144,145,146 | D |
| `UWORLD_837` | Renal, Urinary Systems & Electrolytes | verified | 472,473,474,475,476,477,478,479 | B |
| `UWORLD_886` | Renal, Urinary Systems & Electrolytes | verified | 57,58,59,60,61 | B |
| `UWORLD_905` | Renal, Urinary Systems & Electrolytes | verified | 1257,1258,1259,1260,1261,1262,1263,1264,1265,1266,1267 | D |
| `UWORLD_108033` | Rheumatology, Orthopedics & Sports | verified | 272,273,274,275,276,277 | B |
| `UWORLD_11770` | Rheumatology, Orthopedics & Sports | verified | 85,86,87,88,89,90 | D |
| `UWORLD_11776` | Rheumatology, Orthopedics & Sports | verified | 815,816,817,818,819,820,821,822 | B |
| `UWORLD_11798` | Rheumatology, Orthopedics & Sports | verified | 957,958,959,960,961,962,963,964 | A |
| `UWORLD_11801` | Rheumatology, Orthopedics & Sports | verified | 506,507,508,509,510,511,512,513,514,515,516,517 | F |
| `UWORLD_11821` | Rheumatology, Orthopedics & Sports | verified | 124,125,126,127,128,129 | A |
| `UWORLD_1253` | Rheumatology, Orthopedics & Sports | verified | 97,98,99,100,101,102 | A |
| `UWORLD_14805` | Rheumatology, Orthopedics & Sports | verified | 858,859,860,861 | A |
| `UWORLD_14930` | Rheumatology, Orthopedics & Sports | verified | 767,768,769,770 | B |
| `UWORLD_15563` | Rheumatology, Orthopedics & Sports | verified | 738,739,740,741,742,743,744,745,746 | B |
| `UWORLD_15597` | Rheumatology, Orthopedics & Sports | verified | 778,779,780,781,782,783,784,785,786,787 | B |
| `UWORLD_15660` | Rheumatology, Orthopedics & Sports | verified | 425,426,427,428,429,430,431,432,433,434,435 | B |
| `UWORLD_15663` | Rheumatology, Orthopedics & Sports | verified | 383,384,385,386,387,388,389,390 | B |
| `UWORLD_15696` | Rheumatology, Orthopedics & Sports | verified | 911,912,913,914,915 | B |
| `UWORLD_16595` | Rheumatology, Orthopedics & Sports | verified | 497,498,499,500,501,502,503,504,505 | C |
| `UWORLD_16922` | Rheumatology, Orthopedics & Sports | verified | 526,527,528,529,530,531,532,533,534 | B |
| `UWORLD_1733` | Rheumatology, Orthopedics & Sports | verified | 362,363,364,365,366,367 | A |
| `UWORLD_1773` | Rheumatology, Orthopedics & Sports | verified | 39,40,41,42,43,44,45,46,47 | B |
| `UWORLD_1795` | Rheumatology, Orthopedics & Sports | verified | 1094,1095,1096,1097,1098 | E |
| `UWORLD_1835` | Rheumatology, Orthopedics & Sports | verified | 807,808,809 | B |
| `UWORLD_18661` | Rheumatology, Orthopedics & Sports | verified | 568,569,570,571,572,573,574,575,576 | B |
| `UWORLD_18765` | Rheumatology, Orthopedics & Sports | verified | 827,828,829,830,831,832,833,834,835,836,837,838 | B |
| `UWORLD_1897` | Rheumatology, Orthopedics & Sports | verified | 130,131,132,133,134 | B |
| `UWORLD_1924` | Rheumatology, Orthopedics & Sports | verified | 391,392,393,394,395,396,397,398,399 | B |
| `UWORLD_19565` | Rheumatology, Orthopedics & Sports | verified | 563,564,565,566,567 | B |
| `UWORLD_1969` | Rheumatology, Orthopedics & Sports | verified | 948,949,950,951,952,953,954,955,956 | D |
| `UWORLD_19719` | Rheumatology, Orthopedics & Sports | verified | 178,179,180,181,182,183,184 | B |
| `UWORLD_19911` | Rheumatology, Orthopedics & Sports | verified | 368,369,370,371,372,373,374,375,376 | A |
| `UWORLD_19958` | Rheumatology, Orthopedics & Sports | verified | 219,220,221,222,223,224,225,226,227,228 | C |
| `UWORLD_20013` | Rheumatology, Orthopedics & Sports | verified | 456,457,458,459,460,461 | B |
| `UWORLD_20099` | Rheumatology, Orthopedics & Sports | verified | 993,994,995,996,997,998,999,1000,1001 | B |
| `UWORLD_2090` | Rheumatology, Orthopedics & Sports | verified | 330,331,332,333,334 | C |
| `UWORLD_239` | Rheumatology, Orthopedics & Sports | verified | 436,437,438,439,440 | B |
| `UWORLD_316` | Rheumatology, Orthopedics & Sports | verified | 677,678,679,680,681,682,683,684,685,686,687 | D |
| `UWORLD_340` | Rheumatology, Orthopedics & Sports | verified | 604,605,606,607 | B |
| `UWORLD_461` | Rheumatology, Orthopedics & Sports | verified | 234,235,236,237,238 | B |
| `UWORLD_646` | Rheumatology, Orthopedics & Sports | verified | 103,104,105,106,107 | C |
| `UWORLD_718` | Rheumatology, Orthopedics & Sports | verified | 925,926,927,928 | B |
| `UWORLD_719` | Rheumatology, Orthopedics & Sports | verified | 353,354,355,356 | E |
| `UWORLD_7556` | Rheumatology, Orthopedics & Sports | verified | 1036,1037,1038,1039,1040 | B |
| `UWORLD_7792` | Rheumatology, Orthopedics & Sports | verified | 557,558,559,560,561,562 | B |
| `UWORLD_8671` | Rheumatology, Orthopedics & Sports | verified | 706,707,708,709,710,711,712,713,714,715,716 | B |
| `UWORLD_8710` | Rheumatology, Orthopedics & Sports | verified | 752,753,754,755,756,757,758,759,760,761 | B |
| `UWORLD_914` | Rheumatology, Orthopedics & Sports | verified | 810,811,812,813,814 | C |
| `UWORLD_940` | Rheumatology, Orthopedics & Sports | verified | 771,772,773,774,775,776,777 | D |
| `UWORLD_982` | Rheumatology, Orthopedics & Sports | verified | 448,449,450,451,452,453,454,455 | C |
