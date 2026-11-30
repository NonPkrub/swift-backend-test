"""
เขียบนโปรแกรมหา index ของตัวเลขที่มีค่ามากที่สุดใน list

[Input]
numbers: list of numbers

[Output]
index: index of maximum number in list

[Example 1]
input = [1,2,1,3,5,6,4]
output = 5

[Example 2]
input = []
output = list can not blank
"""


class Solution:

    def find_max_index(self, numbers: list) -> int | str:
        if not numbers:
            return "list can not blank"
        # One pass: remember where the largest value so far was seen.
        max_index = 0
        for i in range(1, len(numbers)):
            if numbers[i] > numbers[max_index]:
                max_index = i
        return max_index


if __name__ == "__main__":
    s = Solution()
    assert s.find_max_index([1, 2, 1, 3, 5, 6, 4]) == 5  # docstring example 1
    assert s.find_max_index([]) == "list can not blank"  # docstring example 2
    assert s.find_max_index([7]) == 0  # single item
    assert s.find_max_index([-3, -1, -2]) == 1  # all negatives
    assert s.find_max_index([4, 9, 9]) == 1  # tie: first occurrence wins
    print("all tests passed")
