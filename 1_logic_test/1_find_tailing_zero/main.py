"""
เขียบนโปรแกรมหาจำนวนเลข 0 ที่ออยู่ติดกันหลังสุดของค่า factorial โดยห้ามใช้ function from math

[Input]
number: as an integer

[Output]
count: count of tailing zero as an integer

[Example 1]
input = 7
output = 1

[Example 2]
input = -10
output = number can not be negative
"""


class Solution:
    def find_tailing_zeroes(self, number: int) -> int | str:
        if number < 0:
            return "number can not be negative"
        # A trailing zero needs a 10 = 2 * 5. Factorials have far more 2s than 5s,
        # so count the 5s: one per multiple of 5, one more per multiple of 25, ...
        count = 0
        power_of_five = 5
        while power_of_five <= number:
            count += number // power_of_five
            power_of_five *= 5
        return count


if __name__ == "__main__":
    s = Solution()
    assert s.find_tailing_zeroes(7) == 1  # docstring example 1: 7! = 5040
    assert s.find_tailing_zeroes(25) == 6  # 25 = 5*5 adds two fives
    assert s.find_tailing_zeroes(100) == 24  # known value: 100! ends in 24 zeros
    assert s.find_tailing_zeroes(0) == 0  # 0! = 1
    # docstring example 2
    assert s.find_tailing_zeroes(-10) == "number can not be negative"
    print("all tests passed")
