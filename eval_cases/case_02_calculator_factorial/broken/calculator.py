def factorial(n):
    result = 1
    for i in range(n):  # BUG
        result *= i
    return result
