"""自動驗收腳本：檢查《番茄鐘工作法入門》Markdown 文章是否符合 SPEC 規範。

用法：
    uv run python check_article.py [文章路徑]

省略文章路徑時，預設檢查與本腳本同資料夾的「番茄鐘工作法入門.md」。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

EXPECTED_H1 = "番茄鐘工作法入門"
EXPECTED_H2 = [
    "番茄鐘是什麼？",
    "為什麼有效？",
    "怎麼開始？",
    "常見問題與對策",
    "現在就試試看",
]
EXPECTED_FAQ_H3 = [
    "中途被打斷怎麼辦？",
    "25 分鐘太長或太短怎麼辦？",
    "時間到了，事情還沒做完怎麼辦？",
]

MIN_WORDS = 600
MAX_WORDS = 800

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
H1_RE = re.compile(r"^#\s+(.+?)\s*$")
H2_RE = re.compile(r"^##\s+(.+?)\s*$")
H3_RE = re.compile(r"^###\s+(.+?)\s*$")
NUMBERED_ITEM_RE = re.compile(r"^\s*\d+\.\s+(.+?)\s*$")

IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)|!\[[^\]]*\]\[[^\]]*\]")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\([^)]+\)|https?://\S+|www\.\S+")
HTML_RE = re.compile(r"<!--[\s\S]*?-->|</?[a-zA-Z][a-zA-Z0-9-]*(?:\s+[^<>]*)?/?>")
EMOJI_RE = re.compile(
    r"[\U0001F300-\U0001FAFF\U0001F1E6-\U0001F1FF\u2600-\u27BF\u200d\ufe0f]"
)


def configure_utf8_io() -> None:
    """確保標準輸出與標準錯誤固定使用 UTF-8 編碼。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def count_cjk_chars(text: str) -> int:
    """計算全文中文字數（僅計 Unicode U+4E00–U+9FFF）。"""
    return len(CJK_RE.findall(text))


def strip_fenced_code_blocks(lines: list[str]) -> list[str]:
    """移除 fenced code block 內容，保留原始行數結構以利標題與清單解析。"""
    result: list[str] = []
    in_fence = False
    for line in lines:
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            result.append("")
            continue
        result.append("" if in_fence else line)
    return result


def extract_h2_sections(lines: list[str]) -> dict[str, list[str]]:
    """依 H2 標題切分各節內容（不含 H2 標題行本身）。"""
    sections: dict[str, list[str]] = {}
    current_h2: str | None = None
    for line in lines:
        h2_match = H2_RE.match(line)
        if h2_match:
            current_h2 = h2_match.group(1).strip()
            sections.setdefault(current_h2, [])
        elif current_h2 is not None:
            sections[current_h2].append(line)
    return sections


def check_file(path: Path) -> tuple[bool, str, str | None]:
    """檢查 AC1：檔案存在且可用 UTF-8 讀取。"""
    if not path.exists():
        return False, f"找不到檔案：{path}", None
    if not path.is_file():
        return False, f"目標不是一般檔案：{path}", None
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        return False, f"檔案無法以 UTF-8 解碼：{exc}", None
    except OSError as exc:
        return False, f"讀取檔案失敗：{exc}", None
    return True, f"檔案存在且為有效 UTF-8：{path.name}", content


def check_word_count(text: str) -> tuple[bool, str, int]:
    """檢查 AC2：中文字數介於 600–800 字（含）。"""
    count = count_cjk_chars(text)
    if MIN_WORDS <= count <= MAX_WORDS:
        return True, f"實際字數 {count} 字，符合 {MIN_WORDS}–{MAX_WORDS} 字要求", count
    return False, f"實際字數 {count} 字，未介於 {MIN_WORDS}–{MAX_WORDS} 字", count


def check_structure(lines: list[str]) -> tuple[bool, str]:
    """檢查 AC3：1 個 H1 與 5 個 H2，文字與順序符合 SPEC 第 4 節。"""
    h1_list: list[tuple[int, str]] = []
    h2_list: list[tuple[int, str]] = []

    for idx, line in enumerate(lines):
        if m1 := H1_RE.match(line):
            h1_list.append((idx, m1.group(1).strip()))
        elif m2 := H2_RE.match(line):
            h2_list.append((idx, m2.group(1).strip()))

    errors: list[str] = []
    h1_titles = [t for _, t in h1_list]
    h2_titles = [t for _, t in h2_list]

    if h1_titles != [EXPECTED_H1]:
        errors.append(f"H1 應為 [{EXPECTED_H1}]，實際為 {h1_titles}")
    if h2_titles != EXPECTED_H2:
        errors.append(f"H2 應為 {EXPECTED_H2}，實際為 {h2_titles}")
    if h1_list and h2_list and h1_list[0][0] > h2_list[0][0]:
        errors.append("H1 必須位於所有 H2 之前")

    if errors:
        return False, "；".join(errors)
    return True, "1 個 H1 與 5 個 H2 標題文字及順序皆符合規範"


def check_steps(sections: dict[str, list[str]]) -> tuple[bool, str]:
    """檢查 AC4：「怎麼開始？」有 5 個編號項目且包含必要時間與數量資訊。"""
    section_lines = sections.get("怎麼開始？")
    if section_lines is None:
        return False, "缺少「## 怎麼開始？」章節"

    items = [
        m.group(1).strip()
        for line in section_lines
        if (m := NUMBERED_ITEM_RE.match(line))
    ]
    errors: list[str] = []
    if len(items) != 5:
        errors.append(f"編號項目應為 5 個，實際為 {len(items)} 個")

    section_text = "\n".join(items if items else section_lines)
    required_patterns = [
        ("25 分鐘", r"(?<!\d)25\s*分鐘"),
        ("5 分鐘", r"(?<!\d)5\s*分鐘"),
        ("4 顆", r"(?<!\d)4\s*顆"),
        ("15–30 分鐘", r"(?<!\d)15\s*[–\-~～]\s*30\s*分鐘"),
    ]
    missing = [
        label
        for label, pattern in required_patterns
        if not re.search(pattern, section_text)
    ]
    if missing:
        errors.append(f"缺少必要關鍵資訊：{', '.join(missing)}")

    if errors:
        return False, "；".join(errors)
    return True, "5 個編號步驟齊全，且包含 25 分鐘、5 分鐘、4 顆、15–30 分鐘"


def check_faq(sections: dict[str, list[str]]) -> tuple[bool, str]:
    """檢查 AC5：「常見問題與對策」有 3 個對應 H3 且每題皆有內容。"""
    section_lines = sections.get("常見問題與對策")
    if section_lines is None:
        return False, "缺少「## 常見問題與對策」章節"

    h3_blocks: list[tuple[str, list[str]]] = []
    for line in section_lines:
        if m3 := H3_RE.match(line):
            h3_blocks.append((m3.group(1).strip(), []))
        elif h3_blocks:
            if line.strip():
                h3_blocks[-1][1].append(line.strip())

    h3_titles = [title for title, _ in h3_blocks]
    errors: list[str] = []
    if h3_titles != EXPECTED_FAQ_H3:
        errors.append(f"H3 應為 {EXPECTED_FAQ_H3}，實際為 {h3_titles}")

    empty_questions = [title for title, body in h3_blocks if not body]
    if empty_questions:
        errors.append(f"以下問題缺少對策內容：{', '.join(empty_questions)}")

    if errors:
        return False, "；".join(errors)
    return True, "3 個 H3 常見問題標題與順序正確，且每題皆有對策內容"


def check_restrictions(text: str, lines: list[str]) -> tuple[bool, str]:
    """檢查 AC8 可自動判斷項目：無圖片、外部連結、HTML、emoji。"""
    cleaned_text = "\n".join(lines)
    violations: list[str] = []

    if IMAGE_RE.search(cleaned_text):
        violations.append("圖片語法")
    if LINK_RE.search(cleaned_text):
        violations.append("外部連結或網址")
    if HTML_RE.search(cleaned_text):
        violations.append("HTML 標籤或註解")
    if EMOJI_RE.search(text):
        violations.append("emoji 符號")

    if violations:
        return False, f"偵測到禁用內容：{', '.join(violations)}"
    return True, "未偵測到圖片、外部連結、HTML 或 emoji"


def run_checks(article_path: Path) -> int:
    """執行所有自動驗收檢查並輸出報告，回傳結束碼（0=通過，1=失敗）。"""
    results: list[tuple[str, bool, str]] = []

    ac1_ok, ac1_msg, content = check_file(article_path)
    results.append(("AC1 檔案", ac1_ok, ac1_msg))

    if not ac1_ok or content is None:
        for name, ok, msg in results:
            status = "PASS" if ok else "FAIL"
            print(f"[{status}] {name}：{msg}")
        print("實際字數：N/A（無法讀取檔案）")
        print("總結：驗收未通過（FAIL）")
        return 1

    lines = strip_fenced_code_blocks(content.splitlines())
    sections = extract_h2_sections(lines)

    ac2_ok, ac2_msg, word_count = check_word_count(content)
    ac3_ok, ac3_msg = check_structure(lines)
    ac4_ok, ac4_msg = check_steps(sections)
    ac5_ok, ac5_msg = check_faq(sections)
    ac8_ok, ac8_msg = check_restrictions(content, lines)

    results.extend(
        [
            ("AC2 字數", ac2_ok, ac2_msg),
            ("AC3 結構", ac3_ok, ac3_msg),
            ("AC4 步驟", ac4_ok, ac4_msg),
            ("AC5 問答", ac5_ok, ac5_msg),
            ("AC8 限制", ac8_ok, ac8_msg),
        ]
    )

    for name, ok, msg in results:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}：{msg}")

    print(f"實際字數：{word_count} 字")
    all_passed = all(ok for _, ok, _ in results)
    print("總結：全部自動檢查通過（PASS）" if all_passed else "總結：驗收未通過（FAIL）")
    return 0 if all_passed else 1


def main() -> int:
    """程式進入點。"""
    configure_utf8_io()

    if len(sys.argv) > 2:
        print("用法：uv run python check_article.py [文章路徑]", file=sys.stderr)
        return 1

    if len(sys.argv) == 2:
        target_path = Path(sys.argv[1])
    else:
        target_path = Path(__file__).resolve().parent / "番茄鐘工作法入門.md"

    return run_checks(target_path)


if __name__ == "__main__":
    sys.exit(main())
