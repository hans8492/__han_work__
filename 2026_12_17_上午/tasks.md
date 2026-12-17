# tasks：模型參數與超參數教學素材

> 依據 `PLAN.md` 拆解。執行者：`opencode`；驗收者：Supervisor。

## T1 講義
- [x] T1-1 建立 `2026_12_17_上午/model_parameters_講義.md`，含 SPEC 第 4 節全部章節標題
- [x] T1-2 完成「學習目標」「模型參數」「超參數」三章，含具體例子
- [x] T1-3 完成參數 vs. 超參數比較表（至少 5 個比較面向）與生活比喻
- [x] T1-4 完成「超參數如何影響模型」（欠擬合／過擬合、偏差-變異權衡）
- [x] T1-5 完成「調校方法」（手動、Grid、Random、交叉驗證、訓練/驗證/測試集角色）
- [x] T1-6 完成速查表（KNN、決策樹、隨機森林、Ridge/Lasso、邏輯迴歸、SVM）
- [x] T1-7 完成常見錯誤（≥3 點）、小結、課後練習題（≥3 題附答案）
- [x] T1-8 每章註明對應的 notebook 段落

## T2 Notebook
- [x] T2-1 建立 `2026_12_17_上午/model_parameters_實作.ipynb`；環境準備、中文字型、`random_state=42`
- [x] T2-2 LinearRegression：印出 `coef_`、`intercept_`，畫資料點與擬合線
- [x] T2-3 `get_params()` 展示超參數
- [x] T2-4 KNN：k = 1~30 訓練/測試準確率折線圖
- [x] T2-5 決策樹：max_depth = 1~15 訓練/測試分數圖，標示欠擬合與過擬合
- [x] T2-6 Ridge：不同 alpha 下的係數變化圖
- [x] T2-7 Pipeline(StandardScaler + 模型) + GridSearchCV(cv=5)，印 `best_params_`、`best_score_`，最後只評估一次測試集
- [x] T2-8 RandomizedSearchCV 簡短示範
- [x] T2-9 小結 + ≥2 個練習題 cell
- [x] T2-10 每個 code cell 前都有 markdown 說明

## T3 驗證
- [x] T3-1 `uv run jupyter nbconvert --to notebook --execute --inplace 2026_12_17_上午/model_parameters_實作.ipynb` 無錯誤
- [x] T3-2 未新增任何套件
