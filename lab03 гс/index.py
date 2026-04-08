import math

def is_prime(n):
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(math.sqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True

def sieve_of_eratosthenes(start, end):
    primes = []
    for num in range(max(2, start), end + 1):
        if is_prime(num):
            primes.append(num)
    return primes

def prime_factors(n):
    factors = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    return factors

def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def concatenate_numbers(m, n):
    return int(str(m) + str(n))


def main():
    m = 449
    n = 531
    
    print(f"\nинтервал [2, {n}]")
    primes_2_n = sieve_of_eratosthenes(2, n)
    print(f"количество: {len(primes_2_n)}")
    print(f"теоретическая оценка n/ln(n): {n / math.log(n):.2f}")
    print(f"простые числа: {primes_2_n}")
    
    print(f"\nинтервал [{m}, {n}]")
    primes_m_n = sieve_of_eratosthenes(m, n)
    print(f"количество: {len(primes_m_n)}")
    print(f"простые числа: {primes_m_n}")
    
    print(f"\nручная проверка")
    print(f"√{n} ≈ {math.sqrt(n):.2f}")
    print(f"простые до 23:")
    print(f"простые делители: 2, 3, 5, 7, 11, 13, 17, 19, 23")

    print(f"\nразложение на простые множители")
    factors_m = prime_factors(m)
    factors_n = prime_factors(n)
    print(f"{m} = {' × '.join(map(str, factors_m))}")
    print(f"{n} = {' × '.join(map(str, factors_n))}")
    
    print(f"\nпроверка конкатенации {m}||{n}")
    concat = concatenate_numbers(m, n)
    print(f"{m}||{n} = {concat}")
    if is_prime(concat):
        print(f"число {concat} - простое")
    else:
        print(f"число {concat} - составное")
        for i in range(2, int(math.sqrt(concat)) + 1):
            if concat % i == 0:
                print(f"делится на {i}: {concat} = {i} × {concat // i}")
                break
    
    print(f"\nНОД({m}, {n})")
    result_gcd = gcd(m, n)
    print(f"НОД({m}, {n}) = {result_gcd}")
    
    print(f"алгоритм евклида")
    a, b = max(m, n), min(m, n)
    step = 1
    while b != 0:
        quotient = a // b
        remainder = a % b
        print(f"шаг {step}: {a} = {b} × {quotient} + {remainder}")
        a, b = b, remainder
        step += 1
    print(f"НОД = {a}")

    print(" " * 60)
    print(f"в интервале [2, {n}] найдено {len(primes_2_n)} простых чисел")
    print(f"в интервале [{m}, {n}] найдено {len(primes_m_n)} простых чисел: {primes_m_n}")
    print(f"{m} = {' × '.join(map(str, factors_m))}, {n} = {' × '.join(map(str, factors_n))}")
    print(f"конкатенация {concat} - {'простое' if is_prime(concat) else 'составное'} число")
    print(f"НОД({m}, {n}) = {result_gcd} (числа {'взаимно простые' if result_gcd == 1 else 'не взаимно простые'})")
    print(" " * 60)

if __name__ == "__main__":
    main()