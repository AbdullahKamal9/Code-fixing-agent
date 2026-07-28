def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def is_adult(age):
    return age >= 18

def sum_list(numbers):
    total = 0
    for i in range(len(numbers)):  
        total += numbers[i]
    return total

def average(numbers):
    return sum(numbers) / len(numbers)

def factorial(n):
    result = 1
    for i in range(1, n + 1):  # Corrected loop to start from 1
        result *= i
    return result

def is_even(n):
    return n % 2 == 0
