---
trigger: always_on
description: "依台北標準時間決定目前工作目錄"
---

- 目前的工作目錄依**台北標準時間（UTC+8）**自動決定，名稱格式為 `年_月_日_上午` 或 `年_月_日_下午`（例如 `2026_12_22_上午`），位於專案根目錄底下。
  - 00:00–11:59 為「上午」，12:00–23:59 為「下午」；月、日固定兩位數。
  - 每次開始新任務時，先執行以下 PowerShell 指令取得名稱，不可憑印象猜測日期：

    ```powershell
    $t = [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTime]::UtcNow, 'Taipei Standard Time'); $t.ToString('yyyy_MM_dd_') + $(if ($t.Hour -lt 12) { '上午' } else { '下午' })
    ```

  - 資料夾不存在時，在需要建立檔案時才建立。
  - 同一個任務進行中跨過中午或午夜時，繼續使用開始時的資料夾。
  - 使用者或派工訊息明確指定資料夾時，以指定的為準。
- SDD 開發流程請遵守以下檔案：

@../../.agents/rules/sdd-supervisor-workflow.md
