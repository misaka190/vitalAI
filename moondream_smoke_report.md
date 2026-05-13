# Chest X-ray Vision Model Benchmark

- Generated at: 2026-05-11 11:35:33
- Dataset directory: D:\VITALAI前端
- Ground-truth rule: `IM-*.jpeg` = NORMAL, `person*.jpeg` = ABNORMAL
- Sample count: 1 per model

## Summary

| Model | Accuracy | Normal Accuracy | Abnormal Accuracy | Avg Latency (s) | Correct / Total |
| --- | --- | --- | --- | --- | --- |
| moondream | 0.00% | 0.00% | 0.00% | - | 0/1 |

## Notes

- This is a small filename-labeled benchmark, not a clinical validation study.
- The tested models are general-purpose vision-language models, not specialized radiology systems.
- Any model output should be treated as experimental only.

## Error Cases

| Model | File | Truth | Prediction | Note |
| --- | --- | --- | --- | --- |
| moondream | IM-0115-0001.jpeg | NORMAL | ERROR | HTTPError 500 |
