def square(number: int) -> int:
    """Return the square of a number."""
    return number * number

#Trying out comments

def is_palindrome(text: str) -> bool:
    """Check whether a string is a palindrome ignoring case and spaces."""
    cleaned = "".join(char.lower() for char in text if char.isalnum())
    return cleaned == cleaned[::-1]


def factorial(n: int) -> int:
    """Return n! (the product of all integers from 1 to n)."""
    if n < 0:
        raise ValueError("factorial is not defined for negative numbers")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def fibonacci(n: int) -> list[int]:
    """Return the first n Fibonacci numbers."""
    sequence: list[int] = []
    a, b = 0, 1
    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b
    return sequence


def is_prime(number: int) -> bool:
    """Check whether a number is prime."""
    if number < 2:
        return False
    i = 2
    while i * i <= number:
        if number % i == 0:
            return False
        i += 1
    return True


def count_vowels(text: str) -> int:
    """Count the vowels in a string (case-insensitive)."""
    return sum(1 for char in text.lower() if char in "aeiou")


def reverse_words(sentence: str) -> str:
    """Reverse the order of words in a sentence."""
    return " ".join(reversed(sentence.split()))


def word_frequency(text: str) -> dict[str, int]:
    """Count how often each word appears, ignoring case and punctuation."""
    counts: dict[str, int] = {}
    for word in text.lower().split():
        cleaned = "".join(char for char in word if char.isalnum())
        if cleaned:
            counts[cleaned] = counts.get(cleaned, 0) + 1
    return counts


def flatten(nested: list) -> list:
    """Flatten an arbitrarily nested list into a single list."""
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(flatten(item))
        else:
            result.append(item)
    return result


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert a temperature from Celsius to Fahrenheit."""
    return celsius * 9 / 5 + 32


if __name__ == "__main__":
    print(square(4))                          # 16
    print(is_palindrome("A man, a plan, a canal: Panama"))  # True
    print(factorial(5))                       # 120
    print(fibonacci(10))                      # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
    print([n for n in range(20) if is_prime(n)])  # [2, 3, 5, 7, 11, 13, 17, 19]
    print(count_vowels("Hello World"))        # 3
    print(reverse_words("Python is fun"))     # fun is Python
    print(word_frequency("The cat and the hat."))  # {'the': 2, 'cat': 1, 'and': 1, 'hat': 1}
    print(flatten([1, [2, [3, 4]], 5]))       # [1, 2, 3, 4, 5]
    print(celsius_to_fahrenheit(100))         # 212.0
