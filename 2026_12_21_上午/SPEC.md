# SPEC：學術短文〈番茄鐘工作法的理論基礎與實證效果〉

## 1. 目標

撰寫一篇繁體中文 Markdown 學術短文，以文獻評述方式回答：**番茄鐘工作法的固定間隔休息，是否有理論與實證支持？**

文章須呈現正反證據並提出有限度的結論，不是推廣文或操作教學。

## 2. 需求摘要

| 項目 | 規格 |
|---|---|
| 文體 | 學術性質的敘述性文獻評述 |
| 讀者 | 大專以上、不熟悉此主題的讀者 |
| 篇幅 | 1800–2000 字 |
| 語氣 | 客觀、正式的第三人稱書面語 |
| 引用格式 | APA 第 7 版（作者－年份制） |

## 3. 交付檔案

- `2026_12_21_上午/番茄鐘工作法學術短文.md`（UTF-8 編碼）：文章本體。
- `2026_12_21_上午/check_article.py`：改為檢查本規格，只用 Python 標準函式庫。
  - 用法：`uv run python check_article.py [文章路徑]`，省略路徑時檢查同資料夾的 `番茄鐘工作法學術短文.md`。
  - 檢查 AC1–AC5 與 AC8，逐項輸出 `PASS`／`FAIL` 與原因，並顯示實際字數。
  - 全部通過時結束碼為 0，否則為 1；輸出固定為 UTF-8，不可顯示 traceback。
- 原有的 `番茄鐘工作法入門.md` 保留，不可修改。

## 4. 文章結構

標題文字與順序固定如下：

| 順序 | 標題 | 內容要求 | 建議字數 |
|---|---|---|---|
| 1 | `# 番茄鐘工作法的理論基礎與實證效果` | 只放標題 | – |
| 2 | `## 摘要` | 目的、方法、主要發現、結論；段末另起一行列出 3–5 個關鍵詞，以 `關鍵詞：` 開頭 | 200–250 |
| 3 | `## 一、前言` | 背景、番茄鐘的定義與由來、研究問題 | 250–300 |
| 4 | `## 二、理論基礎` | 警覺遞減（vigilance decrement）、目標習慣化與資源理論的不同解釋 | 350–400 |
| 5 | `## 三、實證研究回顧` | 微休息的統合分析、番茄鐘與自主休息的比較；含 1 個 Markdown 表格 | 500–550 |
| 6 | `## 四、討論` | 研究結果為何不一致、實務意涵、研究限制 | 350–400 |
| 7 | `## 五、結論` | 直接回答研究問題，並提出未來研究方向 | 120–150 |
| 8 | `## 參考文獻` | 依第 5 節列出 6 筆，按第一作者姓氏字母排序 | 不計字數 |

表格欄位為：研究、樣本、比較條件、主要結果；須包含 Biwer 等人（2023）與 Smits 等人（2025）。

## 5. 指定文獻與可引用的發現

只能引用以下 6 筆，每筆在正文至少引用 1 次。數據與結論不可超出「可引用的發現」。

| 文獻 | 可引用的發現 |
|---|---|
| Cirillo（2018） | 番茄鐘工作法的提出者；1980 年代後期就讀大學時發展出此方法，名稱來自番茄造型的廚房計時器；以 25 分鐘工作、5 分鐘休息為一個循環 |
| Ariga 與 Lleras（2011） | 視覺警覺作業中，偶爾短暫切換到另一項作業可避免警覺遞減；作者以「目標習慣化」解釋，質疑注意力資源耗竭的觀點 |
| Helton 與 Russell（2012） | 498 名參與者；短暫切換作業未能減輕警覺遞減，各組遞減程度相當；結果支持資源理論，與目標習慣化的預期相反 |
| Albulescu 等人（2022） | 統合分析 22 個獨立樣本（N = 2335）；微休息小幅提升活力（d = .36）、降低疲勞（d = .35）；對整體表現的效果未達顯著（d = .16，p = .116），僅在認知需求較低的作業顯著；休息越長，表現提升越大 |
| Biwer 等人（2023） | 87 名荷蘭大學生與碩士生，為期 1 天；比較自主休息、24 分鐘讀書／6 分鐘休息、12 分鐘讀書／3 分鐘休息；自主休息組讀書與休息時間較長，疲勞與分心較高，專注與動機較低；投入的心智努力與任務完成度無差異 |
| Smits 等人（2025） | 94 名大學生，2 小時讀書時段；比較自主休息、番茄鐘（25／5 分鐘）與 Flowtime（自行決定何時休息，休息長度依先前的讀書時間而定）；番茄鐘組疲勞上升較快，番茄鐘與 Flowtime 組動機下降較快，但整體疲勞與動機水準無差異；生產力、任務完成度與心流亦無差異 |

參考文獻條目固定如下：

- Albulescu, P., Macsinga, I., Rusu, A., Sulea, C., Bodnaru, A., & Tulbure, B. T. (2022). "Give me a break!" A systematic review and meta-analysis on the efficacy of micro-breaks for increasing well-being and performance. *PLOS ONE, 17*(8), e0272460. https://doi.org/10.1371/journal.pone.0272460
- Ariga, A., & Lleras, A. (2011). Brief and rare mental "breaks" keep you focused: Deactivation and reactivation of task goals preempt vigilance decrements. *Cognition, 118*(3), 439–443. https://doi.org/10.1016/j.cognition.2010.12.007
- Biwer, F., Wiradhany, W., oude Egbrink, M. G. A., & de Bruin, A. B. H. (2023). Understanding effort regulation: Comparing 'Pomodoro' breaks and self-regulated breaks. *British Journal of Educational Psychology, 93*(S2), 353–367. https://doi.org/10.1111/bjep.12593
- Cirillo, F. (2018). *The Pomodoro Technique: The acclaimed time-management system that has transformed how we work*. Currency.
- Helton, W. S., & Russell, P. N. (2012). Brief mental breaks and content-free cues may not keep you focused. *Experimental Brain Research, 219*(1), 37–46. https://doi.org/10.1007/s00221-012-3065-0
- Smits, E. J. C., Wenzel, N., & de Bruin, A. (2025). Investigating the effectiveness of self-regulated, Pomodoro, and Flowtime break-taking techniques among students. *Behavioral Sciences, 15*(7), 861. https://doi.org/10.3390/bs15070861

## 6. 寫作限制

- 使用繁體中文與台灣學術慣用語；英文術語第一次出現時附中文譯名與原文。
- 不使用「你」「我」「我們」、感嘆句或口語用詞。
- 區分「研究發現」與「作者推論」；不把相關或短期結果寫成確定的因果或長期效果。
- 不捏造文獻、數據、頁碼或引文，也不自稱進行了系統性文獻檢索。
- 除參考文獻的 DOI 外，不放連結；不放圖片、HTML 或 emoji；不推薦 App 或品牌。

## 7. 不在範圍內

- 操作教學、常見問題、個人經驗分享。
- 原創實驗或統計分析。
- Word、PDF 等其他格式。

## 驗收標準

「字數」指 `## 參考文獻` 之前全文（含標題與表格）的中文字數，只計 Unicode `U+4E00`–`U+9FFF`，不含標點、數字與英文。

- [x] **AC1 檔案**：`番茄鐘工作法學術短文.md` 存在且可用 UTF-8 讀取；`番茄鐘工作法入門.md` 未被修改。
- [x] **AC2 字數**：介於 1800–2000 字（含）。
- [x] **AC3 結構**：有 1 個 H1 與 7 個 H2，文字與順序符合第 4 節；摘要有 3–5 個關鍵詞。
- [x] **AC4 表格**：「三、實證研究回顧」有 1 個表格，欄位符合第 4 節，並包含 Biwer 與 Smits 兩項研究。
- [x] **AC5 引用**：參考文獻恰有 6 筆且與第 5 節一致；每筆在正文至少引用 1 次，正文沒有清單以外的文獻。
- [x] **AC6 正確性**：所有數據與研究結論符合第 5 節，沒有捏造或過度推論。
- [x] **AC7 論證**：同時呈現支持與不支持的證據，說明研究限制，結論直接回答研究問題。
- [x] **AC8 限制**：沒有「你」「我」「我們」、圖片、HTML、emoji，且參考文獻以外沒有連結。
- [x] **AC9 文體**：全文為客觀、正式的學術書面語，術語有解釋，段落銜接通順。
- [x] **AC10 腳本**：`check_article.py` 對合格文章結束碼為 0；違反 AC1–AC5 或 AC8 可自動判斷的項目時，結束碼為 1 並指出失敗項目。
- [x] **AC11 評分**：文章與腳本的 Supervisor 驗收評分各達 90 分以上。
