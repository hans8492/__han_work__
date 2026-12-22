"""集成學習（Ensemble Learning）互動介面的純計算邏輯。

這個模組只負責計算，不處理畫面顯示，方便單獨測試，
介面（ensemble_app.py）再呼叫這裡的函式顯示結果。
"""

from math import comb

import numpy as np
import pandas as pd
from sklearn.datasets import make_moons
from sklearn.ensemble import (
    AdaBoostClassifier,
    BaggingClassifier,
    GradientBoostingClassifier,
    RandomForestClassifier,
    StackingClassifier,
    VotingClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

# 支援的模型名稱（固定，不得任意增減）
MODEL_NAMES = (
    "單棵決策樹",
    "邏輯迴歸",
    "KNN",
    "Bagging",
    "隨機森林",
    "AdaBoost",
    "Gradient Boosting",
    "Voting",
    "Stacking",
)


def majority_vote_accuracy(n_voters: int, p: float) -> float:
    """計算 n 個獨立投票者的多數決正確率。

    每位投票者各自答對的機率都是 p，彼此獨立。
    n 必須是正奇數（避免平手），p 必須介於 0 到 1 之間（含兩端），
    否則拋出 ValueError。

    公式為二項分布的尾巴：
        P = sum_{k=(n+1)/2}^{n} C(n, k) * p^k * (1-p)^(n-k)
    """
    # 先檢查投票者人數：不能是布林值，必須是整數，而且是正奇數
    if isinstance(n_voters, bool) or not isinstance(n_voters, (int, np.integer)):
        raise ValueError("投票者人數 n_voters 必須是正奇數")
    n = int(n_voters)
    if n <= 0 or n % 2 == 0:
        raise ValueError("投票者人數 n_voters 必須是正奇數")

    # 再檢查答對率：不能是布林值，必須能轉成數字，且介於 0 到 1
    if isinstance(p, bool):
        raise ValueError("答對率 p 必須介於 0 到 1 之間（含兩端）")
    try:
        p_value = float(p)
    except (TypeError, ValueError) as exc:
        raise ValueError("答對率 p 必須介於 0 到 1 之間（含兩端）") from exc
    if not 0.0 <= p_value <= 1.0:
        raise ValueError("答對率 p 必須介於 0 到 1 之間（含兩端）")

    # 需要超過半數的人答對，才算多數決答對
    needed = (n + 1) // 2
    return float(
        sum(
            comb(n, k) * p_value**k * (1.0 - p_value) ** (n - k)
            for k in range(needed, n + 1)
        )
    )


def make_moons_data(n_samples=500, noise=0.3, seed=42):
    """產生雙月形資料，回傳 (X, y)。

    X 的形狀是 (n_samples, 2)，y 是 0 或 1 的類別標籤。
    noise 越大，點的位置偏移越隨機（不是翻轉標籤）。
    """
    return make_moons(n_samples=n_samples, noise=noise, random_state=seed)


def _make_logreg_pipeline(seed):
    """邏輯迴歸需要縮放：縮放步驟放進 Pipeline，只在訓練資料上計算。"""
    return Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, random_state=seed)),
        ]
    )


def _make_knn_pipeline():
    """KNN 依賴距離計算，需要縮放：同樣把縮放放進 Pipeline。"""
    return Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", KNeighborsClassifier(n_neighbors=5)),
        ]
    )


def build_model(name: str, n_estimators=100, max_depth=None, seed=42):
    """依名稱回傳一個尚未訓練的模型。

    參數規則：
    - 單棵決策樹、Bagging、隨機森林使用 max_depth。
    - Bagging、隨機森林、AdaBoost、Gradient Boosting 使用 n_estimators。
    - AdaBoost 一律使用深度 1 的樹樁（stump），不受 max_depth 影響。
    - Gradient Boosting 未指定 max_depth 時使用深度 3。
    - Voting（軟投票）與 Stacking 的基礎模型是單棵決策樹、邏輯迴歸與 KNN；
      其中單棵樹沿用傳入的 max_depth，未指定時不限深度。

    名稱不在 MODEL_NAMES 中時拋出 ValueError。
    """
    if name == "單棵決策樹":
        return DecisionTreeClassifier(max_depth=max_depth, random_state=seed)

    if name == "邏輯迴歸":
        return _make_logreg_pipeline(seed)

    if name == "KNN":
        return _make_knn_pipeline()

    if name == "Bagging":
        return BaggingClassifier(
            estimator=DecisionTreeClassifier(
                max_depth=max_depth, random_state=seed
            ),
            n_estimators=n_estimators,
            random_state=seed,
        )

    if name == "隨機森林":
        return RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=seed,
        )

    if name == "AdaBoost":
        return AdaBoostClassifier(
            estimator=DecisionTreeClassifier(max_depth=1, random_state=seed),
            n_estimators=n_estimators,
            random_state=seed,
        )

    if name == "Gradient Boosting":
        return GradientBoostingClassifier(
            n_estimators=n_estimators,
            max_depth=3 if max_depth is None else max_depth,
            random_state=seed,
        )

    if name == "Voting":
        return VotingClassifier(
            estimators=[
                (
                    "tree",
                    DecisionTreeClassifier(
                        max_depth=max_depth, random_state=seed
                    ),
                ),
                ("logreg", _make_logreg_pipeline(seed)),
                ("knn", _make_knn_pipeline()),
            ],
            voting="soft",
        )

    if name == "Stacking":
        return StackingClassifier(
            estimators=[
                (
                    "tree",
                    DecisionTreeClassifier(
                        max_depth=max_depth, random_state=seed
                    ),
                ),
                ("logreg", _make_logreg_pipeline(seed)),
                ("knn", _make_knn_pipeline()),
            ],
            final_estimator=LogisticRegression(
                max_iter=1000, random_state=seed
            ),
            cv=5,
        )

    raise ValueError(f"未知的模型名稱：{name!r}，可用名稱為：{', '.join(MODEL_NAMES)}")


def compare_models(X, y, seed=42) -> pd.DataFrame:
    """用 5 折交叉驗證比較 9 個模型。

    使用 StratifiedKFold（5 折、洗牌、固定種子），輸出欄位為
    「模型」、「平均準確率」、「標準差」，並依平均準確率由高到低排序。
    每個模型都在折內重新訓練；需要縮放的模型已把縮放放進 Pipeline，
    因此不會發生資料洩漏。
    """
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    rows = []
    for name in MODEL_NAMES:
        model = build_model(name, seed=seed)
        scores = cross_val_score(model, X, y, cv=cv, scoring="accuracy")
        rows.append(
            {
                "模型": name,
                "平均準確率": float(np.mean(scores)),
                "標準差": float(np.std(scores, ddof=1)),
            }
        )
    result = pd.DataFrame(rows, columns=["模型", "平均準確率", "標準差"])
    return result.sort_values("平均準確率", ascending=False).reset_index(drop=True)
