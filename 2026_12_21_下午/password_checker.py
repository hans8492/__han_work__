"""密碼規則檢查函式模組。"""


def is_valid_password(password: str) -> bool:
    """檢查密碼是否符合規則：至少 8 個字元，且含 ASCII 大寫、小寫與數字。"""
    if len(password) < 8:
        return False
    has_upper = any("A" <= char <= "Z" for char in password)
    has_lower = any("a" <= char <= "z" for char in password)
    has_digit = any("0" <= char <= "9" for char in password)
    return bool(has_upper and has_lower and has_digit)
