# Agreement with human labels

Version A includes 10 labeled pairs. Meaning kept is positive.

| Predictor | TP | FP | FN | TN | Accuracy | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Judge | 4 | 0 | 0 | 6 | 100.0% | 100.0% | 100.0% |
| Cosine ≥ 0.85 | 4 | 2 | 0 | 4 | 80.0% | 66.7% | 100.0% |

**Judge** agreed more often with the human labels on this sample.

![Confusion matrices](confusion.png)

## ID mapping

The join uses human IDs. When A.csv lacks IDs, the script matches original and final texts to completed log entries and assigns IDs in memory.

| ID | Text | Noise | Level |
|---|---|---|---:|
| 1 | t1.txt | none | 0% |
| 2 | t1.txt | word | 40% |
| 3 | t1.txt | char | 40% |
| 4 | t4.txt | word | 40% |
| 5 | t2.txt | none | 0% |
| 6 | t2.txt | char | 40% |
| 7 | t4.txt | word | 20% |
| 8 | t2.txt | char | 20% |
| 9 | t2.txt | word | 20% |
| 10 | t3.txt | char | 20% |
