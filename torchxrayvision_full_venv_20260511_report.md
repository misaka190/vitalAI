# Chest X-ray Vision Model Benchmark

- Generated at: 2026-05-11 13:03:32
- Dataset directory: D:\VITALAI前端
- Ground-truth rule: `IM-*.jpeg` = NORMAL, `person*.jpeg` = ABNORMAL
- Sample count: 40 per model

## Summary

| Model | Accuracy | Normal Accuracy | Abnormal Accuracy | Avg Latency (s) | Correct / Total |
| --- | --- | --- | --- | --- | --- |
| torchxrayvision:densenet121-res224-chex | 82.50% | 65.00% | 100.00% | 0.82 | 33/40 |
| torchxrayvision:densenet121-res224-nih | 62.50% | 25.00% | 100.00% | 0.66 | 25/40 |
| torchxrayvision:densenet121-res224-all | 57.50% | 15.00% | 100.00% | 2.39 | 23/40 |
| torchxrayvision:densenet121-res224-rsna | 57.50% | 25.00% | 90.00% | 2.25 | 23/40 |
| torchxrayvision:resnet50-res512-all | 52.50% | 90.00% | 15.00% | 20.24 | 21/40 |
| torchxrayvision:densenet121-res224-mimic_ch | 50.00% | 0.00% | 100.00% | 0.72 | 20/40 |
| torchxrayvision:densenet121-res224-mimic_nb | 50.00% | 0.00% | 100.00% | 0.71 | 20/40 |
| torchxrayvision:densenet121-res224-pc | 50.00% | 0.00% | 100.00% | 2.82 | 20/40 |

## Notes

- This is a small filename-labeled benchmark, not a clinical validation study.
- The tested models are general-purpose vision-language models, not specialized radiology systems.
- Any model output should be treated as experimental only.

## Error Cases

| Model | File | Truth | Prediction | Note |
| --- | --- | --- | --- | --- |
| torchxrayvision:densenet121-res224-all | IM-0115-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6394 |
| torchxrayvision:densenet121-res224-all | IM-0117-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6698 |
| torchxrayvision:densenet121-res224-all | IM-0119-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5707 |
| torchxrayvision:densenet121-res224-all | IM-0125-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.8096 |
| torchxrayvision:densenet121-res224-all | IM-0127-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7591 |
| torchxrayvision:densenet121-res224-all | IM-0128-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7275 |
| torchxrayvision:densenet121-res224-all | IM-0129-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5179 |
| torchxrayvision:densenet121-res224-all | IM-0131-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.8447 |
| torchxrayvision:densenet121-res224-all | IM-0133-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5637 |
| torchxrayvision:densenet121-res224-all | IM-0135-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5496 |
| torchxrayvision:densenet121-res224-all | IM-0137-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.8392 |
| torchxrayvision:densenet121-res224-all | IM-0141-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5158 |
| torchxrayvision:densenet121-res224-all | IM-0143-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5061 |
| torchxrayvision:densenet121-res224-all | IM-0145-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6203 |
| torchxrayvision:densenet121-res224-all | IM-0147-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5118 |
| torchxrayvision:densenet121-res224-all | IM-0149-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5159 |
| torchxrayvision:densenet121-res224-all | IM-0151-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6036 |
| torchxrayvision:densenet121-res224-chex | IM-0115-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6364 |
| torchxrayvision:densenet121-res224-chex | IM-0125-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5395 |
| torchxrayvision:densenet121-res224-chex | IM-0127-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7058 |
| torchxrayvision:densenet121-res224-chex | IM-0128-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6697 |
| torchxrayvision:densenet121-res224-chex | IM-0133-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5359 |
| torchxrayvision:densenet121-res224-chex | IM-0137-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5285 |
| torchxrayvision:densenet121-res224-chex | IM-0140-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5091 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0115-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6796 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0117-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5069 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0119-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6900 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0122-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7039 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0125-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7245 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0127-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6399 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0128-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5126 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0129-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5835 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0131-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5734 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0133-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6257 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0135-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5186 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0137-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5789 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0140-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7608 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0141-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6260 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0143-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5584 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0145-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7768 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0147-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5148 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0149-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5750 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0151-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5901 |
| torchxrayvision:densenet121-res224-mimic_ch | IM-0152-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6823 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0115-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5712 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0117-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6074 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0119-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7727 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0122-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5522 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0125-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7202 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0127-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7485 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0128-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5911 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0129-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6926 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0131-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7278 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0133-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7686 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0135-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6190 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0137-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6056 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0140-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.8602 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0141-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6192 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0143-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5817 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0145-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7035 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0147-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5017 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0149-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.7096 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0151-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6840 |
| torchxrayvision:densenet121-res224-mimic_nb | IM-0152-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5770 |
| torchxrayvision:densenet121-res224-nih | IM-0115-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5279 |
| torchxrayvision:densenet121-res224-nih | IM-0117-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5304 |
| torchxrayvision:densenet121-res224-nih | IM-0122-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5004 |
| torchxrayvision:densenet121-res224-nih | IM-0125-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5212 |
| torchxrayvision:densenet121-res224-nih | IM-0127-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5435 |
| torchxrayvision:densenet121-res224-nih | IM-0128-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5451 |
| torchxrayvision:densenet121-res224-nih | IM-0131-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5478 |
| torchxrayvision:densenet121-res224-nih | IM-0133-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5268 |
| torchxrayvision:densenet121-res224-nih | IM-0135-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5005 |
| torchxrayvision:densenet121-res224-nih | IM-0137-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5364 |
| torchxrayvision:densenet121-res224-nih | IM-0145-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5092 |
| torchxrayvision:densenet121-res224-nih | IM-0147-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5229 |
| torchxrayvision:densenet121-res224-nih | IM-0149-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5011 |
| torchxrayvision:densenet121-res224-nih | IM-0151-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5205 |
| torchxrayvision:densenet121-res224-nih | IM-0152-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Consolidation=0.5113 |
| torchxrayvision:densenet121-res224-pc | IM-0115-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6589 |
| torchxrayvision:densenet121-res224-pc | IM-0117-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6866 |
| torchxrayvision:densenet121-res224-pc | IM-0119-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5868 |
| torchxrayvision:densenet121-res224-pc | IM-0122-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6389 |
| torchxrayvision:densenet121-res224-pc | IM-0125-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.7787 |
| torchxrayvision:densenet121-res224-pc | IM-0127-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6826 |
| torchxrayvision:densenet121-res224-pc | IM-0128-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5433 |
| torchxrayvision:densenet121-res224-pc | IM-0129-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5204 |
| torchxrayvision:densenet121-res224-pc | IM-0131-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.7327 |
| torchxrayvision:densenet121-res224-pc | IM-0133-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6056 |
| torchxrayvision:densenet121-res224-pc | IM-0135-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.6010 |
| torchxrayvision:densenet121-res224-pc | IM-0137-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5864 |
| torchxrayvision:densenet121-res224-pc | IM-0140-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6418 |
| torchxrayvision:densenet121-res224-pc | IM-0141-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5079 |
| torchxrayvision:densenet121-res224-pc | IM-0143-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5037 |
| torchxrayvision:densenet121-res224-pc | IM-0145-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6261 |
| torchxrayvision:densenet121-res224-pc | IM-0147-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5267 |
| torchxrayvision:densenet121-res224-pc | IM-0149-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6238 |
| torchxrayvision:densenet121-res224-pc | IM-0151-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.8033 |
| torchxrayvision:densenet121-res224-pc | IM-0152-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6053 |
| torchxrayvision:densenet121-res224-rsna | IM-0115-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5165 |
| torchxrayvision:densenet121-res224-rsna | IM-0117-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.7050 |
| torchxrayvision:densenet121-res224-rsna | IM-0125-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5933 |
| torchxrayvision:densenet121-res224-rsna | IM-0127-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6385 |
| torchxrayvision:densenet121-res224-rsna | IM-0128-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.7859 |
| torchxrayvision:densenet121-res224-rsna | IM-0129-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.6052 |
| torchxrayvision:densenet121-res224-rsna | IM-0131-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.7499 |
| torchxrayvision:densenet121-res224-rsna | IM-0133-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5408 |
| torchxrayvision:densenet121-res224-rsna | IM-0135-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.6188 |
| torchxrayvision:densenet121-res224-rsna | IM-0137-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5209 |
| torchxrayvision:densenet121-res224-rsna | IM-0141-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5444 |
| torchxrayvision:densenet121-res224-rsna | IM-0143-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5186 |
| torchxrayvision:densenet121-res224-rsna | IM-0145-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5427 |
| torchxrayvision:densenet121-res224-rsna | IM-0147-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.5099 |
| torchxrayvision:densenet121-res224-rsna | IM-0151-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Lung Opacity=0.5511 |
| torchxrayvision:densenet121-res224-rsna | person1_bacteria_2.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Pneumonia=0.3643 |
| torchxrayvision:densenet121-res224-rsna | person3_bacteria_13.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Pneumonia=0.4839 |
| torchxrayvision:resnet50-res512-all | IM-0149-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Infiltration=0.5291 |
| torchxrayvision:resnet50-res512-all | IM-0151-0001.jpeg | NORMAL | ABNORMAL | Top abnormal pathology Pneumonia=0.8639 |
| torchxrayvision:resnet50-res512-all | person1_bacteria_1.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.1235 |
| torchxrayvision:resnet50-res512-all | person1_bacteria_2.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Pneumonia=0.3925 |
| torchxrayvision:resnet50-res512-all | person2_bacteria_3.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.1370 |
| torchxrayvision:resnet50-res512-all | person2_bacteria_4.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Pneumonia=0.0954 |
| torchxrayvision:resnet50-res512-all | person3_bacteria_11.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.3489 |
| torchxrayvision:resnet50-res512-all | person3_bacteria_12.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.4400 |
| torchxrayvision:resnet50-res512-all | person3_bacteria_13.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.3217 |
| torchxrayvision:resnet50-res512-all | person4_bacteria_14.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Consolidation=0.2180 |
| torchxrayvision:resnet50-res512-all | person5_bacteria_16.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.0226 |
| torchxrayvision:resnet50-res512-all | person5_bacteria_17.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.2013 |
| torchxrayvision:resnet50-res512-all | person5_bacteria_19.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.1793 |
| torchxrayvision:resnet50-res512-all | person6_bacteria_22.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.2361 |
| torchxrayvision:resnet50-res512-all | person7_bacteria_24.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Pneumonia=0.2442 |
| torchxrayvision:resnet50-res512-all | person7_bacteria_25.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Lung Opacity=0.4962 |
| torchxrayvision:resnet50-res512-all | person7_bacteria_28.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.2577 |
| torchxrayvision:resnet50-res512-all | person7_bacteria_29.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.1157 |
| torchxrayvision:resnet50-res512-all | person8_bacteria_37.jpeg | ABNORMAL | NORMAL | Top abnormal pathology Infiltration=0.3089 |
