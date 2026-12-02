from __future__ import annotations

import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parents[1] / "app.py")


class FeatureLabelAppTests(unittest.TestCase):
    """測試 Feature 與 Label 比較儀表板的核心互動與防呆流程。"""

    def test_initial_load_default_dataset(self) -> None:
        at = AppTest.from_file(APP_PATH, default_timeout=15).run()
        self.assertFalse(at.exception)
        self.assertFalse(at.error)
        self.assertFalse(at.warning)

        self.assertEqual(len(at.metric), 4)
        self.assertEqual(at.metric[0].value, "10 / 10")
        self.assertEqual(at.metric[2].value, "建築坪數")
        self.assertEqual(len(at.dataframe), 1)
        self.assertEqual(len(at.get("vega_lite_chart")), 4)

    def test_switch_label_and_numeric_filter(self) -> None:
        at = AppTest.from_file(APP_PATH, default_timeout=15).run()
        at.selectbox(key="label_col_default_housing").select("建築坪數").run()
        self.assertFalse(at.exception)
        self.assertFalse(at.error)
        self.assertEqual(at.metric[2].value, "房屋總價_萬元")

        at.slider(key="filter_num_default_housing_屋齡_年").set_value((1, 10)).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value, "6 / 10")

    def test_switch_correlation_method_to_spearman(self) -> None:
        at = AppTest.from_file(APP_PATH, default_timeout=15).run()
        at.segmented_control(key="corr_method_choice").set_value("Spearman 等級相關").run()
        self.assertFalse(at.exception)
        self.assertFalse(at.error)
        self.assertEqual(len(at.get("vega_lite_chart")), 4)

    def test_filter_by_district_and_empty_selection(self) -> None:
        at = AppTest.from_file(APP_PATH, default_timeout=15).run()
        at.pills(key="filter_cat_default_housing_行政區域").set_value(["大安區"]).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value, "4 / 10")

        at.pills(key="filter_cat_default_housing_行政區域").set_value([]).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.warning), 1)

    def test_feature_selection_edge_cases(self) -> None:
        at = AppTest.from_file(APP_PATH, default_timeout=15).run()

        # 僅選取類別特徵：相關性區塊應顯示提示訊息，類別圖表仍正常繪製
        at.multiselect(key="feature_cols_default_housing_房屋總價_萬元").set_value(["行政區域"]).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.info), 1)
        self.assertEqual(len(at.get("vega_lite_chart")), 2)

        # 僅選取數值特徵：類別區塊應顯示提示訊息，相關性圖表仍正常繪製
        at.multiselect(key="feature_cols_default_housing_房屋總價_萬元").set_value(
            ["建築坪數", "屋齡_年"]
        ).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.info), 1)
        self.assertEqual(len(at.get("vega_lite_chart")), 2)


if __name__ == "__main__":
    unittest.main()
