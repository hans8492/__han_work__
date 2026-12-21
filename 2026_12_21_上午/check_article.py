"""自動驗收腳本：檢查《番茄鐘工作法的理論基礎與實證效果》是否符合 SPEC 規範。

用法：
    uv run python check_article.py [文章路徑]

省略文章路徑時，預設檢查與本腳本同資料夾的「番茄鐘工作法學術短文.md」。
檢查項目為 AC1–AC5 與 AC8，逐項輸出 PASS／FAIL 與原因，並顯示實際字數。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

EXPECTED_H1 = "番茄鐘工作法的理論基礎與實證效果"
EXPECTED_H2 = [
    "摘要",
    "一、前言",
    "二、理論基礎",
    "三、實證研究回顧",
    "四、討論",
    "五、結論",
    "參考文獻",
]
EXPECTED_TABLE_HEADER = ["研究", "樣本", "比較條件", "主要結果"]
EXPECTED_REFERENCES = [
    'Albulescu, P., Macsinga, I., Rusu, A., Sulea, C., Bodnaru, A., & Tulbure, B. T. (2022). "Give me a break!" A systematic review and meta-analysis on the efficacy of micro-breaks for increasing well-being and performance. *PLOS ONE, 17*(8), e0272460. https://doi.org/10.1371/journal.pone.0272460',
    'Ariga, A., & Lleras, A. (2011). Brief and rare mental "breaks" keep you focused: Deactivation and reactivation of task goals preempt vigilance decrements. *Cognition, 118*(3), 439–443. https://doi.org/10.1016/j.cognition.2010.12.007',
    "Biwer, F., Wiradhany, W., oude Egbrink, M. G. A., & de Bruin, A. B. H. (2023). Understanding effort regulation: Comparing 'Pomodoro' breaks and self-regulated breaks. *British Journal of Educational Psychology, 93*(S2), 353–367. https://doi.org/10.1111/bjep.12593",
    "Cirillo, F. (2018). *The Pomodoro Technique: The acclaimed time-management system that has transformed how we work*. Currency.",
    'Helton, W. S., & Russell, P. N. (2012). Brief mental breaks and content-free cues may not keep you focused. *Experimental Brain Research, 219*(1), 37–46. https://doi.org/10.1007/s00221-012-3065-0',
    "Smits, E. J. C., Wenzel, N., & de Bruin, A. (2025). Investigating the effectiveness of self-regulated, Pomodoro, and Flowtime break-taking techniques among students. *Behavioral Sciences, 15*(7), 861. https://doi.org/10.3390/bs15070861",
]
EXPECTED_DOI_URLS = {
    "https://doi.org/10.1371/journal.pone.0272460",
    "https://doi.org/10.1016/j.cognition.2010.12.007",
    "https://doi.org/10.1111/bjep.12593",
    "https://doi.org/10.1007/s00221-012-3065-0",
    "https://doi.org/10.3390/bs15070861",
}
ALLOWED_CITATIONS = {
    "Albulescu": "2022",
    "Ariga": "2011",
    "Biwer": "2023",
    "Cirillo": "2018",
    "Helton": "2012",
    "Smits": "2025",
}
ALLOWED_SECOND_AUTHORS = {
    "Ariga": {"Lleras"},
    "Helton": {"Russell"},
}

MIN_WORDS = 1800
MAX_WORDS = 2000

CJK_RE = re.compile(r"[一-鿿]")
H1_RE = re.compile(r"^#\s+(.+?)\s*$")
H2_RE = re.compile(r"^##\s+(.+?)\s*$")
BULLET_RE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)、]\s*)(.+?)\s*$")
YEAR_RE = re.compile(r"\b\d{4}\b")
SURNAME_RE = re.compile(r"[A-Z][a-z]+(?:-[a-z]+)?")

IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)|!\[[^\]]*\]\[[^\]]*\]")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\([^)]+\)|https?://\S+|www\.\S+")
HTML_RE = re.compile(r"<!--[\s\S]*?-->|</?[a-zA-Z][a-zA-Z0-9-]*(?:\s+[^<>]*)?/?>")
EMOJI_RE = re.compile(
    r"[\U0001F300-\U0001FAFF\U0001F1E6-\U0001F1FF\u2600-\u27BF\u200D\uFE0F]"
)


def configure_utf8_io() -> None:
    """確保標準輸出與標準錯誤固定使用 UTF-8 編碼。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def count_cjk_chars(text: str) -> int:
    """計算中文字數（僅計 Unicode U+4E00–U+9FFF）。"""
    return len(CJK_RE.findall(text))


def strip_fenced_code_blocks(lines: list[str]) -> list[str]:
    """移除 fenced code block 內容，保留原始行數結構以利標題與表格解析。"""
    result: list[str] = []
    in_fence = False
    for line in lines:
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            result.append("")
            continue
        result.append("" if in_fence else line)
    return result


def split_body_and_references(
    lines: list[str],
) -> tuple[list[str], list[str], bool]:
    """依第一個「## 參考文獻」切分正文與參考文獻，並回傳是否有該章節。"""
    for idx, line in enumerate(lines):
        match = H2_RE.match(line)
        if match and match.group(1).strip() == "參考文獻":
            return lines[:idx], lines[idx + 1 :], True
    return list(lines), [], False


def get_section_lines(lines: list[str], heading_text: str) -> list[str] | None:
    """取得第一個指定 H2 章節的內容行（不含標題行，至下一個 H2 為止）。"""
    in_section = False
    found = False
    collected: list[str] = []
    for line in lines:
        match = H2_RE.match(line)
        if match:
            if in_section:
                break
            if match.group(1).strip() == heading_text:
                in_section = True
                found = True
            continue
        if in_section:
            collected.append(line)
    return collected if found else None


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


def check_word_count(body_text: str, has_references: bool) -> tuple[bool, str, int]:
    """檢查 AC2：參考文獻之前的中文字數介於 1800–2000 字（含）。"""
    count = count_cjk_chars(body_text)
    note = "" if has_references else "（未找到參考文獻章節，字數以全文計算）"
    if MIN_WORDS <= count <= MAX_WORDS:
        return True, f"實際字數 {count} 字，符合 {MIN_WORDS}–{MAX_WORDS} 字要求{note}", count
    return False, f"實際字數 {count} 字，未介於 {MIN_WORDS}–{MAX_WORDS} 字{note}", count


def check_structure(lines: list[str]) -> tuple[bool, str]:
    """檢查 AC3：1 個 H1 與 7 個 H2 的文字與順序，及摘要關鍵詞。"""
    h1_list: list[tuple[int, str]] = []
    h2_list: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        if match1 := H1_RE.match(line):
            h1_list.append((idx, match1.group(1).strip()))
        elif match2 := H2_RE.match(line):
            h2_list.append((idx, match2.group(1).strip()))

    errors: list[str] = []
    h1_titles = [title for _, title in h1_list]
    h2_titles = [title for _, title in h2_list]
    if h1_titles != [EXPECTED_H1]:
        errors.append(f"H1 應為 [{EXPECTED_H1}]，實際為 {h1_titles}")
    if h2_titles != EXPECTED_H2:
        errors.append(f"H2 應為 {EXPECTED_H2}，實際為 {h2_titles}")
    if h1_list and h2_list and h1_list[0][0] > h2_list[0][0]:
        errors.append("H1 必須位於所有 H2 之前")

    abstract_lines = get_section_lines(lines, "摘要")
    if abstract_lines is None:
        errors.append("缺少「## 摘要」章節")
    else:
        keyword_idx: int | None = None
        keyword_count = 0
        for idx, line in enumerate(abstract_lines):
            stripped = line.strip()
            if stripped.startswith("關鍵詞：") or stripped.startswith("關鍵詞:"):
                keyword_idx = idx
                terms_text = stripped[len("關鍵詞：") :] if stripped.startswith("關鍵詞：") else stripped[len("關鍵詞:") :]
                terms = [
                    term.strip(" \t。")
                    for term in re.split(r"[、，,；;／/]", terms_text)
                ]
                keyword_count = len([term for term in terms if term])
                break
        if keyword_idx is None:
            errors.append("摘要缺少另起一行、以「關鍵詞：」開頭的關鍵詞行")
        else:
            if not 3 <= keyword_count <= 5:
                errors.append(f"摘要關鍵詞應為 3–5 個，實際為 {keyword_count} 個")
            trailing = [line for line in abstract_lines[keyword_idx + 1 :] if line.strip()]
            if trailing:
                errors.append("關鍵詞行應位於摘要段末，其後不得另有文字")

    if errors:
        return False, "；".join(errors)
    return True, "1 個 H1 與 7 個 H2 標題文字及順序皆符合規範，摘要關鍵詞為 3–5 個"


def parse_table_cells(line: str) -> list[str]:
    """解析 Markdown 表格列，去除邊界直線與粗體記號。"""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith("\\|"):
        stripped = stripped[:-1]
    return [cell.strip().strip("*").strip() for cell in stripped.split("|")]


def is_table_separator(line: str) -> bool:
    """判斷該行是否為 Markdown 表格分隔列（外側直線可有可無）。"""
    stripped = line.strip()
    if "|" not in stripped:
        return False
    cells = parse_table_cells(stripped)
    return len(cells) >= 2 and all(
        re.fullmatch(r":?-{3,}:?", cell) for cell in cells
    )


def check_table(lines: list[str]) -> tuple[bool, str]:
    """檢查 AC4：「三、實證研究回顧」有 1 個表格，欄位與兩項研究皆符合規範。"""
    section_lines = get_section_lines(lines, "三、實證研究回顧")
    if section_lines is None:
        return False, "缺少「## 三、實證研究回顧」章節"

    separator_indices = [
        idx for idx, line in enumerate(section_lines) if is_table_separator(line)
    ]
    errors: list[str] = []
    if len(separator_indices) != 1:
        errors.append(f"表格應為 1 個，實際偵測到 {len(separator_indices)} 個")
        return False, "；".join(errors)

    sep_idx = separator_indices[0]
    if sep_idx == 0:
        errors.append("表格缺少標題列")
        return False, "；".join(errors)

    header = parse_table_cells(section_lines[sep_idx - 1])
    if header != EXPECTED_TABLE_HEADER:
        errors.append(
            f"表格欄位應為 {EXPECTED_TABLE_HEADER}，實際為 {header}"
        )

    rows: list[list[str]] = []
    for line in section_lines[sep_idx + 1 :]:
        if "|" not in line:
            if rows:
                break
            continue
        rows.append(parse_table_cells(line))

    if not rows:
        errors.append("表格缺少資料列")
    bad_width = [i + 1 for i, row in enumerate(rows) if len(row) != 4]
    if bad_width:
        errors.append(f"表格資料列欄數不為 4 的列次：{bad_width}")

    table_text = "\n".join("|".join(row) for row in rows)
    if not any("Biwer" in row_text and "2023" in row_text for row_text in table_text.splitlines()):
        errors.append("表格缺少 Biwer 等人（2023）研究")
    if not any("Smits" in row_text and "2025" in row_text for row_text in table_text.splitlines()):
        errors.append("表格缺少 Smits 等人（2025）研究")

    if errors:
        return False, "；".join(errors)
    return True, "表格有 1 個，欄位符合規範，且包含 Biwer（2023）與 Smits（2025）"


def surname_tokens(text: str) -> list[str]:
    """從文字中取出姓氏樣式的大寫開頭英文詞，排除明顯的非姓氏詞。"""
    tokens = []
    for token in SURNAME_RE.findall(text):
        if token in {"The", "Pomodoro", "Flowtime"}:
            continue
        tokens.append(token)
    return tokens


def narrative_surnames_before(text: str, position: int) -> list[str]:
    """取得緊接在括號引用之前、符合敘述式引用格式的作者姓氏。"""
    prefix = text[:position].rstrip()
    match = re.search(
        r"([A-Z][a-z]+(?:-[a-z]+)?"
        r"(?:\s*(?:與|and|&)\s*[A-Z][a-z]+(?:-[a-z]+)?)?"
        r"(?:\s*等人|\s+et\s+al\.?)?)\s*$",
        prefix,
    )
    if not match:
        return []
    return surname_tokens(match.group(1))


def chinese_authors_at_end(text: str) -> list[str]:
    """擷取文字尾端的中文作者名（先去除尾隨的等人／et al. 及其前標點）。

    英文引用如「Albulescu 等人」在去除「等人」後尾端為拉丁字母，
    不會誤判為中文作者；「王小明等人」去除後尾端為中文姓名，
    可正確擷取。括號式引用（王小明，2019）的年份前文字與
    敘述式引用（王小明等人（2019））的括號前文字皆適用。
    """
    cleaned = text.rstrip()
    cleaned = re.sub(r"[，,、\s]+$", "", cleaned)
    cleaned = re.sub(r"\bet\s+al\.?\s*$", "", cleaned, flags=re.IGNORECASE).rstrip()
    if cleaned.endswith("等人"):
        cleaned = cleaned[: -len("等人")].rstrip()
    cleaned = re.sub(r"\bet\s+al\.?\s*$", "", cleaned, flags=re.IGNORECASE).rstrip()
    cleaned = re.sub(r"[，,、\s]+$", "", cleaned)
    if not cleaned:
        return []
    match = re.search(
        r"([\u4e00-\u9fff]{2,4}"
        r"(?:\s*(?:與|以及|和|、|and|&)\s*[\u4e00-\u9fff]{2,4})*)$",
        cleaned,
    )
    if not match:
        return []
    authors = [
        part.strip()
        for part in re.split(r"\s*(?:與|以及|和|、|and|&)\s*", match.group(1))
    ]
    return [
        author
        for author in authors
        if 2 <= len(author) <= 4
        and author != "等人"
        and all("一" <= char <= "鿿" for char in author)
    ]


def extract_citations(body_text: str) -> list[tuple[tuple[str, ...], str]]:
    """擷取正文中的作者－年份引用，回傳（姓氏元組，年份）清單。"""
    citations: list[tuple[tuple[str, ...], str]] = []

    def add(surnames: list[str], year: str) -> None:
        if surnames and re.fullmatch(r"\d{4}", year):
            citations.append((tuple(surnames), year))

    segment_re = re.compile(
        r"(?P<open>[\(（\[])(?P<inner>[^\(（\)）\[\]]{0,300}?)(?P<close>[\)）\]])"
    )
    for match in segment_re.finditer(body_text):
        inner = match.group("inner")
        if not YEAR_RE.search(inner):
            continue
        for sub in re.split(r"[;；]", inner):
            prev_end = 0
            for year_match in YEAR_RE.finditer(sub):
                before_year = sub[prev_end : year_match.start()]
                # 括號式中文作者引用，如（王小明，2019）。
                add(chinese_authors_at_end(before_year), year_match.group())
                surnames = surname_tokens(before_year)
                if not surnames:
                    # 敘述式中文作者引用，如王小明等人（2019）：
                    # 括號內僅年份時，作者位於括號之前。
                    if sub.strip() == year_match.group():
                        add(
                            chinese_authors_at_end(body_text[: match.start()]),
                            year_match.group(),
                        )
                    surnames = narrative_surnames_before(body_text, match.start())
                add(surnames, year_match.group())
                prev_end = year_match.end()

    year_n_re = re.compile(
        r"([A-Z][a-z]+(?:-[a-z]+)?"
        r"(?:\s*(?:與|and|&)\s*[A-Z][a-z]+(?:-[a-z]+)?)?"
        r"(?:\s*等人|\s+et\s+al\.?)?)"
        r"\s*[，,]?\s*(?:於\s*)?(\d{4})\s*年"
    )
    for match in year_n_re.finditer(body_text):
        add(surname_tokens(match.group(1)), match.group(2))

    direct_re = re.compile(
        r"([A-Z][a-z]+(?:-[a-z]+)?"
        r"(?:\s*(?:與|and|&)\s*[A-Z][a-z]+(?:-[a-z]+)?)?"
        r"(?:\s*等人|\s+et\s+al\.?)?)"
        r"\s*[，,]?\s*(\d{4})(?!\d)"
    )
    for match in direct_re.finditer(body_text):
        year_start = match.start(2)
        if year_start > 0 and body_text[year_start - 1] in "(（":
            continue
        add(surname_tokens(match.group(1)), match.group(2))

    return citations


def parse_reference_entries(ref_lines: list[str]) -> list[str]:
    """解析參考文獻條目，容許項目符號、編號或空白行分段。"""
    has_bullet = any(BULLET_RE.match(line) and line.strip()[:1] in "-*+" or re.match(r"^\s*\d+[.)、]", line) for line in ref_lines)
    entries: list[str] = []
    current: str | None = None

    def flush() -> None:
        nonlocal current
        if current is not None and current.strip():
            entries.append(re.sub(r"\s+", " ", current).strip())
        current = None

    if has_bullet:
        for line in ref_lines:
            bullet_match = BULLET_RE.match(line)
            if bullet_match and line.lstrip()[:1] in "-*+" or (bullet_match and re.match(r"^\s*\d+[.)、]", line)):
                flush()
                current = bullet_match.group(1).strip() if bullet_match else line.strip()
            elif line.strip():
                current = f"{current} {line.strip()}" if current else line.strip()
        flush()
    else:
        for line in ref_lines:
            if line.strip():
                current = f"{current} {line.strip()}" if current else line.strip()
            else:
                flush()
        flush()
    return entries


def check_references(body_lines: list[str], ref_lines: list[str], has_references: bool) -> tuple[bool, str]:
    """檢查 AC5：參考文獻恰有 6 筆並與 SPEC 一致，正文引用無缺漏或額外文獻。"""
    errors: list[str] = []

    if not has_references:
        errors.append("缺少「## 參考文獻」章節")
    entries = parse_reference_entries(ref_lines) if has_references else []
    if has_references and len(entries) != 6:
        errors.append(f"參考文獻應為 6 筆，實際為 {len(entries)} 筆")
    if entries != EXPECTED_REFERENCES:
        if len(entries) == 6:
            for idx, (actual, expected) in enumerate(zip(entries, EXPECTED_REFERENCES), start=1):
                if actual != expected:
                    errors.append(f"參考文獻第 {idx} 筆與 SPEC 第 5 節不一致")
                    break
        elif has_references:
            errors.append("參考文獻內容與 SPEC 第 5 節不一致")

    body_text = "\n".join(body_lines)
    citations = extract_citations(body_text)
    cited_first_years = {(surnames[0], year) for surnames, year in citations if surnames}

    for surname, year in ALLOWED_CITATIONS.items():
        if (surname, year) in cited_first_years:
            continue
        proximity = re.search(
            rf"{re.escape(surname)}.{{0,80}}?{year}", body_text, flags=re.DOTALL
        )
        if not proximity:
            errors.append(f"正文未引用 {surname}（{year}）")

    extras: set[str] = set()
    for surnames, year in citations:
        if not surnames:
            continue
        first = surnames[0]
        if ALLOWED_CITATIONS.get(first) != year:
            extras.add(f"{first}（{year}）")
            continue
        unexpected = [
            surname
            for surname in surnames[1:]
            if surname not in ALLOWED_SECOND_AUTHORS.get(first, set())
        ]
        if unexpected:
            extras.add(f"{first} 與 {'、'.join(unexpected)}（{year}）")
    if extras:
        errors.append(f"正文出現清單以外文獻引用：{'、'.join(sorted(extras))}")

    if errors:
        return False, "；".join(errors)
    return True, "參考文獻恰有 6 筆且與 SPEC 第 5 節一致，正文引用齊全並無額外文獻"


def check_restrictions(
    lines: list[str],
    body_lines: list[str],
    ref_lines: list[str],
) -> tuple[bool, str]:
    """檢查 AC8 可自動判斷項目：禁用代名詞、圖片、HTML、emoji 與連結限制。"""
    cleaned_text = "\n".join(lines)
    body_text = "\n".join(body_lines)
    ref_text = "\n".join(ref_lines)
    violations: list[str] = []

    pronoun_hits: list[str] = []
    without_we = cleaned_text.replace("我們", "")
    if "我們" in cleaned_text:
        pronoun_hits.append("我們")
    if "你" in without_we:
        pronoun_hits.append("你")
    if "我" in without_we:
        pronoun_hits.append("我")
    if pronoun_hits:
        violations.append(f"禁用代名詞（{'、'.join(pronoun_hits)}）")

    if IMAGE_RE.search(cleaned_text):
        violations.append("圖片語法")
    if LINK_RE.search(body_text):
        violations.append("參考文獻以外的外部連結或網址")

    ref_targets: list[str] = []
    ref_targets.extend(re.findall(r"\]\(([^)]+)\)", ref_text))
    ref_targets.extend(
        url.rstrip(".,;") for url in re.findall(r"https?://[^\s\)\]）]+", ref_text)
    )
    ref_targets.extend(re.findall(r"www\.[^\s\)\]）]+", ref_text))
    if any(target.strip() not in EXPECTED_DOI_URLS for target in ref_targets):
        violations.append("參考文獻中非 DOI 的連結")

    if HTML_RE.search(cleaned_text):
        violations.append("HTML 標籤或註解")
    if EMOJI_RE.search(cleaned_text):
        violations.append("emoji 符號")

    if violations:
        return False, f"偵測到禁用內容：{'、'.join(violations)}"
    return True, "未偵測到禁用代名詞、圖片、HTML、emoji，且連結僅限參考文獻的 DOI"


def run_checks(article_path: Path) -> int:
    """執行所有自動驗收檢查並輸出報告，回傳結束碼（0=通過，1=失敗）。"""
    ac1_ok, ac1_msg, content = check_file(article_path)

    if not ac1_ok or content is None:
        failure_results = [
            ("AC1 檔案", False, ac1_msg),
            ("AC2 字數", False, "無法檢查字數：檔案不存在或無法以 UTF-8 讀取"),
            ("AC3 結構", False, "無法檢查結構：檔案不存在或無法以 UTF-8 讀取"),
            ("AC4 表格", False, "無法檢查表格：檔案不存在或無法以 UTF-8 讀取"),
            ("AC5 引用", False, "無法檢查引用：檔案不存在或無法以 UTF-8 讀取"),
            ("AC8 限制", False, "無法檢查限制：檔案不存在或無法以 UTF-8 讀取"),
        ]
        for name, ok, msg in failure_results:
            print(f"[{'PASS' if ok else 'FAIL'}] {name}：{msg}")
        print("實際字數：N/A（無法讀取檔案）")
        print("總結：驗收未通過（FAIL）")
        return 1

    lines = strip_fenced_code_blocks(content.splitlines())
    body_lines, ref_lines, has_references = split_body_and_references(lines)
    body_text = "\n".join(body_lines)

    ac2_ok, ac2_msg, word_count = check_word_count(body_text, has_references)
    ac3_ok, ac3_msg = check_structure(lines)
    ac4_ok, ac4_msg = check_table(lines)
    ac5_ok, ac5_msg = check_references(body_lines, ref_lines, has_references)
    ac8_ok, ac8_msg = check_restrictions(lines, body_lines, ref_lines)

    results = [
        ("AC1 檔案", ac1_ok, ac1_msg),
        ("AC2 字數", ac2_ok, ac2_msg),
        ("AC3 結構", ac3_ok, ac3_msg),
        ("AC4 表格", ac4_ok, ac4_msg),
        ("AC5 引用", ac5_ok, ac5_msg),
        ("AC8 限制", ac8_ok, ac8_msg),
    ]
    for name, ok, msg in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}：{msg}")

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
        target_path = Path(__file__).resolve().parent / "番茄鐘工作法學術短文.md"

    try:
        return run_checks(target_path)
    except Exception:
        print("[FAIL] AC1 檔案：檢查時發生未預期錯誤，無法完成驗收")
        print("實際字數：N/A（檢查未完成）")
        print("總結：驗收未通過（FAIL）")
        return 1


if __name__ == "__main__":
    sys.exit(main())
