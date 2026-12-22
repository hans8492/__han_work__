# SPEC：規格索引

本檔只放子任務規格的連結與跨任務共用約定，細節與驗收標準寫在各子任務規格。

## 集成學習（Ensemble Learning）教材

**目標**：讓學過 pandas 與基本 scikit-learn 的初學者，能容易地了解什麼是集成學習。

**交付資料夾**：`2026_12_22_上午/`

| 順序 | 子任務 | 規格 | 交付檔案 |
|---|---|---|---|
| 1 | Notebook 細節拆解 | [ensemble_notebook_spec.md](specs/ensemble_notebook_spec.md) | `ensemble_實作.ipynb` |
| 2 | Streamlit 互動介面 | [ensemble_app_spec.md](specs/ensemble_app_spec.md) | `ensemble_app.py`、`ensemble_core.py` |
| 3 | Markdown 講義 | [ensemble_handout_spec.md](specs/ensemble_handout_spec.md) | `ensemble_講義.md` |

### 共用約定

- **語言**：繁體中文（台灣用語），專有名詞第一次出現時附英文。
- **套件**：只用專案現有套件，不新增套件；XGBoost、LightGBM 只在講義用文字介紹。
- **雙月形資料**：`make_moons(n_samples=500, noise=0.3, random_state=42)`，兩個特徵，用來畫決策邊界。
- **乳癌資料**：`load_breast_cancer()`，569 筆、30 個特徵；類別 0 是惡性（malignant）、1 是良性（benign）。
- **切分**：`train_test_split(test_size=0.3, stratify=y, random_state=42)`。
- **模型比較**：用 `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` 交叉驗證，同時呈現平均與標準差。
- **縮放**：邏輯迴歸與 KNN 必須和 `StandardScaler` 放在同一個 Pipeline，避免資料洩漏；樹模型不縮放。
- **如實呈現**：不可寫「集成一定最好」。在乳癌資料上，邏輯迴歸和最好的集成模型表現相近，必須告訴學生。
