"""客戶違約資料集：抽樣方式與類別分佈視覺化（一頁式 Streamlit App）。

對應 notebook：2026_12_10/practice1.ipynb
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from sklearn.model_selection import train_test_split

st.set_page_config(
    page_title="客戶違約｜抽樣與類別分佈",
    page_icon=":material/analytics:",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "客戶違約資料集.csv"
FEATURES = ["年齡", "年收入_萬元", "信用評分"]
LABEL = "是否違約"
NORMAL = "正常"
DEFAULT = "違約"
ORDER = ["原始母體", "隨機抽樣測試集", "分層抽樣測試集"]

# 與類別語意一致：正常＝藍、違約＝紅
LABEL_COLORS = alt.Scale(domain=[NORMAL, DEFAULT], range=["#2563eb", "#dc2626"])
BAR_COLORS = alt.Scale(
    domain=ORDER, range=["#94a3b8", "#f59e0b", "#2563eb"]
)


@st.cache_data(show_spinner="正在讀取客戶違約資料集…")
def load_data(path: str) -> pd.DataFrame:
    """讀取 CSV；檔案含 BOM，使用 utf-8-sig 避免欄位名稱出現 \ufeff。"""
    return pd.read_csv(path, encoding="utf-8-sig")


@st.cache_data(show_spinner=False)
def compare_sampling(
    df: pd.DataFrame,
    test_size: float,
    seed_random: int,
    seed_stratified: int,
) -> tuple[pd.DataFrame, float]:
    """比較一般隨機抽樣與分層抽樣之測試集違約比例。"""
    X = df[FEATURES]
    y = df[LABEL]

    _, _, _, y_test_r = train_test_split(
        X, y, test_size=test_size, random_state=seed_random
    )
    _, _, _, y_test_s = train_test_split(
        X, y, test_size=test_size, random_state=seed_stratified, stratify=y
    )

    orig_ratio = float(y.eq(DEFAULT).mean())
    compare = pd.DataFrame(
        {
            "資料集類型": ORDER,
            "違約比例": [
                orig_ratio * 100,
                float(y_test_r.eq(DEFAULT).mean()) * 100,
                float(y_test_s.eq(DEFAULT).mean()) * 100,
            ],
            "違約筆數": [
                int(y.eq(DEFAULT).sum()),
                int(y_test_r.eq(DEFAULT).sum()),
                int(y_test_s.eq(DEFAULT).sum()),
            ],
            "樣本數": [len(y), len(y_test_r), len(y_test_s)],
        }
    )
    return compare, orig_ratio


df = load_data(str(DATA_PATH))

# ---------------------------------------------------------------------------
# 側邊欄：抽樣參數
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("抽樣參數", divider=True)

    test_size_pct = st.slider(
        "測試集比例",
        min_value=10,
        max_value=50,
        value=20,
        step=5,
        format="%d%%",
        help="測試集佔全部資料的比例，其餘作為訓練集。",
        key="test_size_pct",
    )
    seed_random = int(
        st.number_input(
            "一般隨機抽樣亂數種子",
            min_value=0,
            max_value=9999,
            value=321,
            step=1,
            help="固定種子讓每次抽樣結果可重現。",
            key="seed_random",
        )
    )
    seed_stratified = int(
        st.number_input(
            "分層抽樣亂數種子",
            min_value=0,
            max_value=9999,
            value=123,
            step=1,
            key="seed_stratified",
        )
    )
    show_baseline = st.toggle(
        "顯示母體違約基準線", value=True, key="show_baseline"
    )

    st.divider()
    st.caption(
        "資料來源：`客戶違約資料集.csv`（100 筆）。"
        "違約屬少數類別，屬於類別不平衡資料。"
    )

compare, orig_ratio = compare_sampling(
    df, test_size_pct / 100, seed_random, seed_stratified
)
orig = float(compare.loc[0, "違約比例"])
rand = float(compare.loc[1, "違約比例"])
strat = float(compare.loc[2, "違約比例"])

# ---------------------------------------------------------------------------
# 頁首與 KPI
# ---------------------------------------------------------------------------
st.title("客戶違約資料集：抽樣方式與類別分佈")
st.caption(
    "同一份資料、兩種抽樣方式，觀察測試集的違約比例是否偏離母體。"
    "調整左側參數即可即時比較。"
)


def _delta_text(ratio: float) -> str:
    return f"較母體 {ratio - orig:+.1f} 個百分點"


k1, k2, k3, k4 = st.columns(4, gap="small", border=True)
k1.metric("資料總筆數", f"{len(df):,} 筆", "3 個特徵欄位", delta_color="off")
k2.metric(
    "母體違約比例",
    f"{orig:.1f}%",
    f"{int(compare.loc[0, '違約筆數'])} 筆違約",
    delta_color="off",
)
k3.metric("隨機抽樣測試集", f"{rand:.1f}%", _delta_text(rand), delta_color="off")
k4.metric("分層抽樣測試集", f"{strat:.1f}%", _delta_text(strat), delta_color="off")

# ---------------------------------------------------------------------------
# 主圖：抽樣方式對違約比例的影响
# ---------------------------------------------------------------------------
left, right = st.columns([1.55, 1], gap="large")

with left:
    with st.container(border=True):
        st.subheader("抽樣方式對測試集違約比例的影響")

        y_max = max(float(compare["違約比例"].max()), orig) * 1.5
        base = alt.Chart(compare)

        bars = base.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
            x=alt.X(
                "資料集類型:N",
                sort=ORDER,
                title=None,
                axis=alt.Axis(labelAngle=0, labelFontSize=12),
            ),
            y=alt.Y(
                "違約比例:Q",
                title="違約樣本比例 (%)",
                scale=alt.Scale(domain=[0, y_max]),
            ),
            color=alt.Color("資料集類型:N", scale=BAR_COLORS, legend=None),
            tooltip=[
                alt.Tooltip("資料集類型:N", title="資料集"),
                alt.Tooltip("違約比例:Q", format=".1f", title="違約比例 (%)"),
                alt.Tooltip("違約筆數:Q", title="違約筆數"),
                alt.Tooltip("樣本數:Q", title="樣本數"),
            ],
        )

        labels = base.mark_text(dy=-11, fontSize=12, fontWeight="bold").encode(
            x=alt.X("資料集類型:N", sort=ORDER),
            y=alt.Y("違約比例:Q"),
            text=alt.Text("違約比例:Q", format=".1f"),
        )

        layers = [bars, labels]
        if show_baseline:
            rule_df = pd.DataFrame({"母體基準": [orig]})
            layers.append(
                alt.Chart(rule_df)
                .mark_rule(color="#dc2626", strokeDash=[6, 4], strokeWidth=2)
                .encode(
                    y=alt.Y("母體基準:Q"),
                    tooltip=[alt.Tooltip("母體基準:Q", format=".1f", title="母體基準 (%)")],
                )
            )

        chart = alt.layer(*layers).properties(height=330)
        st.altair_chart(
            chart,
            alt="長條圖比較原始母體、隨機抽樣與分層抽樣測試集的違約比例",
        )
        baseline_note = (
            f"紅色虛線為原始母體違約比例 {orig:.1f}%；分層抽樣應貼齊基準線。"
            if show_baseline
            else f"原始母體違約比例為 {orig:.1f}%。"
        )
        st.caption(baseline_note)

with right:
    with st.container(border=True):
        st.subheader("原始資料類別分佈")

        dist = (
            df[LABEL]
            .value_counts()
            .rename_axis("類別")
            .reset_index(name="筆數")
        )
        dist["比例"] = dist["筆數"] / dist["筆數"].sum()

        donut = (
            alt.Chart(dist)
            .mark_arc(innerRadius=72, outerRadius=112, cornerRadius=4, padAngle=0.03)
            .encode(
                theta=alt.Theta("筆數:Q", stack=True),
                color=alt.Color(
                    "類別:N",
                    scale=LABEL_COLORS,
                    legend=alt.Legend(title=None, orient="bottom"),
                ),
                tooltip=[
                    alt.Tooltip("類別:N"),
                    alt.Tooltip("筆數:Q"),
                    alt.Tooltip("比例:Q", format=".1%"),
                ],
            )
            .properties(height=270)
        )
        st.altair_chart(donut, alt="甜甜圈圖顯示正常與違約樣本的比例，違約僅約一成五")

        normal_n = int(df[LABEL].eq(NORMAL).sum())
        default_n = int(df[LABEL].eq(DEFAULT).sum())
        st.caption(
            f"正常 {normal_n} 筆（{normal_n / len(df):.1%}）、"
            f"違約 {default_n} 筆（{default_n / len(df):.1%}），類別明顯不平衡。"
        )

# ---------------------------------------------------------------------------
# 特徵分佈：違約 vs 正常
# ---------------------------------------------------------------------------
c1, c2 = st.columns(2, gap="large")

with c1:
    with st.container(border=True):
        st.subheader("年齡與年收入的關聯")
        scatter = (
            alt.Chart(df)
            .mark_circle(size=75, opacity=0.72, stroke="#ffffff", strokeWidth=0.6)
            .encode(
                x=alt.X("年齡:Q", title="年齡", scale=alt.Scale(zero=False)),
                y=alt.Y(
                    "年收入_萬元:Q",
                    title="年收入（萬元）",
                    scale=alt.Scale(zero=False),
                ),
                color=alt.Color(
                    f"{LABEL}:N",
                    scale=LABEL_COLORS,
                    legend=alt.Legend(title=None, orient="top"),
                ),
                tooltip=[
                    alt.Tooltip("年齡:Q", title="年齡"),
                    alt.Tooltip("年收入_萬元:Q", title="年收入（萬元）"),
                    alt.Tooltip("信用評分:Q", title="信用評分"),
                    alt.Tooltip(f"{LABEL}:N", title="是否違約"),
                ],
            )
            .properties(height=300)
        )
        st.altair_chart(
            scatter,
            alt="散佈圖顯示年齡與年收入，以顏色區分正常與違約客戶",
        )
        st.caption("違約點散落在各族群，年收入與年齡並非單獨的判斷依據。")

with c2:
    with st.container(border=True):
        st.subheader("信用評分分佈")
        hist = (
            alt.Chart(df)
            .mark_bar(opacity=0.65, cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
            .encode(
                x=alt.X(
                    "信用評分:Q",
                    bin=alt.Bin(maxbins=20),
                    title="信用評分",
                ),
                y=alt.Y("count():Q", title="筆數", stack=None),
                color=alt.Color(
                    f"{LABEL}:N",
                    scale=LABEL_COLORS,
                    legend=alt.Legend(title=None, orient="top"),
                ),
                tooltip=[
                    alt.Tooltip("信用評分:Q", bin=True, title="信用評分區間"),
                    alt.Tooltip("count():Q", title="筆數"),
                ],
            )
            .properties(height=300)
        )
        st.altair_chart(hist, alt="直方圖比較正常與違約客戶的信用評分分佈")
        st.caption("兩類客戶的信用評分高度重疊，單一特徵難以完全區分違約風險。")

# ---------------------------------------------------------------------------
# 資料表與結論
# ---------------------------------------------------------------------------
with st.expander("查看原始資料與比較結果", icon=":material/table:"):
    st.markdown("**抽樣比較結果**")
    st.dataframe(
        compare,
        hide_index=True,
        column_config={
            "違約比例": st.column_config.NumberColumn("違約比例", format="%.1f%%"),
            "違約筆數": st.column_config.NumberColumn("違約筆數", format="%d"),
            "樣本數": st.column_config.NumberColumn("樣本數", format="%d"),
        },
        alt="原始母體、隨機抽樣與分層抽樣測試集的違約比例比較表",
    )

    st.markdown("**原始資料（前 20 筆）**")
    st.dataframe(
        df.head(20),
        hide_index=True,
        alt="客戶違約資料集前 20 筆",
    )
    st.download_button(
        "下載完整資料集",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="客戶違約資料集.csv",
        mime="text/csv",
        icon=":material/download:",
    )

if abs(rand - strat) < 1e-9:
    st.info(
        f"本次參數下，兩種抽樣得到相同的測試集違約比例（{rand:.1f}%）。"
        "換一組亂數種子或調整測試集比例，就能看到分層抽樣的穩定效果。",
        icon=":material/lightbulb:",
        title="小提醒",
    )
else:
    gap_pp = abs(rand - strat)
    st.info(
        f"在類別不平衡資料中，`stratify=y` 會讓測試集維持母體比例："
        f"分層抽樣 {strat:.1f}%，隨機抽樣 {rand:.1f}%，"
        f"兩者相差 {gap_pp:.1f} 個百分點。",
        icon=":material/lightbulb:",
        title="重點結論",
    )

st.caption("以 practice1.ipynb 的資料與邏輯改寫；圖表使用 Altair，會自動跟隨 Streamlit 主題。")
