"""
เขียบนโปรแกรมแปลงตัวเลยเป็นคำอ่านภาษาไทย

[Input]
number: positive number rang from 0 to 10_000_000

[Output]
num_text: string of thai number call

[Example 1]
input = 101
output = หนึ่งร้อยเอ็ด

[Example 2]
input = -1
output = number can not less than 0
"""

DIGITS = ["", "หนึ่ง", "สอง", "สาม", "สี่", "ห้า", "หก", "เจ็ด", "แปด", "เก้า"]
PLACES = ["", "สิบ", "ร้อย", "พัน", "หมื่น", "แสน"]


def read_group(n: int) -> str:
    """Read 1..999,999 (one group below ล้าน)."""
    words = ""
    digits = str(n)
    for i, ch in enumerate(digits):
        d = int(ch)
        place = len(digits) - 1 - i
        if d == 0:
            continue
        if place == 1 and d == 1:
            words += "สิบ"  # 10 = สิบ, not หนึ่งสิบ
        elif place == 1 and d == 2:
            words += "ยี่สิบ"
        elif place == 0 and d == 1 and n > 9:
            words += "เอ็ด"  # 1 after a higher digit in the same group
        else:
            words += DIGITS[d] + PLACES[place]
    return words


class Solution:
    def number_to_thai(self, number: int) -> str:
        if number < 0:
            return "number can not less than 0"
        if number > 10_000_000:
            return "number can not more than 10000000"
        if number == 0:
            return "ศูนย์"
        millions, rest = divmod(number, 1_000_000)
        words = read_group(millions) + "ล้าน" if millions else ""
        # each group decides เอ็ด on its own: 1,000,001 = หนึ่งล้านหนึ่ง
        return words + (read_group(rest) if rest else "")


if __name__ == "__main__":
    s = Solution()
    assert s.number_to_thai(101) == "หนึ่งร้อยเอ็ด"  # docstring example 1
    assert s.number_to_thai(-1) == "number can not less than 0"  # docstring example 2
    assert s.number_to_thai(0) == "ศูนย์"
    assert s.number_to_thai(1) == "หนึ่ง"
    assert s.number_to_thai(10) == "สิบ"
    assert s.number_to_thai(11) == "สิบเอ็ด"
    assert s.number_to_thai(20) == "ยี่สิบ"
    assert s.number_to_thai(21) == "ยี่สิบเอ็ด"
    assert s.number_to_thai(1_005) == "หนึ่งพันห้า"
    assert s.number_to_thai(20_000) == "สองหมื่น"
    assert s.number_to_thai(1_000_000) == "หนึ่งล้าน"
    assert s.number_to_thai(1_000_001) == "หนึ่งล้านหนึ่ง"
    assert s.number_to_thai(1_000_101) == "หนึ่งล้านหนึ่งร้อยเอ็ด"
    assert s.number_to_thai(10_000_000) == "สิบล้าน"
    assert s.number_to_thai(10_000_001) == "number can not more than 10000000"
    print("all tests passed")
