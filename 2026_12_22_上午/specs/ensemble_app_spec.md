# 子任務規格：集成學習 Streamlit 互動介面

## 目標

讓學生不用寫程式，靠調整參數就能看懂集成學習為什麼有效、各方法有何不同。

## 交付檔案

- `2026_12_22_上午/ensemble_core.py`：純計算邏輯，不可匯入 Streamlit。
- `2026_12_22_上午/ensemble_app.py`：介面，從 `ensemble_core` 匯入邏輯。

啟動指令：`uv run streamlit run 2026_12_22_上午/ensemble_app.py`

## `ensemble_core.py` 介面

| 函式 | 行為 |
|---|---|
| `majority_vote_accuracy(n_voters: int, p: float) -> float` | n 個獨立投票者的多數決正確率。n 必須是正奇數、p 介於 0 與 1，否則拋出 `ValueError` |
| `make_moons_data(n_samples=500, noise=0.3, seed=42)` | 回傳 `(X, y)` |
| `build_model(name: str, n_estimators=100, max_depth=None, seed=42)` | 依名稱回傳尚未訓練的模型；名稱不存在時拋出 `ValueError` |
| `compare_models(X, y, seed=42) -> pandas.DataFrame` | 5 折交叉驗證，欄位為 `模型`、`平均準確率`、`標準差`，依平均準確率由高到低排序 |

模型名稱固定為：`單棵決策樹`、`邏輯迴歸`、`KNN`、`Bagging`、`隨機森林`、`AdaBoost`、`Gradient Boosting`、`Voting`、`Stacking`。

- `max_depth` 用於單棵決策樹、Bagging、隨機森林；AdaBoost 固定使用深度 1 的樹樁，Gradient Boosting 未指定時使用深度 3。
- `n_estimators` 用於 Bagging、隨機森林、AdaBoost、Gradient Boosting。
- Voting（軟投票）與 Stacking 的基礎模型是單棵決策樹、邏輯迴歸、KNN。

## 介面

用 `st.segmented_control`（`key="section"`）切換四個區塊，每次只執行選到的區塊：

| 區塊 | 內容 |
|---|---|
| `群眾的智慧` | 滑桿 `voters`（1–101，只能是奇數）與 `voter_p`（0.30–0.90）；顯示多數決正確率、與單一投票者的差異，以及人數對正確率的折線圖；p < 0.5 時提醒人越多越糟 |
| `決策邊界` | 選擇集成方法 `method`；依方法顯示適用的 `n_estimators`（1–200）與 `max_depth`（1–15）；滑桿 `noise`（0.10–0.50）。左邊是單棵決策樹、右邊是所選方法，並列決策邊界、訓練與測試準確率 |
| `樹的數量` | 在雙月形資料上，呈現隨機森林、AdaBoost 的測試準確率隨樹的數量變化的折線圖 |
| `真實資料比較` | 用乳癌資料比較 9 個模型，呈現平均與標準差的圖表和表格，並說明邏輯迴歸與集成表現相近 |

每個區塊都要有：一句話說明在看什麼、操作建議，以及「觀察重點」。觀察重點若提到數值或優劣，必須依目前結果動態產生，不可寫死。

## 技術要求

- 圖表使用 Altair；不使用自訂 CSS 或已棄用的 `use_container_width`。
- 耗時計算使用 `st.cache_data`，並設定合理的 `max_entries`。
- 所有互動元件都設定固定的 `key`，圖表提供 `alt`。
- 不支援的參數不要顯示，例如選 Voting 時不顯示樹的數量。
- 圖表不只靠顏色區分類別。

## 驗收標準

| 編號 | 條件 |
|---|---|
| S1 | App 可啟動，四個區塊切換都沒有例外，伺服器主控台沒有警告或錯誤 |
| S2 | `majority_vote_accuracy(11, 0.6)` 約 0.753、`(11, 0.4)` 約 0.247；偶數、0、負數與超出範圍的 p 都拋出 `ValueError` |
| S3 | 9 個模型都能用 `build_model` 建立、訓練與預測，參數確實生效；未知名稱拋出 `ValueError` |
| S4 | `compare_models` 的欄位、排序正確，結果可重現，且縮放沒有資料洩漏 |
| S5 | 「決策邊界」每一種方法、每個滑桿的最小值與最大值都能正常執行 |
| S6 | 調整參數後，數值、圖表與觀察重點一致更新 |
| S7 | 單次互動 5 秒內完成；乳癌比較首次 60 秒內完成，再次進入使用快取 |
| S8 | `ensemble_core.py` 沒有匯入 Streamlit，註解使用繁體中文 |
| S9 | 介面文字能讓初學者看懂，沒有宣稱集成一定最好 |
| S10 | 只新增兩個交付檔案，不新增套件，不留下暫存檔 |
