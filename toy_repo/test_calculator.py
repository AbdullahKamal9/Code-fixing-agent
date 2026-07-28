from calculator import add, factorial, is_even, subtract, multiply, is_adult, sum_list, average

def test_add():
    assert add(2, 3) == 5

def test_subtract():
    assert subtract(10, 4) == 6

def test_multiply():
    assert multiply(2, 3) == 6

def test_is_adult_exactly_18():
    assert is_adult(18) == True

def test_is_adult_under():
    assert is_adult(17) == False

def test_sum_list():
    assert sum_list([1, 2, 3, 4]) == 10

def test_average():
    assert average([2, 4, 6]) == 4

def test_factorial():
    assert factorial(5) == 120
def test_is_even():
    assert is_even(4) == True
    assert is_even(7) == False