import csv
import collections
import time
import os
import math

# Польский алфавит (32 символа)
POLISH_ALPHABET = "AĄBCĆDEĘFGHIJKLŁMNŃOÓPQRSŚTUVWYZŹŻ"
N = len(POLISH_ALPHABET)  # 32
HALF = N // 2  # 16

def get_frequencies_from_indices(indices):
    """Вычисляет частоты появления каждого индекса (0-31)"""
    count = collections.Counter(indices)
    total = len(indices) if indices else 1
    return {i: count.get(i, 0) / total for i in range(N)}

def get_frequencies_from_text(text):
    """Вычисляет частоты букв, преобразуя их в индексы"""
    indices = [POLISH_ALPHABET.index(c) for c in text.upper() if c in POLISH_ALPHABET]
    return get_frequencies_from_indices(indices)

def affine_encrypt_to_indices(text, a, b):
    """Аффинный шифр: возвращает список числовых индексов"""
    if math.gcd(a, N) != 1:
        raise ValueError(f"a={a} не взаимно просто с N={N}")
    
    indices = []
    for char in text.upper():
        if char in POLISH_ALPHABET:
            x = POLISH_ALPHABET.index(char)
            indices.append((a * x + b) % N)
    return indices

def _porta_transform(char_idx, key_pair_idx):
    """
    Исправленная логика Порты для 32 символов.
    Обеспечивает обратимость и корректную работу с половинами.
    """
    if char_idx < HALF:
        return ((char_idx + key_pair_idx) % HALF) + HALF
    else:
        return (char_idx - HALF - key_pair_idx) % HALF

def porta_encrypt_to_indices(text, key_word):
    """Шифр Порты: возвращает список числовых индексов"""
    if not key_word:
        return [POLISH_ALPHABET.index(c) for c in text.upper() if c in POLISH_ALPHABET]
        
    key_indices = []
    for k in key_word.upper():
        if k in POLISH_ALPHABET:
            key_indices.append(POLISH_ALPHABET.index(k) // 2)
    
    if not key_indices:
        return []
        
    res_indices = []
    symbol_counter = 0
    for char in text.upper():
        if char in POLISH_ALPHABET:
            char_idx = POLISH_ALPHABET.index(char)
            k_idx = key_indices[symbol_counter % len(key_indices)]
            res_indices.append(_porta_transform(char_idx, k_idx))
            symbol_counter += 1
    return res_indices

if __name__ == "__main__":
    INPUT_FILE = "input.txt"
    
    if not os.path.exists(INPUT_FILE):
        with open(INPUT_FILE, 'w', encoding='utf-8') as f:
            f.write("PRZYKŁADOWY TEKST DO SZYFROWANIA")
    
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        original_text = f.read()
    
    # 1. Аффинный шифр
    A, B = 5, 7
    start = time.perf_counter()
    aff_indices = affine_encrypt_to_indices(original_text, A, B)
    time_aff = time.perf_counter() - start
    
    # 2. Шифр Порты
    PORTA_KEY = "KULIASHOU"
    start = time.perf_counter()
    porta_indices = porta_encrypt_to_indices(original_text, PORTA_KEY)
    time_porta = time.perf_counter() - start
    
    # --- ИЗМЕНЕНИЕ 1: Сохраняем зашифрованные тексты ЧИСЛАМИ (как на фото) ---
    with open('encrypted_affine.txt', 'w', encoding='utf-8') as f:
        f.write(" ".join([str(i).zfill(3) for i in aff_indices]))
        
    with open('encrypted_porta.txt', 'w', encoding='utf-8') as f:
        f.write(" ".join([str(i).zfill(3) for i in porta_indices]))

    # Считаем частоты для графиков
    freq_orig = get_frequencies_from_text(original_text)
    freq_aff = get_frequencies_from_indices(aff_indices)
    freq_porta = get_frequencies_from_indices(porta_indices)
    
    # --- ИЗМЕНЕНИЕ 2: Запись в CSV (убрана колонка с буквами для гистограммы) ---
    with open('data_for_graphs.csv', 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';')
        # Оставляем только числовой индекс для оси X и данные частот
        writer.writerow(['Индекс', 'Исходный_текст', 'Аффинный', 'Порта'])
        for i in range(N):
            writer.writerow([
                i, # Число от 0 до 31
                f"{freq_orig.get(i, 0):.6f}".replace('.', ','), 
                f"{freq_aff.get(i, 0):.6f}".replace('.', ','),
                f"{freq_porta.get(i, 0):.6f}".replace('.', ',')
            ])
    
    print(f"✅ Готово. Результаты в 'data_for_graphs.csv'")
    print(f"Порта (время): {time_porta:.6f}с")
    print(f"Аффинный (время): {time_aff:.6f}с")