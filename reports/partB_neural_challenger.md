# Part B, Stage 3 - neural-network challenger (training log)

Stopped at epoch 21; best epoch 13 (validation PR-AUC 0.2763). Chosen threshold 0.66.

|epoch|train\_loss|val\_loss|val\_pr\_auc|lr|
|-:|-:|-:|-:|-:|
|1|1.3679|1.2288|0.1574|0.001|
|2|1.1873|1.154|0.2013|0.001|
|3|1.127|1.1236|0.2192|0.001|
|4|1.0903|1.1034|0.2396|0.001|
|5|1.0613|1.0896|0.2498|0.001|
|6|1.0387|1.0747|0.2614|0.001|
|7|1.0196|1.0719|0.2622|0.001|
|8|1.001|1.0722|0.2648|0.001|
|9|0.9849|1.0702|0.2689|0.001|
|10|0.9706|1.0691|0.2676|0.001|
|11|0.9669|1.0654|0.2723|0.001|
|12|0.9499|1.0755|0.2708|0.001|
|13|0.932|1.0746|0.2763|0.001|
|14|0.9199|1.0835|0.267|0.001|
|15|0.9078|1.0861|0.2707|0.001|
|16|0.9011|1.0853|0.2717|0.001|
|17|0.8866|1.0913|0.2724|0.001|
|18|0.8696|1.0954|0.265|0.0005|
|19|0.8608|1.1005|0.2716|0.0005|
|20|0.8577|1.1034|0.2688|0.0005|
|21|0.8579|1.1079|0.2625|0.0005|





## Comparison on the test set (task 21)



Logistic regression numbers are from the Stage 2 evaluation at threshold 0.12. Neural-network numbers are from this run at threshold 0.66 (chosen on validation predictions).



| Model | Test PR-AUC | Recall | Precision | Cost INR per 1,000 |

| --- | --- | --- | --- | --- |

| Logistic regression (Stage 2, served) | 0.3304 | 0.541 | 0.246 | 5242.5 |

| Neural network (Stage 3) | 0.2925 | 0.529 | 0.249 | 5286.4 |



**Recommendation (## Recommendation**



**Logistic regression achieves a higher test PR-AUC (0.330 against 0.293) and a marginally lower expected cost (INR 5,242.5 against INR 5,286.4 per 1,000 orders). The cost difference is small, so the accuracy case rests mainly on PR-AUC. Interpretability favours the logistic model, because its coefficients and SHAP values explain each prediction, while the network has no comparable explanation. The logistic model is also a small set of weights that runs instantly on a CPU, whereas the network needs a framework and more memory. I recommend serving the logistic regression model and keeping the network as a challenger, to be re-compared when more data or richer features are available.):** cover accuracy, interpretability and operating cost, then state which model to serve and why.

