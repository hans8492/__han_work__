"""密碼規則檢查函式的自動化測試。"""

import unittest

from password_checker import is_valid_password


class TestIsValidPassword(unittest.TestCase):
    """驗證 is_valid_password 對應 SPEC 驗收案例 A1–A11。"""

    def test_a1_baseline_valid(self) -> None:
        """A1：基準密碼剛好 8 個字元且含大寫、小寫與數字，應合格。"""
        result = is_valid_password("Abcdef12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, True)

    def test_a2_length_7_invalid(self) -> None:
        """A2：長度減為 7 個字元，應不合格。"""
        result = is_valid_password("Abcde12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, False)

    def test_a3_length_9_valid(self) -> None:
        """A3：長度增為 9 個字元且含必要字元，應合格。"""
        result = is_valid_password("Abcdefg12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, True)

    def test_a4_no_uppercase_invalid(self) -> None:
        """A4：沒有大寫字母，應不合格。"""
        result = is_valid_password("abcdef12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, False)

    def test_a5_no_lowercase_invalid(self) -> None:
        """A5：沒有小寫字母，應不合格。"""
        result = is_valid_password("ABCDEF12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, False)

    def test_a6_no_digit_invalid(self) -> None:
        """A6：沒有數字，應不合格。"""
        result = is_valid_password("Abcdefgh")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, False)

    def test_a7_exclamation_as_extra_valid(self) -> None:
        """A7：一個小寫換成驚嘆號，仍有其他小寫，應合格。"""
        result = is_valid_password("Abcde!12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, True)

    def test_a8_exclamation_cannot_replace_uppercase(self) -> None:
        """A8：大寫換成驚嘆號，驚嘆號不能代替大寫，應不合格。"""
        result = is_valid_password("!bcdef12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, False)

    def test_a9_fullwidth_uppercase_invalid(self) -> None:
        """A9：大寫換成全形字，全形不能代替 ASCII 大寫，應不合格。"""
        result = is_valid_password("Ａbcdef12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, False)

    def test_a10_fullwidth_lowercase_invalid(self) -> None:
        """A10：小寫全部換成全形字，全形不能代替 ASCII 小寫，應不合格。"""
        result = is_valid_password("Aｂｃｄｅｆ12")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, False)

    def test_a11_fullwidth_digit_invalid(self) -> None:
        """A11：數字全部換成全形字，全形不能代替 ASCII 數字，應不合格。"""
        result = is_valid_password("Abcdef１２")
        self.assertIsInstance(result, bool)
        self.assertEqual(result, False)


if __name__ == "__main__":
    unittest.main()
