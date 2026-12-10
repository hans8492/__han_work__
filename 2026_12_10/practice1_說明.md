# practice1.ipynb 程式碼逐行說明

> 對應檔案：`2026_12_10/practice1.ipynb`（共 4 個程式格）

## 目錄

- [第 1 格：設定中文字型](#第-1-格設定中文字型)
- [第 2 格：讀取資料與切分特徵](#第-2-格讀取資料與切分特徵)
- [第 3 格：一般抽樣 vs 分層抽樣](#第-3-格一般抽樣-vs-分層抽樣)
- [第 4 格：繪製違約率對比圖](#第-4-格繪製違約率對比圖)

---

## 第 1 格：設定中文字型

```python
# --- 設定 Matplotlib / Seaborn 中文字型支援（Mac / Windows / Colab 通用）---
```
註解，說明這格的目的：讓 Matplotlib / Seaborn 畫圖時能正確顯示中文，並盡量跨平台通用。

```python
import glob
```
匯入 **glob** 模組。它可以依「萬用字元模式」尋找檔案，例如 `*.ttf` 找出所有 TrueType 字型檔。

```python
import os
```
匯入 **os** 模組，主要用來處理檔案路徑（組合路徑、取得資料夾位置）。

```python
import mplfonts
```
匯入 **mplfonts** 套件。它是一個幫 Matplotlib 準備好中文字型的工具包，裡面附帶了字型檔。

```python
from matplotlib import font_manager
```
從 Matplotlib 匯入 **font_manager**（字型管理模組）。它的 `fontManager.addfont()` 可以把字型檔註冊給 Matplotlib 使用。

```python
import matplotlib.pyplot as plt
```
匯入 **Matplotlib** 的繪圖模組，別名 `plt`。用來畫各種圖表。

```python
import seaborn as sns
```
匯入 **Seaborn**，別名 `sns`。建構在 Matplotlib 上的進階統計繪圖套件。

```python
from mplfonts import use_font
```
從 mplfonts 匯入 `use_font` 函式。它會一次幫你設定好 Matplotlib 使用的字型家族。

```python
for f in glob.glob(os.path.join(os.path.dirname(mplfonts.__file__), "fonts", "*.[ot]tf")):
```
逐一處理 mplfonts 套件內附的字型檔。拆開看：
- `mplfonts.__file__`：mplfonts 套件主程式所在的路徑
- `os.path.dirname(...)`：取它所在的資料夾
- `os.path.join(..., "fonts", "*.[ot]tf")`：組出「`fonts` 資料夾下所有 `.ttf` 或 `.otf` 檔」的搜尋模式
- `glob.glob(...)`：依模式找出所有符合的檔案，回傳清單
- `for f in ...`：一個一個取出檔案路徑，存到變數 `f`

```python
    font_manager.fontManager.addfont(f)
```
迴圈內的縮排敘述：把每個找到的字型檔 `f` 註冊到 Matplotlib 的字型管理員，之後畫圖才找得到這些字型。

```python
use_font("Noto Sans CJK SC")
```
把 Matplotlib 的預設字型設為 **Noto Sans CJK SC**（思源黑體，支援中日韓文字，所以繁體中文也能正常顯示）。

```python
plt.rcParams['axes.unicode_minus'] = False
```
設定 `axes.unicode_minus` 為 `False`，讓圖表座標軸的**負號**用一般減號顯示。若不設定，中文字型有時會把負號畫成方塊（豆腐字）。

```python
print("繁體中文字型已成功載入！")
```
印出成功訊息，確認設定完成。

---

## 第 2 格：讀取資料與切分特徵

### 匯入套件

```python
import pandas as pd
```
匯入 **pandas** 套件，並給它一個簡短別名 `pd`。pandas 主要用來處理表格資料（像 Excel 表格），例如讀 CSV、篩選欄位、統計。

```python
import numpy as np
```
匯入 **NumPy**，別名 `np`。它是數值運算的基礎套件（陣列、數學函式）。這格其實沒直接用到，通常是為了後面建模或數值處理先匯入。

```python
import matplotlib.pyplot as plt
```
匯入 **Matplotlib** 的繪圖模組，別名 `plt`。用來畫各種圖表（折線圖、散佈圖等）。

```python
import seaborn as sns
```
匯入 **Seaborn**，別名 `sns`。它是建構在 Matplotlib 上的進階繪圖套件，畫統計圖更漂亮、更方便。

```python
from sklearn.model_selection import train_test_split
```
從 **scikit-learn**（機器學習套件）的 `model_selection` 模組中，只匯入 `train_test_split` 這個函式。它的用途是把資料隨機切成「訓練集」和「測試集」。這行在這格還沒使用，是為後面的步驟準備。

### 讀取資料

```python
# 讀取繁體中文客戶違約資料
```
註解（`#` 開頭），Python 不會執行，只是給人看的說明。

```python
df = pd.read_csv('客戶違約資料集.csv')
```
用 `pd.read_csv()` 讀取同資料夾下的 CSV 檔，結果存到變數 `df`（dataframe，資料表）。之後 `df` 就代表整張表。

```python
print("=== 資料集摘要 ===")
```
在畫面印出標題文字，方便閱讀輸出。

```python
print(df.head())
```
`df.head()` 取出表格的**前 5 筆資料**（預設 5 筆），再用 `print` 印出來，讓你快速檢查資料長相與欄位。

### 切分特徵與標籤

```python
X = df[['年齡', '年收入_萬元', '信用評分']]
```
從 `df` 中挑出三個欄位，組成「特徵資料」`X`（要拿來預測的輸入）。
注意 `df[[...]]` 是**雙中括號**：外層是索引、內層是欄位名稱清單，所以結果仍是一個表格（DataFrame），不是單一欄位。

```python
y = df['是否違約']
```
挑出「是否違約」這一欄當作「標籤」`y`（要預測的答案）。單一中括號代表取出一個欄位（Series）。

> 機器學習的慣例：`X` 是特徵（大寫），`y` 是答案（小寫）。

### 輸出摘要

```python
print(f"\n原始資料總筆數: {len(df)}")
```
`f"..."` 是 f-string，可以把變數值塞進字串裡。
`\n` 是先換一行（讓輸出跟上面的表格分開）。
`len(df)` 回傳資料表有幾列，也就是總筆數。

```python
print("原始標籤分佈比例：")
```
印出提示文字。

```python
print(y.value_counts(normalize=True).map('{:.1%}'.format))
```
這行比較長，拆開看：

| 部分 | 作用 |
|---|---|
| `y.value_counts()` | 統計每個標籤值（正常 / 違約）各出現幾次 |
| `normalize=True` | 改成**比例**而不是次數（加總為 1） |
| `.map('{:.1%}'.format)` | 把每個比例格式化成百分比，小數點後 1 位，例如 `0.85` → `85.0%` |
| `print(...)` | 印出結果 |

### 整格流程總結

讀資料 → 看前 5 筆 → 把欄位分成特徵 `X` 與答案 `y` → 印出總筆數與違約比例。

從輸出可以看到：共 **100 筆**，其中 **正常 85%**、**違約 15%**，屬於「類別不平衡」的資料，之後建模時要特別注意。

---

## 第 3 格：一般抽樣 vs 分層抽樣

```python
# 1. 一般隨機抽樣 vs 分層抽樣
```
註解，標示這格要比較兩種抽樣方式。

```python
# 一般隨機抽樣
```
註解，說明接下來是「一般隨機抽樣」。

```python
X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(X, y, test_size=0.2, random_state=321)
```
用 `train_test_split` 把資料切成訓練集與測試集，並用四個變數接住回傳值：
- `X_train_r`、`y_train_r`：訓練用的特徵與答案
- `X_test_r`、`y_test_r`：測試用的特徵與答案
- 名稱結尾的 `_r` 代表 random（一般隨機抽樣）
- `test_size=0.2`：測試集佔 20%（100 筆中約 20 筆）
- `random_state=321`：固定亂數種子，讓每次執行切出來的結果都一樣（可重現）

```python
# 分層抽樣 (stratify=y)
```
註解，說明接下來是「分層抽樣」。

```python
X_train_s, X_test_s, y_train_s, y_test_s = train_test_split(X, y, test_size=0.2, random_state=123, stratify=y)
```
同樣切分資料，但多了 `stratify=y`：
- 結尾 `_s` 代表 stratified（分層抽樣）
- `stratify=y`：切分時**依照標籤 `y` 的比例分層**，讓訓練集與測試集中「正常 / 違約」的比例都和原始資料一致
- `random_state=123`：另一組固定種子（與上面不同，用來呈現不同抽樣結果）

```python
# 計算違約比例
```
註解，說明接下來要計算各資料集的違約比例。

```python
r_test_ratio = np.mean(y_test_r == '違約')
```
`y_test_r == '違約'` 會產生一串 True / False（是違約就 True）。
`np.mean()` 對這串布林值取平均（True 視為 1、False 視為 0），結果就是**違約比例**，存到 `r_test_ratio`（一般隨機抽樣的測試集）。

```python
s_test_ratio = np.mean(y_test_s == '違約')
```
同樣算法，計算**分層抽樣**測試集的違約比例，存到 `s_test_ratio`。

```python
orig_ratio = np.mean(y == '違約')
```
計算**原始母體**（全部 100 筆）的違約比例，存到 `orig_ratio`，當作比較基準。

```python
print("=== 違約樣本比例對照 ===")
```
印出標題。

```python
print(f"原始母體違約比例:   {orig_ratio:.1%}")
```
用 f-string 印出母體違約比例。`:.1%` 表示格式化成百分比、小數 1 位（例如 `15.0%`）。

```python
print(f"隨機抽樣測試集違約: {r_test_ratio:.1%} (產生抽樣偏差)")
```
印出一般隨機抽樣測試集的違約比例，並附註這可能產生抽樣偏差。

```python
print(f"分層抽樣測試集違約: {s_test_ratio:.1%} (精準吻合母體)")
```
印出分層抽樣測試集的違約比例，說明它會貼近母體比例。

### 整格流程總結

用同一份資料、不同種子做兩種切分（一般 vs 分層），再分別計算測試集的違約比例，最後和母體比較。

輸出顯示：
- 母體違約 **15.0%**
- 一般隨機抽樣測試集 **10.0%**（抽樣偏差）
- 分層抽樣測試集 **15.0%**（與母體一致）

原因：100 筆中違約只有 15 筆，隨機切 20 筆測試集時，可能只抽到 2 筆違約（2/20 = 10%）。`stratify=y` 會確保測試集維持 15% 的違約比例。

---

## 第 4 格：繪製違約率對比圖

```python
# 2. 繪製違約率對比長條圖
```
註解，標示這格要畫長條圖。

```python
compare_df = pd.DataFrame({
    '資料集類型': ['原始母體', '隨機抽樣測試集', '分層抽樣測試集'],
    '違約比例': [orig_ratio * 100, r_test_ratio * 100, s_test_ratio * 100]
})
```
建立一個新的資料表 `compare_df`，用來畫圖。傳入字典代表「欄位名稱 → 資料」：
- `資料集類型`：三個類別名稱
- `違約比例`：對應的三個比例值，`* 100` 是為了換成百分比數字（例如 `0.15 → 15`）

```python
plt.figure(figsize=(7, 4))
```
開一張新畫布，`figsize=(7, 4)` 表示寬 7 吋、高 4 吋。

```python
ax = sns.barplot(data=compare_df, x='資料集類型', y='違約比例', hue='資料集類型', palette='Blues_d', legend=False)
```
用 Seaborn 畫長條圖：
- `data=compare_df`：資料來源
- `x='資料集類型'`：X 軸放類別名稱
- `y='違約比例'`：Y 軸放比例數值（長條高度）
- `hue='資料集類型'`：每個類別用不同顏色
- `palette='Blues_d'`：使用藍色系配色（`_d` 表示較深）
- `legend=False`：不顯示圖例（因為 X 軸已經有類別名稱，圖例會重複）
- `ax = ...`：把回傳的 Axes 物件存起來（本格之後沒用到，但保留也無妨）

```python
plt.title('抽樣方式對測試集類別分佈之影響', fontsize=14, pad=12)
```
設定圖表標題，`fontsize=14` 字級、`pad=12` 標題與圖之間的間距。

```python
plt.ylabel('違約樣本比例 (%)', fontsize=12)
```
設定 Y 軸名稱與字級。

```python
plt.axhline(orig_ratio * 100, color='red', linestyle='--', label=f'母體基準線 ({orig_ratio:.1%})')
```
畫一條**水平參考線**：
- `orig_ratio * 100`：線的高度（母體違約百分比）
- `color='red'`：紅色
- `linestyle='--'`：虛線
- `label=...`：圖例文字，顯示母體基準線與其百分比

```python
plt.legend()
```
顯示圖例（把上面設定的「母體基準線」標出來）。

```python
plt.tight_layout()
```
自動調整排版，避免標題、軸標籤被裁切或重疊。

```python
plt.show()
```
把圖表顯示出來。

```python
print("💡 觀念總結：在分類不平衡情境中，務必啟用 stratify=y 保持分佈一致性！")
```
印出重點結論：資料類別不平衡時，切分資料要加 `stratify=y`，讓訓練集與測試集的類別比例和母體一致。

### 整格流程總結

把三種違約比例整理成表格 → 畫長條圖 → 加一條紅色虛線當母體基準 → 顯示圖表並印出結論。

---

## 整體重點

| 格 | 主題 | 重點 |
|---|---|---|
| 1 | 中文字型設定 | 註冊 mplfonts 字型、設定 Noto Sans CJK SC、修正負號顯示 |
| 2 | 讀取資料 | 讀 CSV、定義特徵 `X` 與標籤 `y`、查看類別比例 |
| 3 | 抽樣比較 | 一般抽樣 vs `stratify=y` 分層抽樣 |
| 4 | 視覺化 | 長條圖呈現三種違約比例，並用基準線對照 |

**核心觀念**：本資料違約僅 15%（類別不平衡），隨機切分容易造成測試集比例偏差，使用 `stratify=y` 可確保分佈一致。
