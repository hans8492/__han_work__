# 專案套件清單 (Requirements)

本文件與 `pyproject.toml` 及 `uv` 虛擬環境保持同步（Python `>=3.12`）。

## 主要相依套件 (`[project.dependencies]`)

| 套件名稱 | `pyproject.toml` 規格 | 目前安裝版本 | 用途說明 |
| :--- | :--- | :--- | :--- |
| `matplotlib` | `>=3.11.2` | `3.11.2` | 繪製折線圖、散佈圖等資料視覺化圖表 |
| `mplfonts` | `>=0.0.11` | `0.0.11` | 為 matplotlib 提供中文字型（如 Noto Sans TC），避免圖表中文變方框 |
| `numpy` | `>=2.5.5` | `2.5.5` | 數值運算與陣列處理 |
| `pandas` | `>=3.1.2` | `3.1.2` | 表格資料（DataFrame）讀取、整理與分析 |
| `scikit-learn` | `>=1.10.0` | `1.10.0` | 機器學習資料前處理、模型訓練、超參數調校與評估指標計算 |
| `seaborn` | `>=0.13.2` | `0.13.2` | 基於 matplotlib 的統計圖表與佈景主題 |
| `streamlit` | `>=1.67.0` | `1.67.0` | 互動式網頁應用程式與資料儀表板框架 |

## 開發相依套件 (`[dependency-groups.dev]`)

| 套件名稱 | `pyproject.toml` 規格 | 目前安裝版本 | 用途說明 |
| :--- | :--- | :--- | :--- |
| `basedpyright` | `>=1.40.2` | `1.40.2` | Python 靜態型別檢查工具 |
| `ipykernel` | `>=7.4.0` | `7.4.0` | Jupyter Notebook 的 Python 執行核心（kernel） |
| `jupyterlab` | `>=4.6.6` | `4.6.6` | Jupyter Notebook 編輯環境（含 `nbconvert`，可用指令執行整份 notebook） |
| `jupyterlab-lsp` | `>=5.3.0` | `5.3.0` | JupyterLab 語言伺服器擴充支援 |

## 常用環境指令

```bash
# 安裝與同步環境
uv sync

# 新增套件後請同步更新本文件
uv add <套件名稱>
```
