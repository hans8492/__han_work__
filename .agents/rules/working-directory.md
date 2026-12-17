---
trigger: always_on
---

# 工作目錄規則

- 目前的工作目錄是專案根目錄底下的 `2026_12_17_上午/`。
- 新建立的程式、筆記與練習檔案，一律放在 `2026_12_17_上午/` 資料夾內。
- 讀取、修改或執行檔案時，若未指定路徑，預設以 `2026_12_17_上午/` 為基準。
- 執行 Python 程式時使用 `uv run`，例如：`uv run 2026_12_17_上午/xxx.py`。

# SDD 開發規範

進行專案或功能開發時，必須遵守 SDD（Supervisor 模式）開發流程，完整規則請見同資料夾的 [`sdd-supervisor-workflow.md`](./sdd-supervisor-workflow.md)。
