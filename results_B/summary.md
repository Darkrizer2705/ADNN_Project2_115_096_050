# Results summary

Runs: 48 | rows: 284

## Generation 0 vs real-data ceiling

| setting   | lang   | row               |   bpc_eval |   bits_per_sent_eval |   bpc_heldout |   distinct_1 |   distinct_2 |   unigram_jsd |   repetition_rate |   ret_rare_lexeme |   ret_rare_inflection |   ret_rare_conjunct |   ret_rare_char_bigram |   ret_count_2 |   ret_count_3_5 |   ret_count_6_10 |   wordlen_jsd |   script_purity |   latin_word_rate |   lid_target_rate |
|:----------|:-------|:------------------|-----------:|---------------------:|--------------:|-------------:|-------------:|--------------:|------------------:|------------------:|----------------------:|--------------------:|-----------------------:|--------------:|----------------:|-----------------:|--------------:|----------------:|------------------:|------------------:|
| A         | en     | gen 0 model       |     1.0464 |              136.436 |        1.1389 |       0.2181 |       0.7273 |        0.1122 |            0.0044 |            0.1452 |                0.1651 |              0      |                 0.1599 |        0.0694 |          0.1505 |           0.3203 |        0.0017 |          0.9998 |          nan      |            0.9813 |
| A         | hi     | gen 0 model       |     1.7931 |              232.403 |        1.43   |       0.1739 |       0.6981 |        0.1178 |            0.0013 |            0.0474 |                0.1292 |              0.1186 |                 0.0705 |        0.0342 |          0.0721 |           0.1799 |        0.0008 |          0.9973 |            0.002  |            0.9742 |
| A         | mr     | gen 0 model       |     1.8402 |              241.777 |        1.4969 |       0.334  |       0.8968 |        0.2115 |            0.0004 |            0.0754 |                0.223  |              0.1159 |                 0.0603 |        0.0617 |          0.1283 |           0.2564 |        0.0005 |          0.9989 |            0.0011 |            0.972  |
| A         | te     | gen 0 model       |     1.8981 |              247.939 |        1.1867 |       0.3471 |       0.8063 |        0.2588 |            0.0004 |            0.0801 |                0.1888 |              0.1556 |                 0.0704 |        0.0604 |          0.1209 |           0.2682 |        0.0008 |          0.9987 |            0.0017 |            0.979  |
| B         | en     | gen 0 model       |     2.0766 |              270.761 |        2.3052 |       0.2455 |       0.761  |        0.1796 |            0.0003 |            0.0175 |                0.1027 |              0      |                 0.27   |        0.0217 |          0.0356 |           0.0638 |        0.0041 |          0.9999 |          nan      |            0.959  |
| B         | hi     | gen 0 model       |     2.1859 |              283.313 |        2.1866 |       0.1954 |       0.7218 |        0.129  |            0      |            0.0107 |                0.0885 |              0.2799 |                 0.314  |        0.018  |          0.0332 |           0.0794 |        0.0024 |          0.9937 |            0.0051 |            0.9717 |
| B         | mr     | gen 0 model       |     2.2167 |              291.234 |        2.1618 |       0.3614 |       0.9046 |        0.2606 |            0.0001 |            0.037  |                0.165  |              0.3156 |                 0.2989 |        0.0411 |          0.0812 |           0.1414 |        0.002  |          0.9955 |            0.0048 |            0.954  |
| B         | te     | gen 0 model       |     2.1644 |              282.725 |        1.8362 |       0.4166 |       0.8339 |        0.3056 |            0.0016 |            0.0384 |                0.1476 |              0.3645 |                 0.3536 |        0.0368 |          0.0748 |           0.1604 |        0.0013 |          0.9955 |            0.0062 |            0.9775 |
| A         | mr     | real-data ceiling |   nan      |              nan     |      nan      |       0.3267 |       0.8566 |        0.1952 |            0.0014 |            0.1482 |                0.2603 |              0.2067 |                 0.1981 |        0.0958 |          0.1927 |           0.3772 |        0.0001 |          0.9962 |            0.0039 |          nan      |
| A         | hi     | real-data ceiling |   nan      |              nan     |      nan      |       0.1804 |       0.6856 |        0.1257 |            0.0018 |            0.1307 |                0.2094 |              0.1642 |                 0.202  |        0.0812 |          0.1692 |           0.3149 |        0.0002 |          0.993  |            0.0046 |          nan      |
| A         | te     | real-data ceiling |   nan      |              nan     |      nan      |       0.3643 |       0.7922 |        0.2364 |            0.0007 |            0.1322 |                0.2161 |              0.2567 |                 0.2852 |        0.0837 |          0.1716 |           0.3589 |        0      |          0.9957 |            0.0072 |          nan      |
| A         | en     | real-data ceiling |   nan      |              nan     |      nan      |       0.2257 |       0.7128 |        0.1512 |            0.0017 |            0.1481 |                0.1874 |              0      |                 0.2001 |        0.0821 |          0.1599 |           0.3097 |        0.0001 |          0.9996 |          nan      |          nan      |
| B         | mr     | real-data ceiling |   nan      |              nan     |      nan      |       0.3267 |       0.8566 |        0.1952 |            0.0014 |            0.1482 |                0.2603 |              0.2067 |                 0.1981 |        0.0958 |          0.1927 |           0.3772 |        0.0001 |          0.9962 |            0.0039 |          nan      |
| B         | hi     | real-data ceiling |   nan      |              nan     |      nan      |       0.1804 |       0.6856 |        0.1257 |            0.0018 |            0.1307 |                0.2094 |              0.1642 |                 0.202  |        0.0812 |          0.1692 |           0.3149 |        0.0002 |          0.993  |            0.0046 |          nan      |
| B         | hi     | real-data ceiling |   nan      |              nan     |      nan      |       0.1885 |       0.6965 |        0.1299 |            0.0019 |            0.2182 |                0.3347 |              0.3602 |                 0.3658 |        0.142  |          0.2756 |           0.4943 |        0.0001 |          0.9928 |            0.007  |          nan      |
| B         | te     | real-data ceiling |   nan      |              nan     |      nan      |       0.3643 |       0.7922 |        0.2364 |            0.0007 |            0.1322 |                0.2161 |              0.2567 |                 0.2852 |        0.0837 |          0.1716 |           0.3589 |        0      |          0.9957 |            0.0072 |          nan      |
| B         | en     | real-data ceiling |   nan      |              nan     |      nan      |       0.2257 |       0.7128 |        0.1512 |            0.0017 |            0.1481 |                0.1874 |              0      |                 0.2001 |        0.0821 |          0.1599 |           0.3097 |        0.0001 |          0.9996 |          nan      |          nan      |
| B         | en     | real-data ceiling |   nan      |              nan     |      nan      |       0.195  |       0.6795 |        0.1544 |            0.0018 |            0.2438 |                0.2849 |            nan      |                 0.2961 |        0.1462 |          0.2654 |           0.4627 |        0.0001 |          0.9995 |          nan      |          nan      |

## Collapse rate of bpc_eval (degradation per generation)

| setting   | lang   | regime     |   mix_f |   vocab |   temperature |   top_p | filter   |   prompt_words |   budget |   max_new_tokens | accumulate_mode   |   rate_mean |    ci_lo |    ci_hi |   n_seeds | metric   |
|:----------|:-------|:-----------|--------:|--------:|--------------:|--------:|:---------|---------------:|---------:|-----------------:|:------------------|------------:|---------:|---------:|----------:|:---------|
| A         | en     | accumulate |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | subsample         |      0.0058 |   0.0023 |   0.0094 |         2 | bpc_eval |
| A         | en     | fresh      |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |     -0.0005 | nan      | nan      |         1 | bpc_eval |
| A         | en     | mix        |    0.05 |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0166 | nan      | nan      |         1 | bpc_eval |
| A         | en     | mix        |    0.1  |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0152 | nan      | nan      |         1 | bpc_eval |
| A         | en     | mix        |    0.2  |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0082 | nan      | nan      |         1 | bpc_eval |
| A         | en     | mix        |    0.5  |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0031 | nan      | nan      |         1 | bpc_eval |
| A         | en     | replace    |  nan    |     nan |           0.7 |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0262 | nan      | nan      |         1 | bpc_eval |
| A         | en     | replace    |  nan    |     nan |           1   |    0.95 | clean    |             16 |  2000000 |              128 | nan               |      0.0232 | nan      | nan      |         1 | bpc_eval |
| A         | en     | replace    |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0284 |   0.0223 |   0.0345 |         2 | bpc_eval |
| A         | hi     | accumulate |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | subsample         |      0.0151 |   0.0097 |   0.0205 |         2 | bpc_eval |
| A         | hi     | mix        |    0.05 |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0374 | nan      | nan      |         1 | bpc_eval |
| A         | hi     | mix        |    0.1  |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0282 | nan      | nan      |         1 | bpc_eval |
| A         | hi     | mix        |    0.2  |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0191 | nan      | nan      |         1 | bpc_eval |
| A         | hi     | mix        |    0.5  |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |     -0.0029 | nan      | nan      |         1 | bpc_eval |
| A         | hi     | replace    |  nan    |     nan |           0.7 |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0756 | nan      | nan      |         1 | bpc_eval |
| A         | hi     | replace    |  nan    |     nan |           1   |    0.95 | clean    |             16 |  2000000 |              128 | nan               |      0.1122 | nan      | nan      |         1 | bpc_eval |
| A         | hi     | replace    |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.1143 |   0.0398 |   0.1889 |         2 | bpc_eval |
| A         | hi     | replace    |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              480 | nan               |      0.0597 | nan      | nan      |         1 | bpc_eval |
| A         | mr     | accumulate |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | subsample         |      0.0145 |   0.009  |   0.02   |         2 | bpc_eval |
| A         | mr     | replace    |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.1124 |   0.1056 |   0.1191 |         2 | bpc_eval |
| A         | te     | accumulate |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | subsample         |      0.0165 |   0.0104 |   0.0226 |         2 | bpc_eval |
| A         | te     | fresh      |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0002 | nan      | nan      |         1 | bpc_eval |
| A         | te     | replace    |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.1495 |   0.1115 |   0.1874 |         2 | bpc_eval |
| A         | te     | replace    |  nan    |     nan |           1   |    0.95 | none     |             16 |  2000000 |             1150 | nan               |      0.0454 | nan      | nan      |         1 | bpc_eval |
| B         | en     | accumulate |  nan    |   16000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | subsample         |      0.0092 | nan      | nan      |         1 | bpc_eval |
| B         | en     | replace    |  nan    |   16000 |           1   |    0.95 | none     |              8 |  2000000 |              128 | nan               |      0.0486 | nan      | nan      |         1 | bpc_eval |
| B         | en     | replace    |  nan    |   16000 |           1   |    0.95 | none     |             16 |  1000000 |              128 | nan               |      0.0317 | nan      | nan      |         1 | bpc_eval |
| B         | en     | replace    |  nan    |   16000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0492 | nan      | nan      |         1 | bpc_eval |
| B         | hi     | accumulate |  nan    |   16000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | subsample         |      0.0086 | nan      | nan      |         1 | bpc_eval |
| B         | hi     | replace    |  nan    |    8000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0451 | nan      | nan      |         1 | bpc_eval |
| B         | hi     | replace    |  nan    |   16000 |           1   |    0.95 | none     |              8 |  2000000 |              128 | nan               |      0.0484 | nan      | nan      |         1 | bpc_eval |
| B         | hi     | replace    |  nan    |   16000 |           1   |    0.95 | none     |             16 |  1000000 |              128 | nan               |      0.0324 | nan      | nan      |         1 | bpc_eval |
| B         | hi     | replace    |  nan    |   16000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0491 | nan      | nan      |         1 | bpc_eval |
| B         | hi     | replace    |  nan    |   32000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0473 | nan      | nan      |         1 | bpc_eval |
| B         | mr     | accumulate |  nan    |   16000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | subsample         |      0.0081 | nan      | nan      |         1 | bpc_eval |
| B         | mr     | replace    |  nan    |   16000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0409 | nan      | nan      |         1 | bpc_eval |
| B         | te     | accumulate |  nan    |   16000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | subsample         |      0.0099 | nan      | nan      |         1 | bpc_eval |
| B         | te     | replace    |  nan    |    8000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0472 | nan      | nan      |         1 | bpc_eval |
| B         | te     | replace    |  nan    |   16000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0499 | nan      | nan      |         1 | bpc_eval |
| B         | te     | replace    |  nan    |   32000 |           1   |    0.95 | none     |             16 |  2000000 |              128 | nan               |      0.0473 | nan      | nan      |         1 | bpc_eval |

(one row per run configuration; ablation rows are separate from the main protocol)

## Language x generation interaction (vs English, cluster-robust SE)

| metric      | regime     | lang_vs_en          |   extra_slope |     se |      p |   n_clusters | setting   |
|:------------|:-----------|:--------------------|--------------:|-------:|-------:|-------------:|:----------|
| bpc_eval    | replace    | hi                  |        0.086  | 0.0048 | 0      |            8 | A         |
| bpc_eval    | replace    | mr                  |        0.084  | 0.0006 | 0      |            8 | A         |
| bpc_eval    | replace    | te                  |        0.1211 | 0.0025 | 0      |            8 | A         |
| bpc_eval    | replace    | en (baseline slope) |        0.0284 | 0.0004 | 0      |            8 | A         |
| distinct_2  | replace    | hi                  |        0.0055 | 0.0019 | 0.0035 |            8 | A         |
| distinct_2  | replace    | mr                  |       -0.015  | 0.0003 | 0      |            8 | A         |
| distinct_2  | replace    | te                  |       -0.033  | 0.0026 | 0      |            8 | A         |
| distinct_2  | replace    | en (baseline slope) |        0.029  | 0.0001 | 0      |            8 | A         |
| unigram_jsd | replace    | hi                  |        0.021  | 0.0015 | 0      |            8 | A         |
| unigram_jsd | replace    | mr                  |        0.0296 | 0.0005 | 0      |            8 | A         |
| unigram_jsd | replace    | te                  |        0.0284 | 0.0001 | 0      |            8 | A         |
| unigram_jsd | replace    | en (baseline slope) |        0.008  | 0.0001 | 0      |            8 | A         |
| bpc_eval    | accumulate | hi                  |        0.0093 | 0.0004 | 0      |            8 | A         |
| bpc_eval    | accumulate | mr                  |        0.0086 | 0.0004 | 0      |            8 | A         |
| bpc_eval    | accumulate | te                  |        0.0107 | 0.0005 | 0      |            8 | A         |
| bpc_eval    | accumulate | en (baseline slope) |        0.0058 | 0.0002 | 0      |            8 | A         |
| distinct_2  | accumulate | hi                  |       -0.0055 | 0.0006 | 0      |            8 | A         |
| distinct_2  | accumulate | mr                  |       -0.0053 | 0.0007 | 0      |            8 | A         |
| distinct_2  | accumulate | te                  |       -0.0077 | 0.0016 | 0      |            8 | A         |
| distinct_2  | accumulate | en (baseline slope) |        0.0057 | 0.0004 | 0      |            8 | A         |
| unigram_jsd | accumulate | hi                  |        0.0023 | 0.0002 | 0      |            8 | A         |
| unigram_jsd | accumulate | mr                  |        0.0035 | 0.0002 | 0      |            8 | A         |
| unigram_jsd | accumulate | te                  |        0.0042 | 0.0001 | 0      |            8 | A         |
| unigram_jsd | accumulate | en (baseline slope) |        0.0006 | 0.0001 | 0      |            8 | A         |
| bpc_eval    | replace    | hi                  |       -0.0001 | 0      | 0      |            4 | B         |
| bpc_eval    | replace    | mr                  |       -0.0082 | 0      | 0      |            4 | B         |
| bpc_eval    | replace    | te                  |        0.0007 | 0      | 0      |            4 | B         |
| bpc_eval    | replace    | en (baseline slope) |        0.0492 | 0      | 0      |            4 | B         |
| distinct_2  | replace    | hi                  |       -0.0074 | 0      | 0      |            4 | B         |
| distinct_2  | replace    | mr                  |       -0.0381 | 0      | 0      |            4 | B         |
| distinct_2  | replace    | te                  |        0.0286 | 0      | 0      |            4 | B         |
| distinct_2  | replace    | en (baseline slope) |        0.0623 | 0      | 0      |            4 | B         |
| unigram_jsd | replace    | hi                  |       -0.0015 | 0      | 0      |            4 | B         |
| unigram_jsd | replace    | mr                  |        0.0016 | 0      | 0      |            4 | B         |
| unigram_jsd | replace    | te                  |        0.0129 | 0      | 0      |            4 | B         |
| unigram_jsd | replace    | en (baseline slope) |        0.0096 | 0      | 0      |            4 | B         |
| bpc_eval    | accumulate | hi                  |       -0.0006 | 0      | 0      |            4 | B         |
| bpc_eval    | accumulate | mr                  |       -0.0012 | 0      | 0      |            4 | B         |
| bpc_eval    | accumulate | te                  |        0.0007 | 0      | 0      |            4 | B         |
| bpc_eval    | accumulate | en (baseline slope) |        0.0092 | 0      | 0      |            4 | B         |
| distinct_2  | accumulate | hi                  |       -0.0039 | 0      | 0      |            4 | B         |
| distinct_2  | accumulate | mr                  |       -0.0154 | 0      | 0      |            4 | B         |
| distinct_2  | accumulate | te                  |       -0.0005 | 0      | 0      |            4 | B         |
| distinct_2  | accumulate | en (baseline slope) |        0.0194 | 0      | 0      |            4 | B         |
| unigram_jsd | accumulate | hi                  |       -0.0007 | 0      | 0      |            4 | B         |
| unigram_jsd | accumulate | mr                  |        0.001  | 0      | 0      |            4 | B         |
| unigram_jsd | accumulate | te                  |        0.0013 | 0      | 0      |            4 | B         |
| unigram_jsd | accumulate | en (baseline slope) |        0.0017 | 0      | 0      |            4 | B         |

## Tail loss minus fresh-data control (positive = lost beyond resampling)

| setting   | lang   | regime     |   gen |   deg_ret_rare_lexeme_vs_fresh |   deg_ret_rare_inflection_vs_fresh |   deg_ret_rare_conjunct_vs_fresh |   deg_ret_rare_char_bigram_vs_fresh |   deg_ret_count_2_vs_fresh |   deg_ret_count_3_5_vs_fresh |   deg_ret_count_6_10_vs_fresh |
|:----------|:-------|:-----------|------:|-------------------------------:|-----------------------------------:|---------------------------------:|------------------------------------:|---------------------------:|-----------------------------:|------------------------------:|
| A         | en     | accumulate |     0 |                         0      |                             0      |                         nan      |                              0      |                     0      |                       0      |                        0      |
| A         | en     | accumulate |     1 |                         0.0531 |                             0.1352 |                         nan      |                              0.1539 |                     0.1369 |                       0.0946 |                        0.0245 |
| A         | en     | accumulate |     2 |                         0.1139 |                             0.0883 |                         nan      |                              0.0256 |                     0.1752 |                       0.1505 |                        0.0379 |
| A         | en     | accumulate |     3 |                         0.1379 |                             0.1528 |                         nan      |                              0.1624 |                     0.1774 |                       0.1875 |                        0.097  |
| A         | en     | accumulate |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | en     | accumulate |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | en     | replace    |     0 |                         0      |                             0      |                         nan      |                              0      |                     0      |                       0      |                        0      |
| A         | en     | replace    |     1 |                         0.1946 |                             0.2182 |                         nan      |                              0.1646 |                     0.2886 |                       0.2306 |                        0.1264 |
| A         | en     | replace    |     2 |                         0.2732 |                             0.2687 |                         nan      |                              0.1928 |                     0.3212 |                       0.3104 |                        0.2094 |
| A         | en     | replace    |     3 |                         0.3759 |                             0.3091 |                         nan      |                              0.3209 |                     0.393  |                       0.392  |                        0.3262 |
| A         | en     | replace    |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | en     | replace    |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | accumulate |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | accumulate |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | accumulate |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | accumulate |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | accumulate |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | accumulate |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | replace    |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | replace    |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | replace    |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | replace    |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | replace    |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | hi     | replace    |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | accumulate |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | accumulate |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | accumulate |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | accumulate |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | accumulate |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | accumulate |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | replace    |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | replace    |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | replace    |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | replace    |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | replace    |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | mr     | replace    |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | te     | accumulate |     0 |                         0      |                             0      |                           0      |                              0      |                     0      |                       0      |                        0      |
| A         | te     | accumulate |     1 |                         0.0958 |                             0.028  |                          -0.0336 |                              0.1524 |                     0.0774 |                       0.0595 |                        0.0751 |
| A         | te     | accumulate |     2 |                         0.0821 |                             0.0259 |                          -0.0349 |                             -0.2075 |                    -0.0077 |                       0.0804 |                        0.0722 |
| A         | te     | accumulate |     3 |                         0.1303 |                             0.013  |                           0.0867 |                             -0.1649 |                     0.0567 |                       0.0545 |                        0.1174 |
| A         | te     | accumulate |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | te     | accumulate |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | te     | replace    |     0 |                         0      |                             0      |                           0      |                              0      |                     0      |                       0      |                        0      |
| A         | te     | replace    |     1 |                         0.6474 |                             0.3384 |                           0.4596 |                             -0.9063 |                     0.5327 |                       0.516  |                        0.4963 |
| A         | te     | replace    |     2 |                         0.7049 |                             0.4166 |                           0.3996 |                             -1.1982 |                     0.5487 |                       0.6053 |                        0.5721 |
| A         | te     | replace    |     3 |                         0.7818 |                             0.5182 |                           0.4446 |                             -1.3315 |                     0.6415 |                       0.6522 |                        0.6904 |
| A         | te     | replace    |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| A         | te     | replace    |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | accumulate |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | accumulate |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | accumulate |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | accumulate |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | accumulate |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | accumulate |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | replace    |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | replace    |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | replace    |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | replace    |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | replace    |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | en     | replace    |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | accumulate |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | accumulate |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | accumulate |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | accumulate |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | accumulate |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | accumulate |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | replace    |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | replace    |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | replace    |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | replace    |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | replace    |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | hi     | replace    |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | accumulate |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | accumulate |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | accumulate |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | accumulate |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | accumulate |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | accumulate |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | replace    |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | replace    |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | replace    |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | replace    |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | replace    |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | mr     | replace    |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | accumulate |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | accumulate |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | accumulate |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | accumulate |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | accumulate |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | accumulate |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | replace    |     0 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | replace    |     1 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | replace    |     2 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | replace    |     3 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | replace    |     4 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |
| B         | te     | replace    |     5 |                       nan      |                           nan      |                         nan      |                            nan      |                   nan      |                     nan      |                      nan      |

## RQ5 safe real-data fraction (gen 5)

| setting   | lang   |   safe_f | tested_f              | failing_metrics_at_smallest_f                                                                                             |
|:----------|:-------|---------:|:----------------------|:--------------------------------------------------------------------------------------------------------------------------|
| A         | en     |      nan | [0.05, 0.1, 0.2, 0.5] | ['bpc_eval', 'bpc_heldout', 'distinct_1', 'distinct_2', 'ret_rare_lexeme', 'ret_rare_inflection', 'ret_rare_char_bigram'] |
| A         | hi     |      nan | [0.05, 0.1, 0.2, 0.5] | ['bpc_eval', 'bpc_heldout', 'distinct_1', 'ret_rare_lexeme', 'ret_rare_inflection', 'ret_rare_char_bigram']               |

## RQ4 fertility vs collapse rate (Setting B)

|                       |     rho |   ci_lo |   ci_hi |      p |   n |
|:----------------------|--------:|--------:|--------:|-------:|----:|
| all Setting B points  | -0.2381 | -0.8987 |  0.6203 | 0.5702 |   8 |
| vocabulary sweep only | -0.1429 | -1      |  0.92   | 0.7872 |   6 |

## Compute and generation logs (means)

| setting   | lang   | regime     |   time_train_s |   time_generate_s |   train_steps |   train_tokens |   words_per_continuation |   share_hit_limit |
|:----------|:-------|:-----------|---------------:|------------------:|--------------:|---------------:|-------------------------:|------------------:|
| A         | en     | accumulate |        254.085 |           200.964 |       183.333 |    2.99636e+06 |                   37.467 |             0.088 |
| A         | en     | fresh      |        273.856 |           117.09  |       192.5   |    3.14984e+06 |                   43.122 |             0.155 |
| A         | en     | mix        |        252.755 |           204.037 |       182.375 |    2.9826e+06  |                   34.301 |             0.07  |
| A         | en     | replace    |        251.059 |           224.737 |       180.292 |    2.94749e+06 |                   22.315 |             0.027 |
| A         | hi     | accumulate |        827.719 |           610.547 |       609.75  |    9.98338e+06 |                   17.03  |             0.485 |
| A         | hi     | mix        |        840.283 |           647.584 |       607.208 |    9.94169e+06 |                   15.282 |             0.402 |
| A         | hi     | replace    |        810.287 |          1484.49  |       586.767 |    9.60744e+06 |                    9.389 |             0.091 |
| A         | mr     | accumulate |       1178.72  |           907.39  |       852     |    1.39504e+07 |                   12.834 |             0.528 |
| A         | mr     | replace    |       1124.54  |          2530.22  |       807     |    1.32124e+07 |                    3.799 |             0.102 |
| A         | te     | accumulate |       2057.29  |          2802.64  |      1458     |    2.3879e+07  |                    8.788 |             0.739 |
| A         | te     | fresh      |       2089.96  |          3513.47  |      1463.75  |    2.39757e+07 |                    8.831 |             0.748 |
| A         | te     | replace    |       1840.85  |          5485.09  |      1308.22  |    2.14269e+07 |                   10.733 |             0.105 |
| B         | en     | accumulate |        105.329 |           208.439 |       550.5   |    2.99777e+06 |                   31.959 |             0.081 |
| B         | en     | replace    |         84.445 |           213.683 |       440.833 |    2.39853e+06 |                   25.922 |             0.043 |
| B         | hi     | accumulate |         95.586 |           209.929 |       499.5   |    2.71998e+06 |                   32.102 |             0.063 |
| B         | hi     | replace    |         87.217 |           264.081 |       442.6   |    2.40996e+06 |                   24.844 |             0.036 |
| B         | mr     | accumulate |        120.863 |           340.587 |       633     |    3.44889e+06 |                   21.173 |             0.039 |
| B         | mr     | replace    |        121.997 |           476.051 |       638     |    3.47471e+06 |                   15.779 |             0.022 |
| B         | te     | accumulate |        133.969 |           330.46  |       699     |    3.80852e+06 |                   22.027 |             0.054 |
| B         | te     | replace    |        136.296 |           490.631 |       689.833 |    3.75966e+06 |                   16.653 |             0.026 |

## Words per generated continuation, by generation (main protocol)

|                           |    0 |    1 |    2 |    3 |    4 |    5 |
|:--------------------------|-----:|-----:|-----:|-----:|-----:|-----:|
| ('A', 'en', 'accumulate') | 42.1 | 38.7 | 37.7 | 36.6 | 35.4 | 34.3 |
| ('A', 'en', 'replace')    | 42.1 | 31.3 | 22   | 15.7 | 13.1 | 11.9 |
| ('A', 'hi', 'accumulate') | 20.5 | 18.9 | 17.5 | 15.9 | 15   | 14.3 |
| ('A', 'hi', 'replace')    | 20.5 |  4.7 |  2.2 |  2.1 |  2.1 |  2.1 |
| ('A', 'mr', 'accumulate') | 14.1 | 13.6 | 13   | 12.6 | 12.1 | 11.6 |
| ('A', 'mr', 'replace')    | 14.1 |  2.2 |  1.6 |  1.6 |  1.6 |  1.6 |
| ('A', 'te', 'accumulate') |  8.8 |  8.8 |  8.8 |  8.8 |  8.8 |  8.7 |
| ('A', 'te', 'replace')    |  8.8 |  0.9 |  1   |  1.1 |  1.1 |  1.1 |
| ('B', 'en', 'accumulate') | 39.3 | 32.4 | 30.6 | 30.6 | 29.9 | 29   |
| ('B', 'en', 'replace')    | 39.3 | 27.8 | 23.3 | 21.2 | 19.7 | 18.7 |
| ('B', 'hi', 'accumulate') | 43.3 | 35   | 30.3 | 29.3 | 28.2 | 26.5 |
| ('B', 'hi', 'replace')    | 43.3 | 28.8 | 24.3 | 20.7 | 17.6 | 15.8 |
| ('B', 'mr', 'accumulate') | 27.4 | 22.4 | 20.3 | 20.3 | 18.6 | 18.1 |
| ('B', 'mr', 'replace')    | 27.4 | 19.5 | 15.2 | 12.5 | 10.9 |  9.3 |
| ('B', 'te', 'accumulate') | 27.5 | 22.7 | 21.7 | 20.3 | 20   | 19.9 |
| ('B', 'te', 'replace')    | 27.5 | 18.9 | 14.4 | 13.1 | 13   | 13.5 |

## Ablations: collapse rate of bpc_eval, Replace, seed 0

| setting   | lang   |   temperature | filter   |   prompt_words |   budget |   max_new_tokens |   vocab |   collapse_rate |
|:----------|:-------|--------------:|:---------|---------------:|---------:|-----------------:|--------:|----------------:|
| A         | en     |           0.7 | none     |             16 |  2000000 |              128 |     nan |          0.0262 |
| A         | en     |           1   | clean    |             16 |  2000000 |              128 |     nan |          0.0232 |
| A         | en     |           1   | none     |             16 |  2000000 |              128 |     nan |          0.0288 |
| A         | hi     |           0.7 | none     |             16 |  2000000 |              128 |     nan |          0.0756 |
| A         | hi     |           1   | clean    |             16 |  2000000 |              128 |     nan |          0.1122 |
| A         | hi     |           1   | none     |             16 |  2000000 |              128 |     nan |          0.1085 |
| A         | hi     |           1   | none     |             16 |  2000000 |              480 |     nan |          0.0597 |
| A         | mr     |           1   | none     |             16 |  2000000 |              128 |     nan |          0.1129 |
| A         | te     |           1   | none     |             16 |  2000000 |             1150 |     nan |          0.0454 |
| A         | te     |           1   | none     |             16 |  2000000 |              128 |     nan |          0.1465 |
| B         | en     |           1   | none     |             16 |  1000000 |              128 |   16000 |          0.0317 |
| B         | en     |           1   | none     |             16 |  2000000 |              128 |   16000 |          0.0492 |
| B         | en     |           1   | none     |              8 |  2000000 |              128 |   16000 |          0.0486 |
| B         | hi     |           1   | none     |             16 |  1000000 |              128 |   16000 |          0.0324 |
| B         | hi     |           1   | none     |             16 |  2000000 |              128 |   16000 |          0.0491 |
| B         | hi     |           1   | none     |              8 |  2000000 |              128 |   16000 |          0.0484 |
| B         | hi     |           1   | none     |             16 |  2000000 |              128 |   32000 |          0.0473 |
| B         | hi     |           1   | none     |             16 |  2000000 |              128 |    8000 |          0.0451 |
| B         | mr     |           1   | none     |             16 |  2000000 |              128 |   16000 |          0.0409 |
| B         | te     |           1   | none     |             16 |  2000000 |              128 |   16000 |          0.0499 |
| B         | te     |           1   | none     |             16 |  2000000 |              128 |   32000 |          0.0473 |
| B         | te     |           1   | none     |             16 |  2000000 |              128 |    8000 |          0.0472 |
