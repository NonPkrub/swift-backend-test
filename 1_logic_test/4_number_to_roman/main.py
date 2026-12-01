"""
เขียบนโปรแกรมแปลงตัวเลยเป็นตัวเลข roman

[Input]
number: list of numbers

[Output]
roman_text: roman number

[Example 1]
input = 101
output = CI

[Example 2]
input = -1
output = number can not less than 0
"""

# largest first; the subtractive pairs (CM, CD, XC, XL, IX, IV) sit in the table
# so the greedy loop never writes IIII or VIIII
SYMBOLS = [
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
]


class Solution:
    def number_to_roman(self, number: int) -> str:
        if number < 0:
            return "number can not less than 0"
        if number == 0:
            return "number can not be zero"
        if number > 3999:
            return "number can not more than 3999"
        roman = ""
        for value, symbol in SYMBOLS:
            count, number = divmod(number, value)
            roman += symbol * count
        return roman


if __name__ == "__main__":
    s = Solution()
    assert s.number_to_roman(101) == "CI"  # docstring example 1
    assert s.number_to_roman(-1) == "number can not less than 0"  # docstring example 2
    assert s.number_to_roman(1) == "I"
    assert s.number_to_roman(4) == "IV"
    assert s.number_to_roman(9) == "IX"
    assert s.number_to_roman(40) == "XL"
    assert s.number_to_roman(90) == "XC"
    assert s.number_to_roman(400) == "CD"
    assert s.number_to_roman(900) == "CM"
    assert s.number_to_roman(1994) == "MCMXCIV"
    assert s.number_to_roman(3999) == "MMMCMXCIX"
    assert s.number_to_roman(0) == "number can not be zero"
    assert s.number_to_roman(4000) == "number can not more than 3999"
    print("all tests passed")
