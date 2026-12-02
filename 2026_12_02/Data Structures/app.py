from __future__ import annotations

import io
from pathlib import Path
from typing import Literal, cast

import altair as alt
import pandas as pd
import streamlit as st

CorrMethod = Literal["pearson", "spearman"]

DEFAULT_CSV_PATH = Path(__file__).resolve().parent / "房產資料集.csv"
DEFAULT_LABEL = "房屋總價_萬元"
CORRELATION_METHODS: dict[str, CorrMethod] = {
    "Pearson 線性相關": "pearson",
    "Spearman 等級相關": "spearman",
}


def escape_altair_field(field_name: str) -> str:
    """跳脫 Vega-Lite 欄位名稱中的特殊字元，避免巢狀路徑解析錯誤。"""
    return (
        field_name.replace("\\", "\\\\")
        .replace(".", "\\.")
        .replace("[", "\\[")
        .replace("]", "\\]")
    )


def decode_csv_bytes(raw_bytes: bytes) -> pd.DataFrame:
    """嘗試以常見繁體中文編碼解析上傳的 CSV 位元組資料。"""
    last_error: Exception | None = None
    for encoding in ("utf-8-sig", "utf-8", "cp950", "big5"):
        try:
            return pd.read_csv(io.BytesIO(raw_bytes), encoding=encoding)
        except UnicodeDecodeError as err:
            last_error = err
    raise ValueError("無法解析 CSV 檔案編碼，請確認檔案為 UTF-8 或 Big5 格式。") from last_error


@st.cache_data
def load_default_dataset(csv_path: str) -> pd.DataFrame:
    """讀取預設的房產資料集 CSV。"""
    return pd.read_csv(csv_path)


@st.cache_data
def load_uploaded_dataset(file_bytes: bytes, file_name: str) -> pd.DataFrame:
    """快取並讀取使用者上傳的 CSV 資料。"""
    _ = file_name
    return decode_csv_bytes(file_bytes)


def split_column_types(df: pd.DataFrame, columns: list[str]) -> tuple[list[str], list[str]]:
    """將指定欄位區分為數值型與類別型欄位。"""
    numeric_cols: list[str] = []
    categorical_cols: list[str] = []
    for col in columns:
        series = df[col]
        if pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series):
            numeric_cols.append(col)
        else:
            categorical_cols.append(col)
    return numeric_cols, categorical_cols


def compute_label_correlations(
    df: pd.DataFrame,
    numeric_features: list[str],
    label_col: str,
    method: CorrMethod,
) -> pd.DataFrame:
    """計算各數值特徵與標籤欄位的相關係數並依絕對值由高到低排序。"""
    cols = [*numeric_features, label_col]
    sub_df = pd.DataFrame(df[cols])
    corr_df = sub_df.corr(method=method)
    label_corr = cast(pd.Series, corr_df[label_col]).drop(labels=[label_col]).dropna()

    records: list[dict[str, str | float]] = []
    for feature, value in label_corr.items():
        num_val = float(cast(float, value))
        records.append(
            {
                "特徵": str(feature),
                "相關係數": num_val,
                "絕對相關係數": abs(num_val),
                "相關方向": "正相關" if num_val >= 0 else "負相關",
            }
        )
    result = pd.DataFrame(records)
    if not result.empty:
        result = result.sort_values("絕對相關係數", ascending=False).reset_index(drop=True)
    return result


def compute_correlation_matrix_long(
    df: pd.DataFrame,
    numeric_cols: list[str],
    method: CorrMethod,
) -> pd.DataFrame:
    """產生相關係數矩陣的長格式資料表，供 Altair 熱力圖繪製使用。"""
    sub_df = pd.DataFrame(df[numeric_cols])
    corr_matrix = sub_df.corr(method=method)
    rows: list[dict[str, str | float]] = []
    for row_col in corr_matrix.index:
        for col_name in corr_matrix.columns:
            raw_val = corr_matrix.loc[row_col, col_name]
            if pd.isna(raw_val):
                continue
            num_val = float(cast(float, raw_val))
            rows.append(
                {
                    "欄位_Y": str(row_col),
                    "欄位_X": str(col_name),
                    "相關係數數值": num_val,
                    "顯示文字": f"{num_val:.2f}",
                }
            )
    return pd.DataFrame(rows)


def build_correlation_bar_chart(
    corr_ranking_df: pd.DataFrame, label_col: str
) -> alt.LayerChart | alt.FacetChart:
    """建立數值特徵與標籤的相關係數排名長條圖。"""
    bars = (
        alt.Chart(corr_ranking_df)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X("相關係數:Q", title=f"與「{label_col}」之相關係數", scale=alt.Scale(domain=[-1, 1])),
            y=alt.Y("特徵:N", sort=alt.EncodingSortField(field="絕對相關係數", order="descending"), title=None),
            color=alt.Color(
                "相關方向:N",
                scale=alt.Scale(domain=["正相關", "負相關"], range=["#1D4ED8", "#DC2626"]),
                legend=alt.Legend(title="方向", orient="top"),
            ),
            tooltip=[
                alt.Tooltip("特徵:N", title="特徵欄位"),
                alt.Tooltip("相關係數:Q", title="相關係數", format=".3f"),
                alt.Tooltip("相關方向:N", title="方向"),
            ],
        )
    )

    zero_rule = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#64748B", strokeDash=[4, 4]).encode(x="x:Q")

    labels = (
        alt.Chart(corr_ranking_df)
        .mark_text(
            align=alt.expr("datum['相關係數'] >= 0 ? 'left' : 'right'"),
            dx=alt.expr("datum['相關係數'] >= 0 ? 6 : -6"),
            fontSize=12,
            fontWeight="bold",
            color="#0F172A",
        )
        .encode(
            x="相關係數:Q",
            y=alt.Y("特徵:N", sort=alt.EncodingSortField(field="絕對相關係數", order="descending")),
            text=alt.Text("相關係數:Q", format=".2f"),
        )
    )

    return (bars + zero_rule + labels).properties(height=max(240, len(corr_ranking_df) * 52))


def build_correlation_heatmap(
    corr_long_df: pd.DataFrame, ordered_cols: list[str]
) -> alt.LayerChart | alt.FacetChart:
    """建立數值特徵與標籤之間的相關係數熱力圖。"""
    base = alt.Chart(corr_long_df).encode(
        x=alt.X("欄位_X:N", sort=ordered_cols, title=None, axis=alt.Axis(labelAngle=-25)),
        y=alt.Y("欄位_Y:N", sort=ordered_cols, title=None),
    )

    rects = base.mark_rect(stroke="#FFFFFF", strokeWidth=2).encode(
        color=alt.Color(
            "相關係數數值:Q",
            scale=alt.Scale(scheme="redblue", domain=[-1, 1]),
            legend=alt.Legend(title="相關係數"),
        ),
        tooltip=[
            alt.Tooltip("欄位_Y:N", title="欄位 A"),
            alt.Tooltip("欄位_X:N", title="欄位 B"),
            alt.Tooltip("相關係數數值:Q", title="相關係數", format=".3f"),
        ],
    )

    texts = base.mark_text(fontSize=12, fontWeight="bold").encode(
        text="顯示文字:N",
        color=alt.condition(
            "abs(datum['相關係數數值']) > 0.55",
            alt.value("#FFFFFF"),
            alt.value("#0F172A"),
        ),
    )

    return (rects + texts).properties(height=max(260, len(ordered_cols) * 56))


def build_category_boxplot(
    df: pd.DataFrame,
    cat_col: str,
    label_col: str,
) -> alt.LayerChart | alt.FacetChart:
    """建立類別特徵對標籤的箱型分佈圖，並疊加個別樣本資料點。"""
    cat_field = escape_altair_field(cat_col)
    label_field = escape_altair_field(label_col)

    plot_df = pd.DataFrame(df[[cat_col, label_col]]).dropna().copy()
    plot_df[cat_col] = plot_df[cat_col].astype(str)

    medians = cast(pd.Series, plot_df.groupby(cat_col, observed=True)[label_col].median())
    order = [str(idx) for idx in medians.sort_values(ascending=False).index.tolist()]

    boxplot = (
        alt.Chart(plot_df)
        .mark_boxplot(extent="min-max", size=44, median={"color": "#0F172A", "strokeWidth": 2})
        .encode(
            x=alt.X(f"{cat_field}:N", sort=order, title=cat_col),
            y=alt.Y(f"{label_field}:Q", title=label_col, scale=alt.Scale(zero=False)),
            color=alt.Color(f"{cat_field}:N", sort=order, legend=None),
        )
    )

    points = (
        alt.Chart(plot_df)
        .mark_circle(size=85, opacity=0.85, stroke="#FFFFFF", strokeWidth=1.2)
        .encode(
            x=alt.X(f"{cat_field}:N", sort=order),
            y=alt.Y(f"{label_field}:Q"),
            color=alt.Color(f"{cat_field}:N", sort=order, legend=None),
            tooltip=[
                alt.Tooltip(f"{cat_field}:N", title=cat_col),
                alt.Tooltip(f"{label_field}:Q", title=label_col, format=",.2f"),
            ],
        )
    )

    return (boxplot + points).properties(height=340)


def build_category_summary_chart(
    df: pd.DataFrame,
    cat_col: str,
    label_col: str,
) -> tuple[alt.LayerChart | alt.FacetChart, pd.DataFrame]:
    """計算各類別的標籤統計摘要並繪製平均值比較長條圖。"""
    clean_df = pd.DataFrame(df[[cat_col, label_col]]).dropna().copy()
    clean_df[cat_col] = clean_df[cat_col].astype(str)

    summary = (
        clean_df.groupby(cat_col, observed=True)[label_col]
        .agg(樣本數="count", 平均值="mean", 中位數="median", 最小值="min", 最大值="max")
        .reset_index()
        .rename(columns={cat_col: "類別"})
        .sort_values("平均值", ascending=False)
        .reset_index(drop=True)
    )
    category_order = [str(item) for item in summary["類別"].tolist()]

    bars = (
        alt.Chart(summary)
        .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=48)
        .encode(
            x=alt.X("類別:N", sort=category_order, title=cat_col),
            y=alt.Y("平均值:Q", title=f"{label_col}（平均值）"),
            color=alt.Color("類別:N", sort=category_order, legend=None),
            tooltip=[
                alt.Tooltip("類別:N", title=cat_col),
                alt.Tooltip("樣本數:Q", title="樣本數"),
                alt.Tooltip("平均值:Q", title="平均值", format=",.1f"),
                alt.Tooltip("中位數:Q", title="中位數", format=",.1f"),
                alt.Tooltip("最小值:Q", title="最小值", format=",.1f"),
                alt.Tooltip("最大值:Q", title="最大值", format=",.1f"),
            ],
        )
    )

    labels = (
        alt.Chart(summary)
        .mark_text(dy=-10, fontSize=12, fontWeight="bold", color="#0F172A")
        .encode(
            x=alt.X("類別:N", sort=category_order),
            y="平均值:Q",
            text=alt.Text("平均值:Q", format=",.0f"),
        )
    )

    return (bars + labels).properties(height=340), summary


def format_numeric_value(value: float) -> str:
    """依據數值大小格式化 KPI 指標顯示字串。"""
    if abs(value) >= 100 or float(value).is_integer():
        return f"{value:,.0f}"
    return f"{value:,.2f}"


st.set_page_config(
    page_title="Feature 與 Label 比較分析",
    page_icon=":material/analytics:",
    layout="wide",
)

st.title("Feature 與 Label 互動比較儀表板")
st.caption("探索特徵矩陣 X 與預測標籤 y 的關聯強度與分佈差異")

with st.sidebar:
    st.header("資料與欄位設定")
    uploaded_file = st.file_uploader(
        "上傳自訂 CSV 資料集（選填）",
        type=["csv"],
        help="未上傳時將自動載入專案預設的「房產資料集.csv」。",
    )

    if uploaded_file is not None:
        try:
            raw_df = load_uploaded_dataset(uploaded_file.getvalue(), uploaded_file.name)
            dataset_key = f"upload_{uploaded_file.name}_{len(raw_df)}"
            st.success(f"已載入：{uploaded_file.name}", icon=":material/check_circle:")
        except Exception as exc:
            st.error(f"讀取上傳檔案失敗：{exc}", title="檔案格式錯誤")
            st.stop()
    else:
        if not DEFAULT_CSV_PATH.exists():
            st.error(f"找不到預設資料集：{DEFAULT_CSV_PATH}", title="缺少資料檔案")
            st.stop()
        raw_df = load_default_dataset(str(DEFAULT_CSV_PATH))
        dataset_key = "default_housing"

    all_columns = [str(col) for col in raw_df.columns]
    numeric_all, _ = split_column_types(raw_df, all_columns)

    if not numeric_all:
        st.error("資料集中沒有數值型欄位可作為預測標籤 y，請確認資料內容。", title="無法進行分析")
        st.stop()

    default_label_index = (
        numeric_all.index(DEFAULT_LABEL) if DEFAULT_LABEL in numeric_all else len(numeric_all) - 1
    )
    label_col = st.selectbox(
        "標籤欄位 (Label y)",
        options=numeric_all,
        index=default_label_index,
        key=f"label_col_{dataset_key}",
    )

    available_features = [col for col in all_columns if col != label_col]
    selected_features = st.multiselect(
        "特徵欄位 (Features X)",
        options=available_features,
        default=available_features,
        key=f"feature_cols_{dataset_key}_{label_col}",
    )

    st.divider()
    st.subheader("資料篩選器")

    filtered_df = raw_df.copy()
    selected_num_features, selected_cat_features = split_column_types(filtered_df, selected_features)

    for cat_col in selected_cat_features:
        unique_values = [str(val) for val in filtered_df[cat_col].dropna().unique().tolist()]
        if 1 < len(unique_values) <= 20:
            widget_key = f"filter_cat_{dataset_key}_{cat_col}"
            if 2 <= len(unique_values) <= 5:
                chosen_vals = st.pills(
                    cat_col,
                    options=unique_values,
                    default=unique_values,
                    selection_mode="multi",
                    key=widget_key,
                )
            else:
                chosen_vals = st.multiselect(
                    cat_col,
                    options=unique_values,
                    default=unique_values,
                    key=widget_key,
                )
            filtered_df = pd.DataFrame(
                filtered_df[filtered_df[cat_col].astype(str).isin(chosen_vals)]
            )

    for num_col in selected_num_features:
        col_series = raw_df[num_col].dropna()
        if col_series.empty:
            continue
        min_val = float(cast(float, col_series.min()))
        max_val = float(cast(float, col_series.max()))
        if min_val >= max_val:
            continue

        is_int_col = pd.api.types.is_integer_dtype(raw_df[num_col])
        widget_key = f"filter_num_{dataset_key}_{num_col}"
        if is_int_col:
            low_int, high_int = st.slider(
                num_col,
                min_value=int(min_val),
                max_value=int(max_val),
                value=(int(min_val), int(max_val)),
                key=widget_key,
            )
            low_bound: float = float(low_int)
            high_bound: float = float(high_int)
        else:
            low_bound, high_bound = st.slider(
                num_col,
                min_value=min_val,
                max_value=max_val,
                value=(min_val, max_val),
                key=widget_key,
            )
        num_series = pd.Series(filtered_df[num_col])
        filtered_df = pd.DataFrame(
            filtered_df[(num_series >= low_bound) & (num_series <= high_bound)]
        )

if not selected_features:
    st.warning("請至少在側邊欄選擇一個特徵欄位 (X)，以進行 Feature 與 Label 比較。", title="尚未選擇特徵")
    st.stop()

if filtered_df.empty or pd.Series(filtered_df[label_col]).dropna().empty:
    st.warning("目前的篩選條件下沒有符合的有效標籤資料，請放寬側邊欄的篩選範圍。", title="查無符合資料")
    st.stop()

label_series = pd.Series(filtered_df[label_col]).dropna()
corr_preview_df = (
    compute_label_correlations(filtered_df, selected_num_features, label_col, "pearson")
    if selected_num_features
    else pd.DataFrame()
)

kpi_cols = st.columns(4)
with kpi_cols[0]:
    st.metric(
        "篩選後樣本數",
        f"{len(filtered_df):,} / {len(raw_df):,}",
        icon=":material/dataset:",
        border=True,
        height="stretch",
    )
with kpi_cols[1]:
    st.metric(
        f"{label_col} 平均值",
        format_numeric_value(float(cast(float, label_series.mean()))),
        icon=":material/functions:",
        border=True,
        height="stretch",
    )
with kpi_cols[2]:
    if not corr_preview_df.empty:
        top_row = corr_preview_df.iloc[0]
        top_value = str(top_row["特徵"])
        top_corr_val = float(cast(float, top_row["相關係數"]))
        top_desc = f"r = {top_corr_val:+.2f}"
    else:
        top_value = "無數值特徵"
        top_desc = "— "
    st.metric(
        "最強線性相關特徵",
        top_value,
        delta=top_desc,
        delta_color="off",
        icon=":material/trending_up:",
        border=True,
        height="stretch",
    )
with kpi_cols[3]:
    min_label = format_numeric_value(float(cast(float, label_series.min())))
    max_label = format_numeric_value(float(cast(float, label_series.max())))
    st.metric(
        f"{label_col} 範圍",
        f"{min_label} ~ {max_label}",
        icon=":material/straighten:",
        border=True,
        height="stretch",
    )

with st.container(border=True):
    header_col, control_col = st.columns([2.2, 1.2], vertical_alignment="center")
    with header_col:
        st.subheader("數值特徵與標籤相關性分析", anchor=False)
        st.caption("比較各數值特徵與目標標籤之間的關聯強度與方向，以及特徵彼此間的共線性。")
    with control_col:
        corr_label = st.segmented_control(
            "相關係數方法",
            options=list(CORRELATION_METHODS.keys()),
            default="Pearson 線性相關",
            key="corr_method_choice",
        )
    corr_method = CORRELATION_METHODS[corr_label or "Pearson 線性相關"]

    if not selected_num_features:
        st.info("目前未選取任何數值型特徵，請在側邊欄納入數值特徵以檢視相關性排名與熱力圖。", title="尚無數值特徵")
    elif len(filtered_df) < 2:
        st.info("篩選後的樣本數少於 2 筆，無法計算相關係數。", title="樣本數不足")
    else:
        corr_ranking_df = compute_label_correlations(filtered_df, selected_num_features, label_col, corr_method)
        ordered_num_cols = [*selected_num_features, label_col]
        corr_long_df = compute_correlation_matrix_long(filtered_df, ordered_num_cols, corr_method)

        if corr_ranking_df.empty:
            st.info("目前篩選區間內特徵數值沒有變異（標準差為 0），無法計算相關係數。", title="無法計算相關係數")
        else:
            left_chart_col, right_chart_col = st.columns([1.0, 1.15])
            with left_chart_col:
                st.markdown("**特徵 vs 標籤相關係數排名**")
                st.altair_chart(
                    build_correlation_bar_chart(corr_ranking_df, label_col),
                    alt=f"{label_col} 與各數值特徵的 {corr_method} 相關係數排名長條圖",
                )
            with right_chart_col:
                st.markdown("**特徵與標籤相關性熱力圖**")
                st.altair_chart(
                    build_correlation_heatmap(corr_long_df, ordered_num_cols),
                    alt="數值特徵與標籤的相關係數矩陣熱力圖",
                )

with st.container(border=True):
    cat_header_col, cat_control_col = st.columns([2.2, 1.2], vertical_alignment="center")
    with cat_header_col:
        st.subheader("類別特徵對標籤的分佈比較", anchor=False)
        st.caption("觀察不同類別在目標標籤上的中位數、四分位距、離散程度與平均水準差異。")

    if not selected_cat_features:
        st.info("目前未選取任何類別型特徵，請在側邊欄納入類別特徵以檢視分佈比較圖表。", title="尚無類別特徵")
    else:
        with cat_control_col:
            if len(selected_cat_features) == 1:
                chosen_cat_col = selected_cat_features[0]
                st.caption(f"目前比較類別欄位：**{chosen_cat_col}**")
            elif len(selected_cat_features) <= 5:
                chosen_cat_col = (
                    st.segmented_control(
                        "選擇類別特徵",
                        options=selected_cat_features,
                        default=selected_cat_features[0],
                        key="chosen_cat_col_seg",
                    )
                    or selected_cat_features[0]
                )
            else:
                chosen_cat_col = st.selectbox(
                    "選擇類別特徵",
                    options=selected_cat_features,
                    key="chosen_cat_col_select",
                )

        dist_col, mean_col = st.columns(2)
        with dist_col:
            st.markdown(f"**各 {chosen_cat_col} 的 {label_col} 分佈（箱型圖與樣本點）**")
            st.altair_chart(
                build_category_boxplot(filtered_df, chosen_cat_col, label_col),
                alt=f"依 {chosen_cat_col} 分組的 {label_col} 箱型分佈圖",
            )
        with mean_col:
            st.markdown(f"**各 {chosen_cat_col} 的 {label_col} 平均值比較**")
            summary_chart, summary_df = build_category_summary_chart(filtered_df, chosen_cat_col, label_col)
            st.altair_chart(
                summary_chart,
                alt=f"依 {chosen_cat_col} 分組的 {label_col} 平均值長條圖",
            )

        cat_summary_expander = st.expander(
            "檢視各類別統計摘要表",
            key="cat_summary_expander",
            on_change="rerun",
        )
        if cat_summary_expander.open:
            with cat_summary_expander:
                st.dataframe(
                    summary_df,
                    hide_index=True,
                    column_config={
                        "樣本數": st.column_config.NumberColumn("樣本數", format="%d"),
                        "平均值": st.column_config.NumberColumn("平均值", format="%,.2f"),
                        "中位數": st.column_config.NumberColumn("中位數", format="%,.2f"),
                        "最小值": st.column_config.NumberColumn("最小值", format="%,.2f"),
                        "最大值": st.column_config.NumberColumn("最大值", format="%,.2f"),
                    },
                    alt=f"依 {chosen_cat_col} 分組的 {label_col} 統計摘要",
                )

with st.container(border=True):
    st.subheader("篩選後資料明細（特徵矩陣 X 與標籤 y）", anchor=False)
    st.caption(
        f"特徵矩陣 X 形狀：({len(filtered_df)}, {len(selected_features)})　｜　"
        f"標籤向量 y 形狀：({len(filtered_df)},)"
    )
    display_cols = [*selected_features, label_col]
    display_df = pd.DataFrame(filtered_df[display_cols]).copy()
    st.dataframe(
        display_df,
        hide_index=True,
        alt="篩選後的特徵矩陣 X 與標籤向量 y 資料明細表",
    )
