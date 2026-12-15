# Pyhton for loops:
# 1. Iterating Over a List
# fruits = ["apple", "banana", "cherry"]
# print(f"Length = {len(fruits)}")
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

# Time Complexity: O(n)
def has_duplicate(numbers):
    seen = {}
    for number in numbers:
        if number in seen:
            return True
        seen[number] = True
    return False

numbers = [1, 2, 3, 4, 5, 6, 7, 8]
print(has_duplicate(numbers))


