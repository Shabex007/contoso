# Phase 2 — Business Analysis

**Generated:** 2026-08-01T12:00:00+05:30
**Database:** `PostgreSQL 18.3 on x86_64-windows, compiled by msvc-19.44.35225, 64-bit`

**Currency convention:** All monetary values are converted to USD using `local amount / exchangerate`.

**Coverage note:** 2024 data is year-to-date through April 20, 2024 and must not be compared with complete years without that qualification.

## Executive Summary

| first_order_date   | last_order_date   |   total_orders |   total_order_lines |   purchasing_customers |   units_sold |   revenue_usd |    cost_usd |   profit_usd |   profit_margin_pct |   average_order_value_usd |
|:-------------------|:------------------|---------------:|--------------------:|-----------------------:|-------------:|--------------:|------------:|-------------:|--------------------:|--------------------------:|
| 2015-01-01         | 2024-04-20        |          83130 |              199873 |                  49487 |       628370 |   2.06273e+08 | 9.08935e+07 |   1.1538e+08 |               55.94 |                   2481.33 |

## Yearly Performance

|   year |   orders |   customers |   units |   revenue_usd |   profit_usd |   profit_margin_pct |   revenue_growth_pct | coverage               |
|-------:|---------:|------------:|--------:|--------------:|-------------:|--------------------:|---------------------:|:-----------------------|
|   2015 |     2874 |        2825 |   21591 |   8.08806e+06 |  4.54509e+06 |               56.2  |               nan    | Complete year          |
|   2016 |     3604 |        3523 |   26869 |   1.09198e+07 |  6.1048e+06  |               55.91 |                35.01 | Complete year          |
|   2017 |     4539 |        4391 |   33903 |   1.37905e+07 |  7.7152e+06  |               55.95 |                26.29 | Complete year          |
|   2018 |     9263 |        8641 |   69587 |   2.58921e+07 |  1.44466e+07 |               55.8  |                87.75 | Complete year          |
|   2019 |    11162 |       10251 |   85066 |   3.19757e+07 |  1.78659e+07 |               55.87 |                23.5  | Complete year          |
|   2020 |     4806 |        4656 |   35234 |   1.12006e+07 |  6.26357e+06 |               55.92 |               -64.97 | Complete year          |
|   2021 |     8252 |        7754 |   62108 |   2.19818e+07 |  1.23195e+07 |               56.04 |                96.26 | Complete year          |
|   2022 |    18895 |       16388 |  143836 |   4.29153e+07 |  2.39603e+07 |               55.83 |                95.23 | Complete year          |
|   2023 |    15503 |       13746 |  118173 |   3.14879e+07 |  1.76669e+07 |               56.11 |               -26.63 | Complete year          |
|   2024 |     4232 |        4097 |   32003 |   8.02144e+06 |  4.49175e+06 |               56    |               -74.53 | YTD through 2024-04-20 |

## Monthly Trend

| month      |   orders |   customers |   units |      revenue_usd |       profit_usd |   average_order_value_usd |
|:-----------|---------:|------------:|--------:|-----------------:|-----------------:|--------------------------:|
| 2015-01-01 |      200 |         200 |    1469 | 492333           | 280261           |                   2461.67 |
| 2015-02-01 |      292 |         291 |    2047 | 754891           | 430207           |                   2585.24 |
| 2015-03-01 |      139 |         139 |     977 | 380418           | 219461           |                   2736.82 |
| 2015-04-01 |       78 |          78 |     530 | 166474           |  93237.3         |                   2134.28 |
| 2015-05-01 |      236 |         236 |    1635 | 615529           | 341725           |                   2608.17 |
| 2015-06-01 |      240 |         238 |    1906 | 826291           | 462940           |                   3442.88 |
| 2015-07-01 |      228 |         227 |    1828 | 718486           | 402137           |                   3151.25 |
| 2015-08-01 |      235 |         235 |    1804 | 795149           | 452981           |                   3383.61 |
| 2015-09-01 |      277 |         277 |    2134 | 781286           | 434823           |                   2820.53 |
| 2015-10-01 |      304 |         304 |    2426 | 868497           | 481217           |                   2856.9  |
| 2015-11-01 |      276 |         275 |    2165 | 731102           | 408864           |                   2648.92 |
| 2015-12-01 |      369 |         367 |    2670 | 957608           | 537238           |                   2595.14 |
| 2016-01-01 |      325 |         323 |    2371 | 873062           | 485472           |                   2686.35 |
| 2016-02-01 |      430 |         429 |    3163 |      1.30575e+06 | 742049           |                   3036.62 |
| 2016-03-01 |      208 |         207 |    1624 | 678082           | 377986           |                   3260.01 |
| 2016-04-01 |      123 |         123 |    1014 | 443744           | 251024           |                   3607.67 |
| 2016-05-01 |      303 |         300 |    2284 | 891541           | 498852           |                   2942.38 |
| 2016-06-01 |      315 |         312 |    2417 |      1.01462e+06 | 563945           |                   3221    |
| 2016-07-01 |      265 |         264 |    1889 | 852671           | 483855           |                   3217.63 |
| 2016-08-01 |      292 |         292 |    2068 | 737220           | 405753           |                   2524.73 |
| 2016-09-01 |      315 |         312 |    2246 | 859571           | 480928           |                   2728.8  |
| 2016-10-01 |      312 |         311 |    2309 | 839675           | 455217           |                   2691.27 |
| 2016-11-01 |      311 |         310 |    2300 | 975194           | 539401           |                   3135.67 |
| 2016-12-01 |      405 |         405 |    3184 |      1.44873e+06 | 820315           |                   3577.1  |
| 2017-01-01 |      332 |         332 |    2650 | 953914           | 527431           |                   2873.23 |
| 2017-02-01 |      452 |         449 |    3271 |      1.43549e+06 | 803574           |                   3175.86 |
| 2017-03-01 |      240 |         240 |    1824 | 649527           | 353586           |                   2706.36 |
| 2017-04-01 |      123 |         123 |     766 | 265285           | 149257           |                   2156.79 |
| 2017-05-01 |      359 |         356 |    2691 |      1.123e+06   | 628779           |                   3128.14 |
| 2017-06-01 |      358 |         355 |    2627 |      1.22763e+06 | 696336           |                   3429.12 |
| 2017-07-01 |      332 |         332 |    2323 | 880694           | 489846           |                   2652.69 |
| 2017-08-01 |      377 |         375 |    2872 |      1.20477e+06 | 672331           |                   3195.67 |
| 2017-09-01 |      424 |         422 |    3038 |      1.25989e+06 | 704748           |                   2971.44 |
| 2017-10-01 |      446 |         446 |    3491 |      1.37073e+06 | 765073           |                   3073.38 |
| 2017-11-01 |      482 |         482 |    3508 |      1.52442e+06 | 869266           |                   3162.7  |
| 2017-12-01 |      614 |         610 |    4842 |      1.89517e+06 |      1.05498e+06 |                   3086.6  |
| 2018-01-01 |      589 |         586 |    4619 |      1.87952e+06 |      1.05198e+06 |                   3191.04 |
| 2018-02-01 |      799 |         796 |    5938 |      2.3907e+06  |      1.34562e+06 |                   2992.12 |
| 2018-03-01 |      460 |         459 |    3516 |      1.31722e+06 | 726671           |                   2863.53 |
| 2018-04-01 |      253 |         251 |    1905 | 748199           | 417743           |                   2957.31 |
| 2018-05-01 |      744 |         741 |    5376 |      1.81442e+06 |      1.00479e+06 |                   2438.74 |
| 2018-06-01 |     1027 |        1024 |    7860 |      2.99313e+06 |      1.6671e+06  |                   2914.44 |
| 2018-07-01 |      681 |         676 |    4940 |      1.84638e+06 |      1.02446e+06 |                   2711.28 |
| 2018-08-01 |      806 |         801 |    5907 |      2.12788e+06 |      1.18614e+06 |                   2640.05 |
| 2018-09-01 |      857 |         854 |    6186 |      2.30524e+06 |      1.29143e+06 |                   2689.9  |
| 2018-10-01 |      936 |         931 |    7247 |      2.69462e+06 |      1.5126e+06  |                   2878.87 |
| 2018-11-01 |      947 |         939 |    7296 |      2.57392e+06 |      1.43302e+06 |                   2717.97 |
| 2018-12-01 |     1164 |        1155 |    8797 |      3.20086e+06 |      1.78504e+06 |                   2749.88 |
| 2019-01-01 |     1099 |        1093 |    8273 |      3.15247e+06 |      1.76193e+06 |                   2868.49 |
| 2019-02-01 |     1362 |        1341 |   10359 |      3.95184e+06 |      2.18489e+06 |                   2901.5  |
| 2019-03-01 |      735 |         732 |    5739 |      2.18042e+06 |      1.23065e+06 |                   2966.55 |
| 2019-04-01 |      394 |         393 |    3040 |      1.13391e+06 | 631692           |                   2877.94 |
| 2019-05-01 |     1039 |        1032 |    7988 |      3.02657e+06 |      1.68955e+06 |                   2912.97 |
| 2019-06-01 |      981 |         967 |    7531 |      2.73729e+06 |      1.51411e+06 |                   2790.3  |
| 2019-07-01 |      859 |         853 |    6346 |      2.41315e+06 |      1.35314e+06 |                   2809.25 |
| 2019-08-01 |      928 |         924 |    7043 |      2.65799e+06 |      1.49165e+06 |                   2864.22 |
| 2019-09-01 |      893 |         887 |    6843 |      2.65582e+06 |      1.49357e+06 |                   2974.05 |
| 2019-10-01 |      956 |         947 |    7484 |      2.63131e+06 |      1.46906e+06 |                   2752.42 |
| 2019-11-01 |      905 |         899 |    6978 |      2.73668e+06 |      1.54033e+06 |                   3023.96 |
| 2019-12-01 |     1011 |        1003 |    7442 |      2.6982e+06  |      1.50537e+06 |                   2668.85 |
| 2020-01-01 |      938 |         934 |    6970 |      2.16653e+06 |      1.21426e+06 |                   2309.73 |
| 2020-02-01 |     1146 |        1139 |    8451 |      2.67634e+06 |      1.49251e+06 |                   2335.37 |
| 2020-03-01 |      498 |         497 |    3547 |      1.11233e+06 | 622289           |                   2233.6  |
| 2020-04-01 |      233 |         233 |    1577 | 507798           | 280231           |                   2179.39 |
| 2020-05-01 |      459 |         459 |    3546 |      1.14138e+06 | 647871           |                   2486.66 |
| 2020-06-01 |      349 |         346 |    2543 | 831763           | 471408           |                   2383.28 |
| 2020-07-01 |      243 |         243 |    1835 | 582768           | 326897           |                   2398.22 |
| 2020-08-01 |      197 |         197 |    1453 | 539434           | 302754           |                   2738.24 |
| 2020-09-01 |      175 |         175 |    1186 | 320144           | 175223           |                   1829.39 |
| 2020-10-01 |      171 |         171 |    1245 | 404361           | 225551           |                   2364.68 |
| 2020-11-01 |      156 |         156 |    1151 | 348314           | 192263           |                   2232.78 |
| 2020-12-01 |      241 |         241 |    1730 | 569394           | 312314           |                   2362.63 |
| 2021-01-01 |      243 |         243 |    1914 | 714958           | 399864           |                   2942.21 |
| 2021-02-01 |      414 |         413 |    3159 |      1.09003e+06 | 608143           |                   2632.93 |
| 2021-03-01 |      258 |         258 |    1952 | 713799           | 402856           |                   2766.66 |
| 2021-04-01 |      186 |         186 |    1555 | 553868           | 318577           |                   2977.78 |
| 2021-05-01 |      590 |         589 |    4353 |      1.59409e+06 | 901254           |                   2701.85 |
| 2021-06-01 |      712 |         710 |    5280 |      1.85661e+06 |      1.0214e+06  |                   2607.59 |
| 2021-07-01 |      701 |         696 |    5231 |      1.86195e+06 |      1.04038e+06 |                   2656.13 |
| 2021-08-01 |      758 |         754 |    5704 |      2.05255e+06 |      1.1605e+06  |                   2707.85 |
| 2021-09-01 |      913 |         910 |    6781 |      2.56116e+06 |      1.44935e+06 |                   2805.21 |
| 2021-10-01 |      992 |         988 |    7588 |      2.61959e+06 |      1.47057e+06 |                   2640.72 |
| 2021-11-01 |     1041 |        1035 |    7958 |      2.70683e+06 |      1.50627e+06 |                   2600.22 |
| 2021-12-01 |     1444 |        1435 |   10633 |      3.65639e+06 |      2.04036e+06 |                   2532.13 |
| 2022-01-01 |     1372 |        1362 |   10430 |      3.75336e+06 |      2.11285e+06 |                   2735.68 |
| 2022-02-01 |     1887 |        1871 |   14304 |      4.88419e+06 |      2.70063e+06 |                   2588.33 |
| 2022-03-01 |     1116 |        1105 |    8385 |      2.82311e+06 |      1.5835e+06  |                   2529.67 |
| 2022-04-01 |      701 |         696 |    5173 |      1.76004e+06 | 984542           |                   2510.76 |
| 2022-05-01 |     1667 |        1652 |   12295 |      4.27783e+06 |      2.39946e+06 |                   2566.18 |
| 2022-06-01 |     1773 |        1741 |   13913 |      4.59034e+06 |      2.55259e+06 |                   2589.02 |
| 2022-07-01 |     1589 |        1564 |   12240 |      3.12268e+06 |      1.73431e+06 |                   1965.19 |
| 2022-08-01 |     1678 |        1647 |   12671 |      3.45756e+06 |      1.92849e+06 |                   2060.52 |
| 2022-09-01 |     1755 |        1731 |   13660 |      3.55273e+06 |      1.99184e+06 |                   2024.35 |
| 2022-10-01 |     1736 |        1705 |   13444 |      3.46998e+06 |      1.94138e+06 |                   1998.83 |
| 2022-11-01 |     1634 |        1611 |   12639 |      3.20586e+06 |      1.78494e+06 |                   1961.97 |
| 2022-12-01 |     1987 |        1960 |   14682 |      4.01759e+06 |      2.24573e+06 |                   2021.94 |
| 2023-01-01 |     1593 |        1579 |   12411 |      3.46843e+06 |      1.95198e+06 |                   2177.29 |
| 2023-02-01 |     1979 |        1946 |   15068 |      4.22614e+06 |      2.37478e+06 |                   2135.49 |
| 2023-03-01 |     1072 |        1056 |    8059 |      2.11433e+06 |      1.17787e+06 |                   1972.32 |
| 2023-04-01 |      557 |         551 |    4049 |      1.16265e+06 | 656845           |                   2087.34 |
| 2023-05-01 |     1380 |        1363 |   10231 |      2.7905e+06  |      1.56714e+06 |                   2022.1  |
| 2023-06-01 |     1314 |        1301 |   10206 |      2.81471e+06 |      1.57357e+06 |                   2142.09 |
| 2023-07-01 |     1137 |        1126 |    8540 |      2.29248e+06 |      1.28558e+06 |                   2016.25 |
| 2023-08-01 |     1209 |        1198 |    9552 |      2.50688e+06 |      1.41017e+06 |                   2073.52 |
| 2023-09-01 |     1268 |        1255 |    9464 |      2.50001e+06 |      1.40604e+06 |                   1971.61 |
| 2023-10-01 |     1232 |        1217 |    9442 |      2.38433e+06 |      1.33783e+06 |                   1935.33 |
| 2023-11-01 |     1262 |        1246 |    9925 |      2.49777e+06 |      1.4017e+06  |                   1979.22 |
| 2023-12-01 |     1500 |        1484 |   11226 |      2.72968e+06 |      1.52336e+06 |                   1819.78 |
| 2024-01-01 |     1353 |        1340 |   10204 |      2.60567e+06 |      1.45558e+06 |                   1925.85 |
| 2024-02-01 |     1749 |        1718 |   13234 |      3.31111e+06 |      1.85557e+06 |                   1893.15 |
| 2024-03-01 |      884 |         877 |    6696 |      1.63976e+06 | 916687           |                   1854.93 |
| 2024-04-01 |      246 |         246 |    1869 | 464894           | 263919           |                   1889.81 |

## Channel Performance

| channel   |   orders |   customers |   units |   revenue_usd |   profit_usd |   profit_margin_pct |   average_order_value_usd |   revenue_share_pct |
|:----------|---------:|------------:|--------:|--------------:|-------------:|--------------------:|--------------------------:|--------------------:|
| Physical  |    50648 |       36358 |  382298 |   1.3096e+08  |  7.32118e+07 |               55.9  |                   2585.69 |               63.49 |
| Online    |    32482 |       25914 |  246072 |   7.53133e+07 |  4.21678e+07 |               55.99 |                   2318.62 |               36.51 |

## Country Performance

| country        |   orders |   customers |   units |   revenue_usd |   profit_usd |   profit_margin_pct |   average_order_value_usd |
|:---------------|---------:|------------:|--------:|--------------:|-------------:|--------------------:|--------------------------:|
| United States  |    43531 |       24135 |  328752 |   1.07038e+08 |  5.98934e+07 |               55.96 |                   2458.89 |
| United Kingdom |     8578 |        5839 |   64750 |   2.81452e+07 |  1.56974e+07 |               55.77 |                   3281.09 |
| Germany        |     8888 |        5079 |   67403 |   2.39138e+07 |  1.33999e+07 |               56.03 |                   2690.58 |
| Canada         |     8717 |        5108 |   65764 |   1.61208e+07 |  9.02913e+06 |               56.01 |                   1849.35 |
| Netherlands    |     3483 |        2207 |   25974 |   9.02719e+06 |  5.06994e+06 |               56.16 |                   2591.79 |
| Australia      |     4937 |        3566 |   37868 |   8.30541e+06 |  4.62845e+06 |               55.73 |                   1682.28 |
| France         |     2597 |        1823 |   19849 |   7.01291e+06 |  3.9304e+06  |               56.05 |                   2700.39 |
| Italy          |     2399 |        1730 |   18010 |   6.7097e+06  |  3.73105e+06 |               55.61 |                   2796.87 |

## Category Performance

| category                      |   orders |   customers |   products |   units |   revenue_usd |       profit_usd |   profit_margin_pct |   revenue_share_pct |
|:------------------------------|---------:|------------:|-----------:|--------:|--------------:|-----------------:|--------------------:|--------------------:|
| Computers                     |    35865 |       27964 |        606 |  146332 |   9.11678e+07 |      5.09926e+07 |               55.93 |               44.2  |
| Cell phones                   |    32842 |       26128 |        285 |  130795 |   3.22845e+07 |      1.7382e+07  |               53.84 |               15.65 |
| Home Appliances               |    15147 |       13653 |        661 |   53243 |   2.65124e+07 |      1.47522e+07 |               55.64 |               12.85 |
| TV and Video                  |    12668 |       11598 |        222 |   43083 |   2.0227e+07  |      1.15165e+07 |               56.94 |                9.81 |
| Cameras and camcorders        |    12304 |       11304 |        372 |   42452 |   1.86343e+07 |      1.08092e+07 |               58.01 |                9.03 |
| Music, Movies and Audio Books |    26692 |       22191 |         90 |  101047 |   1.04633e+07 |      6.13189e+06 |               58.6  |                5.07 |
| Audio                         |    13961 |       12702 |        115 |   47960 |   5.31251e+06 |      2.92162e+06 |               55    |                2.58 |
| Games and Toys                |    17969 |       15855 |        166 |   63458 |   1.67125e+06 | 873628           |               52.27 |                0.81 |

## Top Products

|   productkey | productname                                 | brand                | category     |   orders |   units |   revenue_usd |       profit_usd |   profit_margin_pct |
|-------------:|:--------------------------------------------|:---------------------|:-------------|---------:|--------:|--------------:|-----------------:|--------------------:|
|          438 | WWI Desktop PC2.33 X2330 Silver             | Wide World Importers | Computers    |      406 |    1390 |   1.95321e+06 |      1.26312e+06 |               64.67 |
|          422 | Adventure Works Desktop PC2.33 XD233 Black  | Adventure Works      | Computers    |      435 |    1306 |   1.90176e+06 |      1.23407e+06 |               64.89 |
|          433 | Adventure Works Desktop PC2.33 XD233 White  | Adventure Works      | Computers    |      389 |    1282 |   1.867e+06   |      1.20865e+06 |               64.74 |
|          416 | Adventure Works Desktop PC2.33 XD233 Silver | Adventure Works      | Computers    |      383 |    1234 |   1.78531e+06 |      1.15664e+06 |               64.79 |
|          428 | Adventure Works Desktop PC2.33 XD233 Brown  | Adventure Works      | Computers    |      415 |    1171 |   1.76736e+06 |      1.14801e+06 |               64.96 |
|          450 | WWI Desktop PC2.33 X2330 Brown              | Wide World Importers | Computers    |      406 |    1296 |   1.76531e+06 |      1.14547e+06 |               64.89 |
|          455 | WWI Desktop PC2.33 X2330 White              | Wide World Importers | Computers    |      389 |    1229 |   1.71722e+06 |      1.11012e+06 |               64.65 |
|          444 | WWI Desktop PC2.33 X2330 Black              | Wide World Importers | Computers    |      388 |    1188 |   1.66546e+06 |      1.08031e+06 |               64.87 |
|          423 | Adventure Works Desktop PC2.30 MD230 Black  | Adventure Works      | Computers    |      392 |    1292 |   1.20073e+06 | 612683           |               51.03 |
|          147 | Adventure Works 52" LCD HDTV X590 White     | Adventure Works      | TV and Video |      148 |     465 |   1.18768e+06 | 767703           |               64.64 |
|          146 | Adventure Works 52" LCD HDTV X590 Black     | Adventure Works      | TV and Video |      137 |     447 |   1.17512e+06 | 756980           |               64.42 |
|          429 | Adventure Works Desktop PC2.30 MD230 Brown  | Adventure Works      | Computers    |      401 |    1291 |   1.1747e+06  | 602440           |               51.28 |
|          434 | Adventure Works Desktop PC2.30 MD230 White  | Adventure Works      | Computers    |      403 |    1276 |   1.14576e+06 | 581436           |               50.75 |
|          417 | Adventure Works Desktop PC2.30 MD230 Silver | Adventure Works      | Computers    |      395 |    1206 |   1.10363e+06 | 564518           |               51.15 |
|          145 | Adventure Works 52" LCD HDTV X590 Silver    | Adventure Works      | TV and Video |      130 |     440 |   1.09869e+06 | 706911           |               64.34 |
|          451 | WWI Desktop PC2.30 M2300 Silver             | Wide World Importers | Computers    |      380 |    1225 |   1.0838e+06  | 549880           |               50.74 |
|          456 | WWI Desktop PC2.30 M2300 White              | Wide World Importers | Computers    |      396 |    1282 |   1.07321e+06 | 545780           |               50.86 |
|          437 | Adventure Works Desktop PC1.80 ED182 White  | Adventure Works      | Computers    |      419 |    1360 |   1.0507e+06  | 483326           |               46    |
|          445 | WWI Desktop PC2.30 M2300 Black              | Wide World Importers | Computers    |      375 |    1177 |   1.03121e+06 | 531283           |               51.52 |
|          439 | WWI Desktop PC2.30 M2300 Brown              | Wide World Importers | Computers    |      390 |    1226 |   1.02544e+06 | 524005           |               51.1  |

## Physical Store Performance

|   storekey | store_name                                 | country        | state                        |   squaremeters |   orders |   customers |      revenue_usd |       profit_usd |   revenue_per_square_meter_usd |
|-----------:|:-------------------------------------------|:---------------|:-----------------------------|---------------:|---------:|------------:|-----------------:|-----------------:|-------------------------------:|
|        500 | Contoso Store Kansas                       | United States  | Kansas                       |           2000 |     1372 |        1241 |      3.57239e+06 |      2.00932e+06 |                        1786.19 |
|        610 | Contoso Store South Carolina               | United States  | South Carolina               |           2000 |     1385 |        1287 |      3.56529e+06 |      1.9878e+06  |                        1782.65 |
|        540 | Contoso Store Nebraska                     | United States  | Nebraska                     |           2000 |     1363 |        1261 |      3.53422e+06 |      1.98079e+06 |                        1767.11 |
|        550 | Contoso Store Nevada                       | United States  | Nevada                       |           2000 |     1290 |        1216 |      3.4577e+06  |      1.94077e+06 |                        1728.85 |
|        590 | Contoso Store Oregon                       | United States  | Oregon                       |           2000 |     1363 |        1251 |      3.37065e+06 |      1.89402e+06 |                        1685.33 |
|        440 | Contoso Store Arkansas                     | United States  | Arkansas                     |           2000 |     1360 |        1246 |      3.36862e+06 |      1.87673e+06 |                        1684.31 |
|        450 | Contoso Store Connecticut                  | United States  | Connecticut                  |           2000 |     1352 |        1258 |      3.28715e+06 |      1.84168e+06 |                        1643.58 |
|        605 | Contoso Store Rhode Island                 | United States  | Rhode Island                 |           1260 |     1191 |        1141 |      3.18426e+06 |      1.78279e+06 |                        2527.19 |
|        560 | Contoso Store New Hampshire                | United States  | New Hampshire                |           1260 |     1180 |        1132 |      3.17038e+06 |      1.76894e+06 |                        2516.18 |
|        390 | Contoso Store Blaenau Gwent                | United Kingdom | Blaenau Gwent                |           2100 |      881 |         838 |      3.14889e+06 |      1.76557e+06 |                        1499.47 |
|        400 | Contoso Store Dungannon and South Tyrone   | United Kingdom | Dungannon and South Tyrone   |           1300 |      914 |         864 |      3.13136e+06 |      1.75289e+06 |                        2408.74 |
|        570 | Contoso Store New Mexico                   | United States  | New Mexico                   |           1645 |     1200 |        1138 |      3.12011e+06 |      1.75579e+06 |                        1896.72 |
|        420 | Contoso Store North Down                   | United Kingdom | North Down                   |           1900 |      917 |         886 |      3.09366e+06 |      1.72078e+06 |                        1628.24 |
|        670 | Contoso Store Wyoming                      | United States  | Wyoming                      |            840 |     1180 |        1137 |      3.05956e+06 |      1.71218e+06 |                        3642.33 |
|        480 | Contoso Store Idaho                        | United States  | Idaho                        |           1540 |     1218 |        1139 |      3.04641e+06 |      1.70658e+06 |                        1978.19 |
|        650 | Contoso Store Washington DC                | United States  | Washington DC                |           1330 |     1211 |        1139 |      3.02819e+06 |      1.68896e+06 |                        2276.83 |
|        510 | Contoso Store Maine                        | United States  | Maine                        |           1295 |     1185 |        1140 |      2.97641e+06 |      1.67241e+06 |                        2298.39 |
|        370 | Contoso Store Ayrshire                     | United Kingdom | Ayrshire                     |           2100 |      884 |         852 |      2.94454e+06 |      1.65604e+06 |                        1402.16 |
|        360 | Contoso Store Armagh                       | United Kingdom | Armagh                       |           1300 |      893 |         843 |      2.90501e+06 |      1.59859e+06 |                        2234.62 |
|        660 | Contoso Store West Virginia                | United States  | West Virginia                |           1785 |     1151 |        1097 |      2.8819e+06  |      1.60735e+06 |                        1614.51 |
|        585 | Contoso Store North Dakota                 | United States  | North Dakota                 |           3500 |     1081 |        1039 |      2.85915e+06 |      1.6033e+06  |                         816.9  |
|        430 | Contoso Store Alaska                       | United States  | Alaska                       |           1190 |     1162 |        1100 |      2.8265e+06  |      1.57944e+06 |                        2375.21 |
|        380 | Contoso Store Belfast                      | United Kingdom | Belfast                      |           1800 |      851 |         811 |      2.80526e+06 |      1.55285e+06 |                        1558.48 |
|        530 | Contoso Store Montana                      | United States  | Montana                      |           1260 |     1099 |        1053 |      2.65719e+06 |      1.5029e+06  |                        2108.88 |
|         90 | Contoso Store Northwest Territories        | Canada         | Northwest Territories        |           1500 |     1325 |        1182 |      2.65473e+06 |      1.48885e+06 |                        1769.82 |
|        470 | Contoso Store Hawaii                       | United States  | Hawaii                       |           1120 |     1124 |        1083 |      2.64023e+06 |      1.45911e+06 |                        2357.34 |
|         80 | Contoso Store Newfoundland and Labrador    | Canada         | Newfoundland and Labrador    |           2105 |     1299 |        1165 |      2.50121e+06 |      1.39112e+06 |                        1188.22 |
|        100 | Contoso Store Nunavut                      | Canada         | Nunavut                      |           1210 |     1284 |        1196 |      2.4317e+06  |      1.3593e+06  |                        2009.67 |
|        490 | Contoso Store Iowa                         | United States  | Iowa                         |           2000 |     1013 |         943 |      2.42212e+06 |      1.34926e+06 |                        1211.06 |
|        300 | Contoso Store Pesaro                       | Italy          | Pesaro                       |           2100 |      826 |         735 |      2.39534e+06 |      1.33726e+06 |                        1140.64 |
|        620 | Contoso Store South Dakota                 | United States  | South Dakota                 |           1120 |      915 |         887 |      2.23007e+06 |      1.24001e+06 |                        1991.13 |
|        220 | Contoso Store Freistaat Thüringen          | Germany        | Freistaat Thüringen          |           2000 |      823 |         738 |      2.21955e+06 |      1.25143e+06 |                        1109.78 |
|        290 | Contoso Store Enna                         | Italy          | Enna                         |           1000 |      700 |         641 |      2.02588e+06 |      1.11846e+06 |                        2025.88 |
|         74 | Contoso Store New Brunswick                | Canada         | New Brunswick                |           3500 |     1045 |         967 |      2.02441e+06 |      1.14088e+06 |                         578.4  |
|        230 | Contoso Store Hamburg                      | Germany        | Hamburg                      |           1365 |      667 |         614 |      1.96684e+06 |      1.10189e+06 |                        1440.91 |
|        270 | Contoso Store Sachsen-Anhalt               | Germany        | Sachsen-Anhalt               |           2000 |      704 |         621 |      1.94133e+06 |      1.08322e+06 |                         970.66 |
|        240 | Contoso Store Hessen                       | Germany        | Hessen                       |           1855 |      694 |         629 |      1.92552e+06 |      1.08774e+06 |                        1038.02 |
|        255 | Contoso Store Mecklenburg-Vorpommern       | Germany        | Mecklenburg-Vorpommern       |           2800 |      604 |         543 |      1.72326e+06 | 958428           |                         615.45 |
|        190 | Contoso Store Berlin                       | Germany        | Berlin                       |           1295 |      601 |         555 |      1.64124e+06 | 901906           |                        1267.37 |
|        630 | Contoso Store Utah                         | United States  | Utah                         |           2000 |      584 |         559 |      1.60847e+06 | 888753           |                         804.23 |
|        340 | Contoso Store Groningen                    | Netherlands    | Groningen                    |           1365 |      541 |         484 |      1.46521e+06 | 822021           |                        1073.41 |
|         50 | Contoso Store Victoria                     | Australia      | Victoria                     |           2000 |      847 |         746 |      1.46346e+06 | 812838           |                         731.73 |
|        310 | Contoso Store Drenthe                      | Netherlands    | Drenthe                      |           1085 |      532 |         480 |      1.42436e+06 | 795685           |                        1312.77 |
|        330 | Contoso Store Friesland                    | Netherlands    | Friesland                    |           1540 |      510 |         459 |      1.3411e+06  | 753247           |                         870.84 |
|        210 | Contoso Store Freie Hansestadt Bremen      | Germany        | Freie Hansestadt Bremen      |            560 |      453 |         419 |      1.27602e+06 | 715359           |                        2278.6  |
|        320 | Contoso Store Flevoland                    | Netherlands    | Flevoland                    |            910 |      478 |         433 |      1.26934e+06 | 709728           |                        1394.88 |
|        465 | Contoso Store Delaware                     | United States  | Delaware                     |           1015 |      452 |         445 |      1.25637e+06 | 697103           |                        1237.8  |
|        410 | Contoso Store Fermanagh                    | United Kingdom | Fermanagh                    |           2100 |      334 |         327 |      1.23098e+06 | 685819           |                         586.18 |
|         35 | Contoso Store South Australia              | Australia      | South Australia              |           3000 |      582 |         528 |      1.14507e+06 | 634259           |                         381.69 |
|         60 | Contoso Store Western Australia            | Australia      | Western Australia            |           2000 |      637 |         566 |      1.13992e+06 | 637864           |                         569.96 |
|        260 | Contoso Store Saarland                     | Germany        | Saarland                     |            350 |      383 |         366 |      1.01802e+06 | 570402           |                        2908.63 |
|        200 | Contoso Store Brandenburg                  | Germany        | Brandenburg                  |           1715 |      286 |         276 | 943693           | 534293           |                         550.26 |
|         40 | Contoso Store Tasmania                     | Australia      | Tasmania                     |           2000 |      429 |         399 | 740693           | 414727           |                         370.35 |
|        140 | Contoso Store Franche-Comté                | France         | Franche-Comté                |            350 |      223 |         216 | 690978           | 389435           |                        1974.22 |
|        160 | Contoso Store Limousin                     | France         | Limousin                     |            385 |      222 |         210 | 610101           | 346889           |                        1584.68 |
|        150 | Contoso Store La Réunion                   | France         | La Réunion                   |            400 |      186 |         181 | 602254           | 337765           |                        1505.64 |
|        130 | Contoso Store Corse                        | France         | Corse                        |            245 |      203 |         201 | 569894           | 315505           |                        2326.1  |
|         10 | Contoso Store Australian Capital Territory | Australia      | Australian Capital Territory |            595 |      320 |         304 | 564506           | 318220           |                         948.75 |
|        180 | Contoso Store Mayotte                      | France         | Mayotte                      |            310 |      202 |         195 | 562221           | 316511           |                        1813.62 |
|        120 | Contoso Store Basse-Normandie              | France         | Basse-Normandie              |            350 |      226 |         212 | 537618           | 299234           |                        1536.05 |
|         72 | Contoso Store New Brunswick                | Canada         | New Brunswick                |           1500 |      262 |         257 | 533124           | 301775           |                         355.42 |
|        170 | Contoso Store Martinique                   | France         | Martinique                   |            350 |      202 |         194 | 507023           | 283255           |                        1448.64 |
|        280 | Contoso Store Caltanissetta                | Italy          | Caltanissetta                |           1200 |      114 |         112 | 401202           | 225101           |                         334.34 |
|        580 | Contoso Store North Dakota                 | United States  | North Dakota                 |           1330 |       23 |          23 |  83122.2         |  47684           |                          62.5  |
|         20 | Contoso Store Northern Territory           | Australia      | Northern Territory           |            665 |       23 |          23 |  63351.9         |  32486.1         |                          95.27 |
|         30 | Contoso Store South Australia              | Australia      | South Australia              |           2000 |       24 |          24 |  53030.5         |  30734.2         |                          26.52 |
|        250 | Contoso Store Mecklenburg-Vorpommern       | Germany        | Mecklenburg-Vorpommern       |           1610 |        9 |           9 |  35851           |  22062.5         |                          22.27 |
|        520 | Contoso Store Mississippi                  | United States  | Mississippi                  |           2000 |       23 |          23 |  32968.8         |  17664.9         |                          16.48 |
|        460 | Contoso Store Delaware                     | United States  | Delaware                     |           1015 |       11 |          11 |  21613.5         |  11822.5         |                          21.29 |
|        110 | Contoso Store Yukon                        | Canada         | Yukon                        |           1210 |       15 |          15 |  19942           |  10703.4         |                          16.48 |
|        350 | Contoso Store Zeeland                      | Netherlands    | Zeeland                      |           1225 |        5 |           5 |  10151.7         |   5542.17        |                           8.29 |

## Customer Concentration

| customer_group   |   customers |   revenue_usd |   revenue_share_pct |
|:-----------------|------------:|--------------:|--------------------:|
| Top 10%          |        4949 |   8.0038e+07  |               38.8  |
| Next 10%         |        4949 |   4.0504e+07  |               19.64 |
| Middle 30%       |       14846 |   6.20008e+07 |               30.06 |
| Bottom 50%       |       24743 |   2.37304e+07 |               11.5  |

## Delivery Performance

| channel   |   orders |   average_delivery_days |   median_delivery_days |   maximum_delivery_days |   same_day_line_pct |
|:----------|---------:|------------------------:|-----------------------:|------------------------:|--------------------:|
| Online    |    32482 |                    3.34 |                      3 |                      19 |                   0 |
| Physical  |    50648 |                    0    |                      0 |                       0 |                 100 |

## Discount Analysis

| discount_band   |   order_lines |   orders |   average_discount_pct |   revenue_usd |   profit_usd |   profit_margin_pct |
|:----------------|--------------:|---------:|-----------------------:|--------------:|-------------:|--------------------:|
| No discount     |         77533 |    51888 |                   0    |   8.40046e+07 |  4.91399e+07 |               58.5  |
| 0-5%            |         13620 |    12604 |                   2.66 |   1.43635e+07 |  8.24012e+06 |               57.37 |
| 5-10%           |         40639 |    32522 |                   8.12 |   4.23474e+07 |  2.33161e+07 |               55.06 |
| 10-15%          |         68081 |    47654 |                  12.01 |   6.55576e+07 |  3.46834e+07 |               52.91 |

## Repeat Customer Summary

| customer_type   |   customers |   average_lifetime_orders |   average_relationship_days |
|:----------------|------------:|--------------------------:|----------------------------:|
| One-time        |       27541 |                      1    |                        0    |
| 2-3 orders      |       19314 |                      2.28 |                     1086.29 |
| 4-6 orders      |        2577 |                      4.33 |                     1805.62 |
| 7+ orders       |          55 |                      7.35 |                     2158.89 |
