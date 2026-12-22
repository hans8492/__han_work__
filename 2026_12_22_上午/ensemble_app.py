"""集成學習（Ensemble Learning）互動介面。

不用寫程式就能體驗：多數決、決策邊界、樹的數量與真實資料比較。
所有計算邏輯都放在 ensemble_core.py，這裡只負責顯示與互動。
"""

import sys
from pathlib import Path

# 讓本檔案被 Streamlit 或 AppTest 從專案根目錄啟動時，也能找到同資料夾的 core 模組
sys.path.insert(0, str(Path(__file__).resolve().parent))

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split

from ensemble_core import (
    build_model,
    compare_models,
    majority_vote_accuracy,
    make_moons_data,
)

SECTIONS = ["群眾的智慧", "決策邊界", "樹的數量", "真實資料比較"]

# 每種集成方法在「決策邊界」區塊支援的調整參數（不支援的參數不顯示）
METHOD_PARAMS = {
    "Bagging": ("n_estimators", "max_depth"),
    "隨機森林": ("n_estimators", "max_depth"),
    "AdaBoost": ("n_estimators",),
    "Gradient Boosting": ("n_estimators",),
    "Voting": (),
    "Stacking": (),
}
METHODS = list(METHOD_PARAMS.keys())
ENSEMBLE_NAMES = ["Bagging", "隨機森林", "AdaBoost", "Gradient Boosting", "Voting", "Stacking"]

# 每種方法用 1 到 2 句白話說明怎麼運作（顯示在選擇方法的下方）
METHOD_EXPLAIN = {
    "Bagging": "從訓練資料反覆取後放回抽樣，每份樣本各訓練一棵樹，再一起投票。單棵樹容易受個別樣本影響，投票能把這種不穩定平均掉。",
    "隨機森林": "很多棵樹一起投票，但每棵樹分裂時只能從隨機選的一部分特徵找答案。樹之間更不一樣，錯誤比較不會全擠在同一邊。",
    "AdaBoost": "一棵接一棵深度很淺的樹（樹樁）依序學習，每一輪特別盯著前面答錯的樣本，最後再依權重合起來。",
    "Gradient Boosting": "一棵接一棵樹接力修正前面的錯誤，每棵新樹學的是前面預測還差多少，最後全部加起來。",
    "Voting": "樹、邏輯迴歸和 KNN 三個不同模型同時猜，把它們的機率平均後選最大，不依賴單一模型一個人說了算。",
    "Stacking": "先由三個模型猜，再有一個小裁判（第二層）學習什麼情況下該相信誰；裁判用折外預測學習，避免模型自我感覺良好。",
}


# ------------------------- 快取資料與計算 -------------------------

@st.cache_data(max_entries=64, show_spinner=False)
def load_moons(noise):
    """產生雙月形資料並切分（noise 已四捨五入到小數兩位，方便快取）。"""
    X, y = make_moons_data(n_samples=500, noise=noise, seed=42)
    return train_test_split(
        X, y, test_size=0.3, stratify=y, random_state=42
    )


@st.cache_data(max_entries=32, show_spinner=False)
def boundary_result(method, n_estimators, max_depth, noise):
    """訓練單棵決策樹與所選方法，並在網格上計算決策邊界。

    回傳兩張圖的背景資料（網格預測）、訓練點資料與準確率。
    左右兩張圖使用同一組座標範圍（由函式回傳 min 與 max）。
    """
    X_train, X_test, y_train, y_test = load_moons(noise)

    single = build_model("單棵決策樹", seed=42).fit(X_train, y_train)
    if method in ("Bagging", "隨機森林"):
        selected = build_model(
            method, n_estimators=n_estimators, max_depth=max_depth, seed=42
        )
    elif method in ("AdaBoost", "Gradient Boosting"):
        selected = build_model(method, n_estimators=n_estimators, seed=42)
    else:  # Voting 與 Stacking 沒有樹數量與深度滑桿
        selected = build_model(method, seed=42)
    selected.fit(X_train, y_train)

    scores = {
        "single_train": float(single.score(X_train, y_train)),
        "single_test": float(single.score(X_test, y_test)),
        "selected_train": float(selected.score(X_train, y_train)),
        "selected_test": float(selected.score(X_test, y_test)),
        "test_n": int(len(y_test)),
    }

    # 用足夠細的網格畫決策邊界（110 x 110)，座標範圍左右圖完全相同
    x_min, x_max = float(X_train[:, 0].min() - 0.3), float(X_train[:, 0].max() + 0.3)
    y_min, y_max = float(X_train[:, 1].min() - 0.3), float(X_train[:, 1].max() + 0.3)
    xs = np.linspace(x_min, x_max, 110)
    ys = np.linspace(y_min, y_max, 110)
    x_edges = np.linspace(x_min, x_max, 111)
    y_edges = np.linspace(y_min, y_max, 111)
    xx, yy = np.meshgrid(xs, ys)
    grid = np.c_[xx.ravel(), yy.ravel()]

    def grid_frame(model):
        pred = model.predict(grid)
        return pd.DataFrame(
            {
                "特徵 1": grid[:, 0],
                "特徵 2": grid[:, 1],
                # 矩形格子的四條邊界，底圖會用 mark_rect 畫，不會用方塊點重疊
                "x左": np.tile(x_edges[:-1], len(ys)),
                "x右": np.tile(x_edges[1:], len(ys)),
                "y下": np.repeat(y_edges[:-1], len(xs)),
                "y上": np.repeat(y_edges[1:], len(xs)),
                "預測類別": [f"類別 {int(v)}" for v in pred],
            }
        )

    train_frame = pd.DataFrame(
        {
            "特徵 1": X_train[:, 0],
            "特徵 2": X_train[:, 1],
            "真實類別": [f"類別 {int(v)}" for v in y_train],
        }
    )
    return (
        grid_frame(single),
        grid_frame(selected),
        train_frame,
        scores,
        (x_min, x_max, y_min, y_max),
    )


@st.cache_data(max_entries=4, show_spinner=False)
def tree_count_curve():
    """在雙月形資料上，計算隨機森林與 AdaBoost 的樹數量對測試準確率的影響。"""
    X_train, X_test, y_train, y_test = load_moons(0.30)
    rows = []
    for method in ("隨機森林", "AdaBoost"):
        for n_trees in (1, 5, 10, 20, 50, 100, 200):
            model = build_model(method, n_estimators=n_trees, seed=42).fit(
                X_train, y_train
            )
            rows.append(
                {
                    "方法": method,
                    "樹的數量": n_trees,
                    "測試集準確率": float(model.score(X_test, y_test)),
                }
            )
    return pd.DataFrame(rows)


@st.cache_data(max_entries=2, show_spinner=False)
def breast_comparison():
    """用乳癌資料做 5 折交叉驗證比較（結果會被快取，第二次進入不用重算）。"""
    data = load_breast_cancer()
    return compare_models(data.data, data.target, seed=42)


# ------------------------- 圖表建構 -------------------------

def boundary_chart(background, train_frame, ranges, title):
    """建立一張決策邊界圖：底色是網格預測，點是訓練樣本。

    類別不只靠顏色區分：散點的真實類別同時用顏色與形狀表示。
    """
    x_min, x_max, y_min, y_max = ranges
    x_scale = alt.Scale(domain=[x_min, x_max])
    y_scale = alt.Scale(domain=[y_min, y_max])
    class_labels = ["類別 0", "類別 1"]
    # 配色明確指定：類別 0 用橘色系、類別 1 用藍色系；背景淺色、樣本點深色
    bg_scale = alt.Scale(domain=class_labels, range=["#FDBF6F", "#A6CEE3"])
    pt_scale = alt.Scale(domain=class_labels, range=["#E66101", "#0571B0"])
    shape_scale = alt.Scale(domain=class_labels, range=["circle", "square"])

    base = (
        alt.Chart(background)
        .mark_rect()
        .encode(
            x=alt.X("x左:Q", title="特徵 1", scale=x_scale),
            x2=alt.X2("x右:Q"),
            y=alt.Y("y下:Q", title="特徵 2", scale=y_scale),
            y2=alt.Y2("y上:Q"),
            color=alt.Color(
                "預測類別:N", title="預測類別（背景）", scale=bg_scale
            ),
            tooltip=[
                alt.Tooltip("特徵 1:Q", format=".2f"),
                alt.Tooltip("特徵 2:Q", format=".2f"),
                "預測類別:N",
            ],
        )
    )
    points = (
        alt.Chart(train_frame)
        .mark_point(filled=True, size=55, stroke="black", strokeWidth=0.6)
        .encode(
            x=alt.X("特徵 1:Q", scale=x_scale),
            y=alt.Y("特徵 2:Q", scale=y_scale),
            # 樣本點沿用同色系深色（圖例不重複顯示，用下方形狀圖例說明真實類別）
            color=alt.Color("真實類別:N", scale=pt_scale, legend=None),
            shape=alt.Shape(
                "真實類別:N",
                title="真實類別（形狀）",
                scale=shape_scale,
            ),
            tooltip=["特徵 1:Q", "特徵 2:Q", "真實類別:N"],
        )
    )
    # 兩個圖層的顏色比例尺獨立：底圖用淺色、樣本點用深色，不互相衝突
    return (
        (base + points)
        .resolve_scale(color="independent")
        .properties(title=title, height=380)
    )


# ------------------------- 主畫面 -------------------------

st.set_page_config(page_title="集成學習互動實驗室", layout="wide")
st.title("集成學習互動實驗室")
st.markdown(
    "不用寫程式，調整滑桿與選項，就能看見「很多模型合起來」如何影響預測。"
    "這個介面只執行你選到的那一個區塊。"
)

section = st.segmented_control(
    "選擇要探索的區塊",
    SECTIONS,
    default=SECTIONS[0],
    key="section",
    required=True,
    width="stretch",
)
if section is None:  # required=True 時正常不會發生，這行只是保險
    section = SECTIONS[0]

# ------------------------- 區塊 1：群眾的智慧 -------------------------
if section == "群眾的智慧":
    st.header("群眾的智慧")
    st.markdown(
        "假設每位投票者各自答對的機率是 p，而且彼此獨立，"
        "用多數決（majority vote）表決時，整體答對率會不會比單一個人高？"
    )

    col_n, col_p = st.columns(2)
    with col_n:
        n_voters = st.slider(
            "投票者人數 n（只能是奇數）",
            min_value=1,
            max_value=101,
            value=11,
            step=2,
            key="voters",
            format="%d",
            help="人數必須是奇數，才不會出現票數打平的狀況。",
        )
    with col_p:
        p_correct = st.slider(
            "每位投票者答對率 p",
            min_value=0.30,
            max_value=0.90,
            value=0.60,
            step=0.01,
            key="voter_p",
            format="%.2f",
            help="p 是單一個人答對的機率。小於 0.5 代表比亂猜還差。",
        )
    st.caption(
        "操作建議：先把 p 拖到 0.60，逐漸增加人數看曲線；"
        "再把 p 拖到小於 0.50，看人越多會發生什麼事。"
    )

    majority_acc = majority_vote_accuracy(int(n_voters), float(p_correct))
    diff = majority_acc - float(p_correct)

    m1, m2, m3 = st.columns(3)
    m1.metric("多數決正確率", f"{majority_acc:.3f}")
    m2.metric("單一投票者答對率 p", f"{float(p_correct):.2f}")
    m3.metric("比單一投票者高或低多少", f"{diff:+.3f}")

    curve_df = pd.DataFrame(
        {
            "投票者人數": list(range(1, 102, 2)),
            "多數決正確率": [
                majority_vote_accuracy(n, float(p_correct)) for n in range(1, 102, 2)
            ],
        }
    )
    current_df = pd.DataFrame(
        {"投票者人數": [int(n_voters)], "多數決正確率": [majority_acc]}
    )
    single_df = pd.DataFrame({"單一投票者答對率": [float(p_correct)]})
    line = (
        alt.Chart(curve_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("投票者人數:Q", title="投票者人數 n（奇數）"),
            y=alt.Y(
                "多數決正確率:Q",
                title="正確率",
                scale=alt.Scale(domain=[0, 1]),
            ),
            tooltip=[
                alt.Tooltip("投票者人數:Q", title="人數 n"),
                alt.Tooltip("多數決正確率:Q", format=".3f"),
            ],
        )
    )
    rule = (
        alt.Chart(single_df)
        .mark_rule(color="gray", strokeDash=[5, 5])
        .encode(y=alt.Y("單一投票者答對率:Q"))
    )
    current = (
        alt.Chart(current_df)
        .mark_point(shape="diamond", filled=True, size=160, color="black")
        .encode(
            x="投票者人數:Q",
            y="多數決正確率:Q",
            tooltip=[
                alt.Tooltip("投票者人數:Q", title="目前人數"),
                alt.Tooltip("多數決正確率:Q", format=".3f", title="目前正確率"),
            ],
        )
    )
    st.altair_chart(
        (line + rule + current).properties(height=380),
        width="stretch",
        key="voters_chart",
        alt="投票者人數越多時多數決正確率的變化折線圖，含目前滑桿位置",
    )
    st.caption(
        f"灰色虛線代表單一投票者（高度固定在 p={float(p_correct):.2f}）；"
        "黑色菱形是目前滑桿選的位置。"
    )

    if float(p_correct) < 0.5:
        st.warning(
            "每位投票者答對率小於 0.5 時，錯誤會被多數決放大：人越多，正確率反而越低。",
            title="人越多不一定越好",
        )

    if int(n_voters) == 1:
        conclusion = (
            "只有一位投票者時，多數決就是這個人自己投票，"
            "所以正確率和單一投票者相同。"
        )
    elif float(p_correct) > 0.5:
        conclusion = (
            f"人數增加時正確率上升，目前 n={int(n_voters)} 時比單一個人高 {diff:.3f}。"
        )
    elif float(p_correct) < 0.5:
        conclusion = (
            f"人數增加時正確率下降，目前 n={int(n_voters)} 時比單一個人低 {abs(diff):.3f}，"
            "所以人多不一定比較好。"
        )
    else:
        conclusion = "p 剛好等於 0.5 時，多數決正確率不會變，仍是 0.500 左右。"
    if int(n_voters) == 1:
        diff_text = "與單一個人相同"
    else:
        diff_text = f"與單一個人差 {diff:+.3f}"
    st.markdown(
        f"**觀察重點**：目前 n={int(n_voters)}、p={float(p_correct):.2f}，"
        f"多數決正確率約 {majority_acc:.3f}，{diff_text}。{conclusion}"
        "這個結論的前提是錯誤彼此獨立；真實模型共用同一份訓練資料，錯誤往往相關，好處會打折扣。"
    )

# ------------------------- 區塊 2：決策邊界 -------------------------
elif section == "決策邊界":
    st.header("決策邊界")
    st.markdown(
        "左邊是一棵不限深度的決策樹，右邊是你選的集成方法，"
        "並列比較兩者在雙月形資料上的決策邊界與準確率。"
    )

    method = st.selectbox(
        "選擇集成方法",
        METHODS,
        index=0,
        key="method",
        help="右圖要顯示的集成方法；左圖固定是單棵決策樹。選好後，下面只會出現這個方法用得到的滑桿。",
    )
    st.markdown(f"**{method} 怎麼運作**：{METHOD_EXPLAIN[method]}")

    params = METHOD_PARAMS[method]
    n_estimators = None
    max_depth = None
    control_cols = st.columns(3)
    if "n_estimators" in params:
        with control_cols[0]:
            n_estimators = st.slider(
                "樹的數量 n_estimators",
                min_value=1,
                max_value=200,
                value=100,
                step=1,
                key="n_estimators",
                format="%d",
            )
    if "max_depth" in params:
        with control_cols[1]:
            max_depth = st.slider(
                "樹的最大深度 max_depth",
                min_value=1,
                max_value=15,
                value=5,
                step=1,
                key="max_depth",
                format="%d",
            )
    with control_cols[2]:
        noise = st.slider(
            "資料雜訊 noise",
            min_value=0.10,
            max_value=0.50,
            value=0.30,
            step=0.01,
            key="noise",
            format="%.2f",
            help="雜訊越大，點的位置越隨機偏移（不是翻轉標籤），問題越難。",
        )
    st.caption(
        "操作建議：先維持預設值比較左右兩圖，再逐一拖動滑桿到最小與最大值，"
        "觀察右邊邊界、訓練與測試準確率如何變化。"
    )

    bg_single, bg_selected, train_frame, scores, ranges = boundary_result(
        method, n_estimators, max_depth, round(float(noise), 2)
    )

    left_col, right_col = st.columns(2)
    with left_col:
        st.subheader("單棵決策樹（不限深度）")
        t1, t2 = st.columns(2)
        t1.metric("訓練集準確率", f"{scores['single_train']:.3f}")
        t2.metric("測試集準確率", f"{scores['single_test']:.3f}")
        st.altair_chart(
            boundary_chart(bg_single, train_frame, ranges, "單棵決策樹的決策邊界"),
            width="stretch",
            key="boundary_single_chart",
            alt="單棵不限深度決策樹決策邊界圖，圓點與方點分別代表真實類別 0 與 1",
        )
    with right_col:
        st.subheader(f"所選方法：{method}")
        t1, t2 = st.columns(2)
        t1.metric("訓練集準確率", f"{scores['selected_train']:.3f}")
        t2.metric("測試集準確率", f"{scores['selected_test']:.3f}")
        st.altair_chart(
            boundary_chart(bg_selected, train_frame, ranges, f"{method} 的決策邊界"),
            width="stretch",
            key="boundary_method_chart",
            alt=f"{method} 在雙月形資料上的決策邊界圖，圓點與方點分別代表真實類別 0 與 1",
        )

    test_diff = scores["selected_test"] - scores["single_test"]
    test_n = int(scores["test_n"])
    diff_count = int(round(abs(test_diff) * test_n))
    single_gap = scores["single_train"] - scores["single_test"]
    if abs(test_diff) < 0.02:
        compare_text = (
            f"這次切分中兩者測試準確率差不多（只差約 {diff_count} 筆）"
        )
    elif test_diff > 0:
        compare_text = (
            f"這次切分中，{method} 的測試準確率較高（約差 {diff_count} 筆）"
        )
    else:
        compare_text = (
            f"這次切分中，{method} 的測試準確率較低（約差 {diff_count} 筆）"
        )
    st.markdown(
        f"**觀察重點**：單棵樹訓練 {scores['single_train']:.3f}、測試 {scores['single_test']:.3f}，"
        f"差距約 {single_gap:.3f}；{method} 訓練 {scores['selected_train']:.3f}、"
        f"測試 {scores['selected_test']:.3f}。{compare_text}。"
        "這是單次切分（測試集只有 150 筆），幾筆的差距可能是波動，"
        "換一個切分或用交叉驗證，結論可能不同，所以不要只看這一張圖就斷定誰一定更好。"
    )

# ------------------------- 區塊 3：樹的數量 -------------------------
elif section == "樹的數量":
    st.header("樹的數量")
    st.markdown(
        "在同一份雙月形資料上，樹越種越多，"
        "隨機森林與 AdaBoost 的測試準確率是繼續上升，還是會變平甚至下降？"
    )
    st.caption(
        "操作建議：沿著橫軸由左到右讀這條線，先看哪裡上升最快、哪裡開始變平，"
        "再比較兩條線最後的位置與差距。"
    )

    curve = tree_count_curve()
    # 縱軸依資料範圍縮小（四捨五入到 0.05 的格線），才看得出變化；下方有文字提醒
    acc_values = curve["測試集準確率"]
    y_low = float(max(0.0, np.floor((float(acc_values.min()) - 0.03) * 20) / 20))
    y_high = float(min(1.0, np.ceil((float(acc_values.max()) + 0.03) * 20) / 20))
    if y_high <= y_low:  # 資料範圍極窄時的保險
        y_low = max(0.0, y_low - 0.05)
        y_high = min(1.0, y_high + 0.05)
    method_labels = ["隨機森林", "AdaBoost"]
    line_chart = (
        alt.Chart(curve)
        .mark_line(point=True)
        .encode(
            x=alt.X(
                "樹的數量:Q",
                title="樹的數量 n_estimators（對數尺度）",
                scale=alt.Scale(type="log", domain=[1, 200], nice=False),
            ),
            y=alt.Y(
                "測試集準確率:Q",
                title="測試集準確率",
                scale=alt.Scale(domain=[y_low, y_high]),
            ),
            color=alt.Color(
                "方法:N",
                title="方法",
                scale=alt.Scale(
                    domain=method_labels, range=["#E66101", "#0571B0"]
                ),
            ),
            shape=alt.Shape(
                "方法:N",
                title="方法",
                scale=alt.Scale(
                    domain=method_labels, range=["circle", "square"]
                ),
            ),
            tooltip=[
                "方法:N",
                alt.Tooltip("樹的數量:Q", title="樹的數量"),
                alt.Tooltip("測試集準確率:Q", format=".3f"),
            ],
        )
        .properties(height=400)
    )
    st.altair_chart(
        line_chart,
        width="stretch",
        key="tree_count_chart",
        alt="隨機森林與 AdaBoost 測試準確率隨樹的數量增加的變化折線圖",
    )
    st.caption(
        f"注意：這張圖的縱軸從 {y_low:.2f} 開始，最高到 {y_high:.2f}，"
        "沒有從 0 開始，所以曲線的起伏會看起來較明顯。"
    )

    at_200 = curve[curve["樹的數量"] == 200].set_index("方法")["測試集準確率"]
    rf_200 = float(at_200.loc["隨機森林"])
    ada_200 = float(at_200.loc["AdaBoost"])
    diff_200 = rf_200 - ada_200
    test_n_hint = 150  # 雙月形 500 筆切出 30% 測試集固定為 150 筆，只在結論換算筆數用
    diff_count = int(round(abs(diff_200) * test_n_hint))
    best_parts = []
    for method_name in ("隨機森林", "AdaBoost"):
        sub = curve[curve["方法"] == method_name]
        best_row = sub.loc[sub["測試集準確率"].idxmax()]
        best_parts.append(
            f"{method_name} 在這次切分中最高約 {float(best_row['測試集準確率']):.3f}"
            f"（{int(best_row['樹的數量'])} 棵）"
        )
    if abs(diff_200) < 0.02:
        end_text = (
            f"到了 200 棵，隨機森林約 {rf_200:.3f}、AdaBoost 約 {ada_200:.3f}，"
            f"兩者差不多（只差約 {diff_count} 筆）"
        )
    elif diff_200 > 0:
        end_text = (
            f"到了 200 棵，隨機森林約 {rf_200:.3f}、AdaBoost 約 {ada_200:.3f}，"
            f"這次切分中隨機森林較高（約差 {diff_count} 筆）"
        )
    else:
        end_text = (
            f"到了 200 棵，隨機森林約 {rf_200:.3f}、AdaBoost 約 {ada_200:.3f}，"
            f"這次切分中 AdaBoost 較高（約差 {diff_count} 筆）"
        )
    st.markdown(
        f"**觀察重點**：{end_text}。另外，{'；'.join(best_parts)}。"
        "這是單次切分，幾筆的差距可能是波動。看圖時也注意：曲線變平代表再加樹的幫助有限，"
        "不一定是越多棵越好。"
    )

# ------------------------- 區塊 4：真實資料比較 -------------------------
elif section == "真實資料比較":
    st.header("真實資料比較")
    st.markdown(
        "換成真實的乳癌資料（569 筆、30 個特徵，類別 0 是惡性、1 是良性），"
        "9 個模型都用同一套 5 折交叉驗證評估，誰的平均準確率較高、波動較大？"
    )
    st.caption(
        "操作建議：先看圖裡平均值最高的模型，再看誤差線（標準差）有多長；"
        "最後對照表格，檢查邏輯迴歸與集成模型到底差多少。"
    )

    result = breast_comparison()
    chart_df = result.copy()
    chart_df["下限"] = (chart_df["平均準確率"] - chart_df["標準差"]).clip(lower=0, upper=1)
    chart_df["上限"] = (chart_df["平均準確率"] + chart_df["標準差"]).clip(lower=0, upper=1)
    chart_df["平均值標籤"] = chart_df["平均準確率"].map(lambda v: f"{float(v):.3f}")

    # 兩個圖層共用同一份模型順序與同一個 X 比例尺，避免瀏覽器警告與名稱被截斷
    model_order = chart_df["模型"].tolist()
    x_scale = alt.Scale(domain=[0.85, 1.01])
    y_scale = alt.Scale(domain=model_order)
    y_axis = alt.Axis(labelLimit=240)

    errors = (
        alt.Chart(chart_df)
        .mark_rule(color="black", strokeWidth=2)
        .encode(
            y=alt.Y(
                "模型:N", sort=model_order, scale=y_scale, axis=y_axis
            ),
            x=alt.X("下限:Q", scale=x_scale),
            x2=alt.X2("上限:Q"),
            tooltip=[
                "模型:N",
                alt.Tooltip("平均準確率:Q", format=".4f"),
                alt.Tooltip("標準差:Q", format=".4f"),
            ],
        )
    )
    dots = (
        alt.Chart(chart_df)
        .mark_point(
            filled=True, size=120, color="#0571B0", stroke="black", strokeWidth=0.8
        )
        .encode(
            y=alt.Y(
                "模型:N",
                sort=model_order,
                scale=y_scale,
                axis=alt.Axis(title=None, labelLimit=240),
            ),
            x=alt.X(
                "平均準確率:Q",
                title="交叉驗證平均準確率",
                scale=x_scale,
            ),
            tooltip=[
                "模型:N",
                alt.Tooltip("平均準確率:Q", format=".4f"),
                alt.Tooltip("標準差:Q", format=".4f"),
            ],
        )
    )
    labels = (
        alt.Chart(chart_df)
        .mark_text(align="left", dx=9, dy=-9, fontSize=12)
        .encode(
            y=alt.Y(
                "模型:N", sort=model_order, scale=y_scale, axis=y_axis
            ),
            x=alt.X("平均準確率:Q", scale=x_scale),
            text=alt.Text("平均值標籤:N"),
        )
    )
    st.altair_chart(
        (errors + dots + labels).properties(height=440),
        width="stretch",
        key="breast_chart",
        alt="乳癌資料 9 個模型交叉驗證平均準確率與標準差比較圖",
    )
    st.dataframe(
        result,
        key="breast_table",
        alt="乳癌資料 9 個模型交叉驗證平均準確率與標準差表格",
    )

    lr_row = result.loc[result["模型"] == "邏輯迴歸"].iloc[0]
    ensembles = result[result["模型"].isin(ENSEMBLE_NAMES)]
    best_ens = ensembles.loc[ensembles["平均準確率"].idxmax()]
    tree_row = result.loc[result["模型"] == "單棵決策樹"].iloc[0]
    gap_lr_ens = float(lr_row["平均準確率"] - best_ens["平均準確率"])
    if abs(gap_lr_ens) < 0.01:
        gap_text = (
            f"兩者只差 {abs(gap_lr_ens):.4f}，在這份資料上表現差不多"
        )
    elif gap_lr_ens > 0:
        gap_text = (
            f"邏輯迴歸平均高 {gap_lr_ens:.4f}，這次交叉驗證中略高於最好的集成模型"
        )
    else:
        gap_text = (
            f"最好的集成模型高 {abs(gap_lr_ens):.4f}，這次交叉驗證中略高於邏輯迴歸"
        )
    best_overall = result.loc[result["平均準確率"].idxmax()]
    tree_gap = float(best_overall["平均準確率"] - tree_row["平均準確率"])
    if abs(tree_gap) < 0.01:
        tree_text = "和這次最高者差不多"
    elif tree_gap > 0:
        tree_text = f"比這次最高的 {best_overall['模型']} 低約 {tree_gap:.4f}"
    else:
        tree_text = f"比其他模型高約 {abs(tree_gap):.4f}，是這次的最高者"
    st.markdown(
        f"**觀察重點**：邏輯迴歸平均約 {float(lr_row['平均準確率']):.4f}、"
        f"標準差約 {float(lr_row['標準差']):.4f}；最好的集成模型是 {best_ens['模型']}，"
        f"平均約 {float(best_ens['平均準確率']):.4f}、標準差約 {float(best_ens['標準差']):.4f}，"
        f"{gap_text}。另外，單棵決策樹平均約 {float(tree_row['平均準確率']):.4f}，"
        f"{tree_text}。所以在這份乳癌資料上，不能宣稱集成一定最好——"
        "要看資料、看平均值，也要看標準差代表的波動。"
    )
