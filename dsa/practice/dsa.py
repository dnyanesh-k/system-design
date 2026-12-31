# Pyhton for loops:
# 1. Iterating Over a List
# fruits = ["apple", "banana", "cherry"]
# print(f"Length = {len(fruits)}")
# for fruit in fruits:

# for fruit in reversed(fruits):
#     print(fruit, end=' ')

# Print each fruit's letters backward
# fruit[::-1] = [start:stop:step] - => reverse order
# fruits = ["apple", "banana", "cherry"]
# print(f"Length = {len(fruits)}")
# for fruit in fruits:
#     print(fruit[::-1], end=' ')

# 2. Iterating Over a String
# print(f"\nLength2 = {len("Soham")}")
# for char in "Soham":
#     print(char, end=" ")

# 3. Looping a Specific Number of Times with range()
# range(0, 5, 2) = range(start, stop, step)
# for i in range(0, 5, 2):
#     print(i, end=" ")

# for i in reversed(range(10)):
#     print(i, end=" ")

# for i in range(9, -1, -1):
#     print(i, end=" ")


# 4. Getting Both Index and Value with enumerate()
# tasks = ["code", "test", "deploy"]
# for i, task in enumerate(tasks, start=1):
#     # print(f"index = {i} , task = {task}")
#     print(f"(index, task) = ({i}, {task})")

# users = {"name": "Soham", "role": "Developer"}
# for key, value in users.items():
#     print(f"{key} = {value}")

# 1. Basic nested for loop
# for i in range(3):
#     for j in range(2):
#         print(f"({i}, {j})", end=" ")
#     print()


# List Comprehensions
# Flattening a 2D matrix into a 1D list
import random
from typing import List


matrix = [[1, 2], [3, 4], [5, 6]]
flat = [num for row in matrix for num in row]
# Result: [1, 2, 3, 4, 5, 6]
# print(flat)

# for row in matrix:
#     for num in row:
#         print(num, end=' ')

# With conditional filtering
# even_flat = [num for row in matrix for num in row if num % 2 == 0]
even_flat = [num for row in matrix for num in row if num % 2 == 0]
# print(even_flat)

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

# numbers = [1, 2, 3, 4, 5, 6, 7, 8]
# print(has_duplicate(numbers))

# TC = O(n) n is length of input array, and we iterated twice over it which is 2n
# SC = O(n)


def get_concatenation1(numbers) -> List[int]:
    ans = []
    for i in range(2):
        for num in numbers:
            ans.append(num)
    return ans

# TC = O(n) n is length of input array and we iterate input once but still perform 2n total writes to output array
# SC = O(n) -


def get_concatenation(numbers) -> List[int]:
    n = len(numbers)
    ans = [0] * (2 * n)
    for i in range(n):
        ans[i] = ans[i+n] = numbers[i]
    return ans

# [1, 2, 3, 1, 2, 3] = [1, 2 ,3]
# numbers = [1, 2, 3]
# print(get_concatenation(numbers))


def contains_duplicate1(numbers):
    for i in range(len(numbers)):
        for j in range(i+1, len(numbers)):
            if numbers[i] == numbers[j]:
                return True
    return False

# TC = O(n), SC = O(n)


def contains_duplicate2(numbers):
    seen = {}
    for num in numbers:
        if num in seen:
            return True
        seen[num] = False
    return False

# TC = O(n), SC = O(n)


def contains_duplicate2(numbers):
    seen = set()
    for num in numbers:
        if num in seen:
            return True
        seen.add(num)
    return False

# TC = O(n), SC = O(n)


def contains_duplicate(numbers):
    return len(set(numbers)) < len(numbers)


numbers = [1, 2, 3, 4, 5]
# print(contains_duplicate(numbers))

# TC = O(m + n)
# SC = O(1) at most 26 different chars only


def is_anagram1(s, t):
    if len(s) != len(t):
        return False

    # empty dictionary
    count_s = {}
    count_t = {}
    for i in range(len(s)):
        # dictionary[key] = 1 + dictionary.get(key, default_value)
        # If the key exists, return its existing value else return default value
        count_s[s[i]] = 1 + count_s.get(s[i], 0)
        # e.g => count_s['r'] = 1
        count_t[t[i]] = 1 + count_t.get(t[i], 0)
    return count_s == count_t

def is_anagram(s, t):
    if len(s) != len(t):
        return False

    return sorted(s) == sorted(t)

s = "racecar"
t = "carrace"
# print(is_anagram(s, t))

# TC = O(n^2)
# SC = O(1)
def two_sum1(nums, target):
    for i in range(len(nums)-1):
        for j in range(i+1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
    return []

# TC = O(n)
# SC = O(n)
def two_sum(nums, target):
    prevMap = {}
    for i, num in enumerate(nums):
        diff = target - num

        if diff in prevMap:
            return [prevMap[diff], i]
        
        prevMap[num] = i

nums = [0, 3, 4, 5, 6]
target = 7
# print(two_sum(nums, target))
# {'7':0, '4':1, '3'}

# You are given an array of strings strs. Return the longest common prefix of all the strings.
# Input: strs = ["bat","bag","bank","band"]
# Output: "ba"
# Time   O(N × M)	Compare characters across all strings
# Auxiliary Space	O(1)	Only a few variables are maintained
def longest_common_prefix(strs):
    prefix = strs[0]
    for i in range(1, len(strs)):
        j = 0
        while j < min(len(prefix), len(strs[i])):
            if prefix[j] != strs[i][j]:
                break
            j += 1
        prefix = prefix[:j]
    return prefix

def longest_common_prefix1(strs):
    prefix = strs[0]
    for i in range(1, len(strs)):
        j = 0
        while j < min(len(prefix), len(strs[i])):
            if prefix[i] != strs[i][j]:
                break
            j += 1
        prefix = prefix[:j]
    return prefix

strs = ["bant", "bang", "bank", "band"]
# print(longest_common_prefix1(strs))

# TC = O(n)
# SC = O(n)
def remove_element1(nums, val):
    temp = []
    for num in nums:
        if num != val:
            temp.append(num)

    for i in range(len(temp)):
        nums[i] = temp[i]
    return len(temp), nums

# TC = O(n)
# SC = O(1)
def remove_element2(nums, val):
    k = 0
    for i in range(len(nums)):
        if nums[i] != val:
            nums[k] = nums[i]
            k += 1
    return k

# TC = O(n)
# SC = O(1)
def remove_element(nums, val):
    i = 0
    n = len(nums)
    # n = 5 and last index is 4
    while i < n:
        if nums[i] == val:
            n -= 1
            nums[i] = nums[n]
        else:
            i += 1
    return n

nums = [0, 3, 3, 2, 4]
val = 0
# print(remove_element(nums, val))

# TC = O(n)
# SC = O(n)
def majority_element1(nums):
    count = {}
    result = max_count = 0
    for num in nums:
        count[num] = count.get(num, 0) + 1
        if count[num] > max_count:
            result = num
            max_count = max(max_count, count[num])
    return result

# Boyer-Moore Voting Algorithm
# algo works by maintaining a candidate and a count. When we see the candidate, we increment the count; otherwise, we decrement it. When the count reaches 0, we pick a new candidate. Since the majority element appears more than half the time, it will survive this elimination process and remain as the final candidate.
# TC = O(n)
# SC = O(1)
def majority_element2(nums):
    result = count = 0

    for num in nums:
        if count == 0:
            result == num
        if num == result:
            count += 1
        else:
            count -= 1
    return result

# res=0,5,1,5    count=0,1,2,1,0,1,0,1,0    num=5,5,1,1,1,5,5,6
# res=0,1  count=0,1,2,1  num=1,1,2

# Randomization
# Since the majority element appears more than n/2 times, any random pick has greater than 50% chance of selecting it. We repeatedly pick a random element and check if it's the majority. On average, we need only about 2 picks to find the answer, making this surprisingly efficient in practice.
def majority_element1(nums):
    n = len(nums)
    while True:
        candidate = random.choice(nums)
        if nums.count(candidate) > n // 2:
            return candidate

def majority_element(nums):
    count = {}
    res = max_count = 0
    for num in nums:
        count[num] = count.get(num, 0) + 1
        if count[num] > max_count:
            res = num
            max_count = max(count[num], max_count)
    return res

# res=0,1,2  count=0  max_count=0,1,2
nums = [1, 1, 2, 2, 2]
# n=3,  candidate=1
# print(majority_element(nums))c

# def remove_element(nums, val):

# nums = [0,3,3,2,4]
# val = 0
# print(remove_element1(nums, val))

# Design a HashSet
class MyHashSet:
    def __init__(self):
        self.data = []

    def add(self, key: int) -> None:
        if key not in self.data:
            self.data.append(key)

    def remove(self, key: int) -> None:
        if key in self.data:
            self.data.remove(key)

    def contains(self, key: int) -> bool:
        return key in self.data

h = MyHashSet()
h.add(1)
h.add(2)
h.remove(1)
# print(h.contains(2))

# Design a HashMap
class MyHashMap:
    def __init__(self):
        self.map = [-1] * 1000001

    def add(self, key: int, value: int) -> None:
        self.map[key] = value

    def get(self, key: int) -> int:
        return self.map[key]

    def remove(self, key: int) -> None:
        self.map[key] = -1

m = MyHashMap()
m.add(1, "soham")
m.add(2, "shivu")
m.remove(1)
# print(m.get(2))
# print(m.get(1))

def has_duplicates(nums):
    seen = {}
    for num in nums:
        if num in seen:
            return True 
        seen[num] = True
    return False

nums = [1, 2, 3, 4, 4, 5]
# print(has_duplicates(nums))

# TC = O(m * n logn)
# SC = O(m * n)
# m is the number of strings and 
# n is the length of the longest string.
def group_anagrams(strs):
    groups = {}

    for word in strs: # O(m)
        # sort the word and join back into the string
        # eat -> aet, tea -> aet
        sorted_word = ''.join(sorted(word)) # n logn

        if sorted_word not in groups: # O(n)
            groups[sorted_word] = [] 

        groups[sorted_word].append(word) # O(1)

    return list(groups.values()) # max O(m), if no words are anagram of each

# groups = {
#    'act': ["act", "cat"], 
#    'opst': ["pots", "tops", "stop"]
#    'aht': ["hat"]
# }

# TC = O(m) * (O(n log n) + O(n)) + O(m)
# TC = mnlogn + mn + m
# TC = O(mnlogn)
strs = ["act","pots","tops","cat","stop","hat", "mad", "dam"]
# print(group_anagrams(strs))

def group_anagrams(strs):
    groups = {}
    for word in strs: # O(m)
        count = [0] * 26
        for char in word: # O(n)
            count[ord(char) - ord('a')] += 1
        # Convert the list to a tuple so Python allows it as a dictionary key

        if tuple(count) not in groups:
            groups[tuple(count)] = []
        groups[tuple(count)].append(word)
    return list(groups.values())  # O(m)

# TC = m * n + m
# TC = m * n
strs = ["act","pots","tops","cat","stop","hat", "mad", "dam"]
# print(group_anagrams(strs))

def partition(nums, left, right):
    mid = (left + right) // 2
    nums[left+1], nums[mid] = nums[mid], nums[left+1]

    if nums[left] > nums[right]:
        nums[right], nums[left] = nums[left], nums[right]
    if nums[left+1] > nums[right]:
        nums[left + 1], nums[right] = nums[right], nums[left + 1]
    if nums[left] > nums[left+1]:
        nums[left], nums[left+1] = nums[left+1], nums[left]

    pivot = nums[left + 1]
    i = left + 1
    j = right

    while True:
        while True:
            i += 1
            if nums[i] >= pivot:
                break
        while True:
            j -= 1
            if nums[j] <= pivot:
                break
        if i > j:
            break
        nums[i], nums[j] = nums[j], nums[i]
    nums[left+1], nums[j] = nums[j], nums[left + 1]
    return j
    


def quick_sort(nums, left, right):
    if right <= left + 1:
        if right == left + 1 and nums[right] < nums[left]:
            nums[left], nums[right] = nums[right], nums[left]
        return 

    j = partition(nums, left, right)
    quick_sort(nums, left, j-1)
    quick_sort(nums, j+1, right)

def sort_array(nums):
    quick_sort(nums, 0, len(nums) - 1)
    return nums
    
# 1. if subarray has 0 or 1 element, handle with simple swap
# 2. select pivot using median of 3 at left, right, and middle positions
# 3. partition the array
#  a. move elements smaller then pivot to left
#  b. move elements larger than pivot to right
#  c. place the pivot in its final sorted position
# 4. recursively apply sort to left and right positions
# 5. return the sorted array    
# nums = [10,9,1,1,1,2,3,1]
nums = [2, 8, 6, 7, 5, 9]
print(sort_array(nums))