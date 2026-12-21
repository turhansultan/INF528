## Indexing

| query           | plan before                  | plan after         |   db hits before |   db hits after | db hits saved   |   avg ms before |   avg ms after |
|:----------------|:-----------------------------|:-------------------|-----------------:|----------------:|:----------------|----------------:|---------------:|
| Entity lookup   | NodeByLabelScan              | NodeIndexSeek      |               96 |               3 | 97%             |           1.567 |          1.533 |
| Relationship    | DirectedRelationshipTypeScan | NodeIndexSeek      |               34 |              20 | 41%             |           1.933 |          1.9   |
| Listing         | NodeByLabelScan              | NodeByLabelScan    |               47 |              47 | 0%              |           1.8   |          1.767 |
| Path (5 hops)   | NodeByLabelScan              | MultiNodeIndexSeek |              447 |             261 | 42%             |           2.5   |          1.867 |
| Comparison      | DirectedRelationshipTypeScan | NodeIndexSeek      |               62 |              11 | 82%             |           1.933 |          1.6   |
| Events by year  | NodeByLabelScan              | NodeIndexSeek      |               31 |              11 | 65%             |           1.533 |          1.533 |
| Class instances | NodeByLabelScan              | NodeIndexSeek      |               71 |              50 | 30%             |           1.6   |          1.533 |
| TOTAL           |                              |                    |              788 |             403 | 49%             |          12.866 |         11.733 |

## Schema pruning

| metric                           | full schema   | pruned schema   |
|:---------------------------------|:--------------|:----------------|
| schema tokens (avg per question) | 1994          | 527.9           |
| Text2Cypher prompt tokens (avg)  | 2535.7        | 1069.6          |
| Text2Cypher latency s (avg)      | 1.46          | 0.7             |
| Text2Cypher latency s (median)   | 0.83          | 0.67            |
| accuracy                         | 93%           | 93%             |
| queries needing a retry          | 0             | 0               |

| id   | type               | pruning mode   |   tokens full |   tokens pruned |   sec full |   sec pruned | correct full   | correct pruned   |
|:-----|:-------------------|:---------------|--------------:|----------------:|-----------:|-------------:|:---------------|:-----------------|
| E1   | Entity information | pruned-entity  |          2530 |             987 |      0.827 |        0.681 | True           | True             |
| E2   | Entity information | pruned         |          2533 |            1126 |      2.197 |        0.711 | True           | True             |
| E3   | Entity information | pruned         |          2540 |            1121 |      0.719 |        0.578 | True           | True             |
| R1   | Relationship       | pruned         |          2532 |             988 |      0.811 |        0.557 | True           | True             |
| R2   | Relationship       | pruned         |          2537 |             981 |      2.575 |        0.577 | True           | True             |
| R3   | Relationship       | pruned-path    |          2542 |            1082 |      3.922 |        0.691 | False          | False            |
| P1   | Path-finding       | pruned-path    |          2536 |            1056 |      4.085 |        0.639 | True           | True             |
| P2   | Path-finding       | pruned-path    |          2537 |            1057 |      0.795 |        0.674 | True           | True             |
| P3   | Path-finding       | pruned-path    |          2536 |            1056 |      1.031 |        0.666 | True           | True             |
| L1   | Listing            | pruned         |          2540 |            1133 |      0.883 |        0.537 | True           | True             |
| L2   | Listing            | pruned         |          2533 |            1266 |      0.712 |        0.824 | True           | True             |
| L3   | Listing            | pruned         |          2533 |            1037 |      1.369 |        0.846 | True           | True             |
| C1   | Comparison         | pruned         |          2535 |            1066 |      0.611 |        0.709 | True           | True             |
| C2   | Comparison         | pruned         |          2537 |             937 |      0.67  |        0.638 | True           | True             |
| C3   | Comparison         | pruned         |          2535 |            1151 |      0.734 |        1.19  | True           | True             |