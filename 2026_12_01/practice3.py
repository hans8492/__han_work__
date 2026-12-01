import altair as alt
import streamlit as st

st.set_page_config(
    page_title="營運總覽｜Northstar",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.caption("NORTHSTAR  /  INSIGHT STUDIO")

title_col, badge_col = st.columns([5, 1], vertical_alignment="center")
with title_col:
    st.title("營運總覽", anchor=False)
    st.caption("掌握近期營運表現，快速看見值得關注的變化。")
with badge_col:
    st.badge("展示模式", icon=":material/visibility:", color="violet")

st.caption("以下皆為介面示意數值，未連接實際資料。")

metric_columns = st.columns(4)
metrics = [
    ("本月營收", "NT$ 1.28M", "+12.8%", "較上月"),
    ("訂單數", "2,486", "+8.4%", "較上月"),
    ("平均客單價", "NT$ 515", "+3.2%", "較上月"),
    ("回購率", "38.6%", "+2.1%", "較上月"),
]

for column, (label, value, delta, comparison) in zip(metric_columns, metrics):
    with column:
        st.metric(label, value, delta, delta_description=comparison, border=True)

st.space("large")

chart_column, insight_column = st.columns([1.8, 1], gap="large")
with chart_column:
    with st.container(border=True):
        st.subheader("營收趨勢", anchor=False)
        st.caption("近 6 個月 · 示意資料")
        revenue_chart = (
            alt.Chart(
                {
                    "values": [
                        {"月份": "7 月", "營收": 42},
                        {"月份": "8 月", "營收": 48},
                        {"月份": "9 月", "營收": 45},
                        {"月份": "10 月", "營收": 59},
                        {"月份": "11 月", "營收": 66},
                        {"月份": "12 月", "營收": 78},
                    ]
                }
            )
            .mark_bar(color="#6D7CF5")
            .encode(
                x=alt.X(
                    "月份:N",
                    sort=["7 月", "8 月", "9 月", "10 月", "11 月", "12 月"],
                    axis=alt.Axis(labelAngle=0, title=None, tickSize=0),
                ),
                y=alt.Y(
                    "營收:Q",
                    axis=alt.Axis(title=None, gridColor="#EEF0F4"),
                ),
                tooltip=["月份:N", "營收:Q"],
            )
            .properties(height=280)
        )
        st.altair_chart(
            revenue_chart,
            width="stretch",
            alt="近六個月營收逐步成長的示意圖",
        )

with insight_column:
    with st.container(border=True):
        st.subheader("本月亮點", anchor=False)
        st.markdown("#### 回購表現穩定成長")
        st.write("回購率較上月提升 **2.1 個百分點**，會員回訪表現持續向上。")
        st.progress(0.72, text="本月營收目標進度　72%")
        st.caption("目標進度同為示意內容")

st.space("medium")

activity_column, channel_column = st.columns(2, gap="large")
with activity_column:
    with st.container(border=True):
        st.subheader("近期動態", anchor=False)
        st.table(
            [
                {"動態": "新品系列上架", "狀態": "已完成", "時間": "今天 10:24"},
                {"動態": "會員回饋活動", "狀態": "進行中", "時間": "昨天 16:40"},
                {"動態": "月度報表整理", "狀態": "待處理", "時間": "11 月 28 日"},
            ]
        )

with channel_column:
    with st.container(border=True):
        st.subheader("營收來源", anchor=False)
        st.caption("來源占比 · 示意資料")
        st.progress(0.46, text="線上商店　46%")
        st.progress(0.31, text="實體門市　31%")
        st.progress(0.23, text="合作通路　23%")
