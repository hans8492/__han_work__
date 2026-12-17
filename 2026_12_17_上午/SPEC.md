# SPEC：模型參數與超參數（Model Parameters & Hyperparameters）教學素材

## 1. 目標

製作一份機器學習教學素材，讓學生能：

1. 說清楚「模型參數」與「超參數」的差別（誰決定、何時決定、存在哪裡）。
2. 在 scikit-learn 中實際「看到」模型學到的參數（如 `coef_`、`intercept_`）。
3. 理解調整超參數會如何影響模型表現（欠擬合／過擬合）。
4. 會使用 `GridSearchCV` 搭配交叉驗證進行超參數調校，並知道為何不能用測試集調參。

## 2. 產出檔案（皆放在 `2026_12_17_上午/`）

| 檔案 | 說明 |
| --- | --- |
| `model_parameters_講義.md` | Markdown 講義，概念說明為主 |
| `model_parameters_實作.ipynb` | Jupyter Notebook 實作，與講義章節對應 |

## 3. 對象與風格

- 對象：已學過 pandas、特徵縮放（StandardScaler）、基本 scikit-learn 用法的初學者。
- 全部使用 **繁體中文**，專有名詞首次出現時附英文（例：超參數 Hyperparameter）。
- 語氣口語、具體，多用生活比喻；每個概念都要有「為什麼」。

## 4. 講義內容規格（`model_parameters_講義.md`）

必須包含以下章節：

1. **學習目標**：條列 3–5 點。
2. **什麼是模型參數（Model Parameters）**：定義、由資料學出來、例子（線性迴歸的權重 w 與截距 b、邏輯迴歸係數、神經網路權重、決策樹的分割點）。
3. **什麼是超參數（Hyperparameters）**：定義、由人在訓練前設定、例子（KNN 的 `n_neighbors`、決策樹的 `max_depth`、Ridge 的 `alpha`、學習率、epoch 數）。
4. **比較表**：至少比較「誰決定／何時決定／是否從資料學習／sklearn 中的位置（`coef_` 這類尾底線屬性 vs. 建構子參數）／範例」。
5. **生活比喻**：例如烤蛋糕（烤箱溫度與時間＝超參數；麵糊最後的狀態＝參數）。
6. **超參數如何影響模型**：欠擬合 vs. 過擬合、偏差-變異權衡（Bias-Variance Tradeoff）的直觀說明。
7. **超參數調校方法**：手動嘗試、Grid Search、Random Search，以及交叉驗證（Cross-Validation）；強調「訓練集／驗證集／測試集」的角色，不能用測試集調參。
8. **常見模型超參數速查表**：至少涵蓋 KNN、決策樹、隨機森林、Ridge/Lasso、邏輯迴歸、SVM。
9. **常見錯誤與注意事項**：至少 3 點（例：用測試集調參、資料洩漏、搜尋範圍過大）。
10. **小結** 與 **課後練習題**（至少 3 題，附參考答案或提示）。
11. 每章節對應 notebook 的哪一段，需註明。

## 5. Notebook 內容規格（`model_parameters_實作.ipynb`）

- 僅使用專案已安裝套件：`numpy`、`pandas`、`matplotlib`、`seaborn`、`scikit-learn`；不得新增套件。
- 資料集使用 scikit-learn 內建資料（不需下載）。
- 圖表中文需能正常顯示（使用專案已有的 `mplfonts` 或設定中文字型；若無法則圖表標題改用英文並於 markdown 說明）。
- 固定 `random_state=42`，確保結果可重現。
- 每個 code cell 前要有 markdown cell 說明「這一步在做什麼、為什麼」。

必須包含以下段落：

1. **環境準備**：匯入套件、中文字型設定。
2. **觀察模型參數**：用簡單資料訓練 `LinearRegression`，印出 `coef_`、`intercept_`，並畫出資料點與擬合直線；說明這些值是「學出來的」。
3. **觀察超參數**：印出 `model.get_params()`，說明這些是「訓練前設定的」。
4. **超參數影響實驗 1 — KNN 的 `n_neighbors`**：在分類資料（如 `load_iris` 或 `load_wine`）上，比較不同 k 的訓練／測試準確率並畫折線圖。
5. **超參數影響實驗 2 — 決策樹的 `max_depth`**：比較不同深度，畫出訓練 vs. 測試分數，指出欠擬合與過擬合區域。
6. **（選做）Ridge 的 `alpha`**：顯示 alpha 變大時係數被壓縮。
7. **GridSearchCV 調參**：使用 `Pipeline`（`StandardScaler` + 模型）搭配 `GridSearchCV`（cv=5），印出 `best_params_`、`best_score_`，最後只用一次測試集評估。
8. **RandomizedSearchCV 簡介**（可簡短示範）。
9. **小結**：整理本 notebook 學到的重點。
10. **練習題**：至少 2 題給學生動手改的 cell（例如換模型或換超參數範圍）。

## 6. 驗收標準（Supervisor 評分依據，滿分 100，≥90 通過）

| 項目 | 配分 |
| --- | --- |
| 講義涵蓋第 4 節所有章節，內容正確 | 25 |
| Notebook 涵蓋第 5 節所有必做段落 | 25 |
| Notebook 可用 `uv run jupyter nbconvert --execute` 從頭到尾執行無錯誤 | 20 |
| 概念正確、解釋清楚、繁體中文通順、有「為什麼」 | 15 |
| 講義與 notebook 章節對應、格式整齊（標題層級、程式碼區塊、表格） | 10 |
| 未新增套件、檔案放在正確資料夾、`random_state` 固定 | 5 |

## 7. 不在範圍內

- 深度學習框架（PyTorch / TensorFlow）實作。
- 進階調參工具（Optuna 等）。
