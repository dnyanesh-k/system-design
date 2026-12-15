1. has_duplicate
```python

# Brute Force 
# Time Complexity: O(n^2)
def has_duplicate1(numbers):
    for i in range(len(numbers)):
        for j in range(i+1, len(numbers)):
            if numbers[i] == numbers[j]:
                return True
    return False

# Optimized
# Time Complexity: O(n)
def has_duplicate(numbers):
    seen = {}
    for number in numbers:
        if number in seen:
            return True
        seen[number] = True
    return False
```

2. get_concatenation
```python
# TC = O(n) n is length of input array, and we iterated twice over it which is 2n
# SC = O(n)
def get_concatenation(numbers)-> List[int]:
    ans = []
    for i in range(2):
        for num in numbers:
            ans.append(num)
    return ans


# TC = O(n) n is length of input array and we iterate input once but still perform 2n total writes to output array
# SC = O(n) - 
def get_concatenation(numbers)-> List[int]:
    n = len(numbers)
    ans = [0] * (2 * n)
    for i in range(n):
        ans[i] = ans[i+n] = numbers[i]
    return ans
```