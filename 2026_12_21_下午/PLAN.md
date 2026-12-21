# PLAN：密碼規則檢查函式

依據：`SPEC.md`（規則 R1–R4、驗收案例 A1–A11）

## 要建立的檔案

| 檔案 | 內容 |
|---|---|
| `2026_12_21_下午/password_checker.py` | 函式 `is_valid_password(password: str) -> bool` |
| `2026_12_21_下午/test_password_checker.py` | A1–A11 的自動化測試，每個案例各一個測試方法 |

- 只用 Python 標準函式庫，測試使用 `unittest`，不新增套件。
- 大寫、小寫與數字以 ASCII 範圍判斷，不直接使用 `isupper()`、`islower()`、`isdigit()`，因為它們會接受全形字元（A9–A11）。

## 測試指令

在專案根目錄執行：

```powershell
uv run python -m unittest discover -s 2026_12_21_下午 -v
```

預期結果：執行 11 個測試，全部通過（`OK`）。

## 階段 1：實作（負責：子代理）

- [x] **P1.1** 建立 `test_password_checker.py`（對應 A1–A11）
- [x] **P1.2** 建立 `password_checker.py`，實作 R1–R4（對應 A1–A11）
- [x] **P1.3** 執行測試指令並回報實際結果（對應 A1–A11）

## 階段 2：驗收（負責：Supervisor）

- [x] **P2.1** 重新執行測試，並以獨立測試核對結果與回傳型別（對應 A1–A11）
- [x] **P2.2** 逐一破壞 R1–R4，確認對應的測試會失敗（對應 A2、A4–A6、A8–A11）
- [x] **P2.3** 核對交付範圍並評分，未達 90 分則退回改進（對應 A1–A11）
