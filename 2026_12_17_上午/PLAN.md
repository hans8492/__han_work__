# PLAN：模型參數與超參數教學素材

> 依據 `SPEC.md` 制定。實作由 `opencode` 執行，Supervisor 負責驗收。

## 階段 1：講義（Markdown）
- [x] 建立 `model_parameters_講義.md` 骨架（SPEC 第 4 節 11 個章節標題）
- [x] 撰寫概念章節：學習目標、模型參數、超參數、比較表、生活比喻
- [x] 撰寫進階章節：欠擬合／過擬合與偏差-變異權衡、調參方法與交叉驗證
- [x] 撰寫附錄章節：超參數速查表、常見錯誤、小結、課後練習題（附參考答案）
- [x] 標註每章對應的 notebook 段落

## 階段 2：實作 Notebook
- [x] 建立 `model_parameters_實作.ipynb`，完成環境準備與中文字型設定
- [x] 實作「觀察模型參數」（LinearRegression 的 `coef_`、`intercept_` 與擬合圖）
- [x] 實作「觀察超參數」（`get_params()`）
- [x] 實作 KNN `n_neighbors` 實驗與折線圖
- [x] 實作決策樹 `max_depth` 實驗，標示欠擬合／過擬合
- [x] 實作 Ridge `alpha` 係數壓縮示範（選做）
- [x] 實作 Pipeline + GridSearchCV 與 RandomizedSearchCV
- [x] 撰寫小結與練習題 cell

## 階段 3：驗證與驗收
- [x] 以 `uv run jupyter nbconvert --to notebook --execute` 確認 notebook 全部可執行
- [x] Supervisor 依 SPEC 第 6 節評分（≥90 通過，最多 3 輪改進）
- [x] 更新 `PLAN.md` 與 `tasks.md` 完成狀態

## 驗收紀錄
- [x] 第 1 輪：87 分（未通過）— 決策樹實驗未呈現過擬合、RandomizedSearchCV 寫死錯誤結論、樹模型搭配 StandardScaler 未說明、講義語句不通
- [x] 第 2 輪：94 分（通過）— 改用含 10% 標籤雜訊的合成資料呈現過擬合（深度 4 測試 0.787 峰值 → 深度 10+ 降至 0.720）、搜尋比較改為動態輸出且如實說明、補上縮放說明
