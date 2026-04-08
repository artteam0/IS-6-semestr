import math
import time
import pandas as pd
from collections import Counter
import os

class PolishCipher:
    def __init__(self, name_key="ARTEM", surname_key="KULESZOW"):
        self.name_key = name_key.upper()
        self.surname_key = surname_key.upper()
        # Польский алфавит для анализа
        self.alphabet = "AĄBCĆDEĘFGHIJKLŁMNŃOÓPQRSŚTUVWXYZŹŻ "

    def _get_frequencies(self, text):
        """Считает процентное вхождение каждого символа алфавита"""
        count = Counter(text.upper())
        total = len(text) if len(text) > 0 else 1
        return {char: (count.get(char, 0) / total) * 100 for char in self.alphabet}

    # --- Метод 1: Маршрутная перестановка ---
    def route_encrypt(self, text, rows, cols):
        size = rows * cols
        # Если текст короче таблицы, дополняем пробелами
        padded_text = text.ljust(size)
        grid = [['' for _ in range(cols)] for _ in range(rows)]
        
        idx = 0
        for j in range(cols):
            for i in range(rows):
                if idx < len(padded_text):
                    grid[i][j] = padded_text[idx]
                    idx += 1
        
        result = ""
        for i in range(rows):
            result += "".join(grid[i])
        return result

    # --- Метод 2: Множественная перестановка ---
    def _get_permutation_order(self, key):
        key_list = list(enumerate(key))
        sorted_key = sorted(key_list, key=lambda x: x[1])
        return [i for i, char in sorted_key]

    def multiple_permutation_encrypt(self, text):
        cols = len(self.name_key)
        rows = math.ceil(len(text) / cols)
        padded_text = text.ljust(rows * cols)
        
        order_cols = self._get_permutation_order(self.name_key)
        grid = [list(padded_text[i:i+cols]) for i in range(0, len(padded_text), cols)]
        
        col_transposed = ""
        for r in range(rows):
            for idx in order_cols:
                col_transposed += grid[r][idx]
        
        row_key_len = len(self.surname_key)
        rows_v2 = math.ceil(len(col_transposed) / row_key_len)
        final_padded = col_transposed.ljust(rows_v2 * row_key_len)
        
        order_rows = self._get_permutation_order(self.surname_key)
        grid_v2 = [list(final_padded[i:i+row_key_len]) for i in range(0, len(final_padded), row_key_len)]
        
        result = ""
        for idx in order_rows:
            if idx < len(grid_v2):
                result += "".join(grid_v2[idx])
        return result

    def save_analysis_to_excel(self, original, res1, res2, filename="cipher_analysis.xlsx"):
        freq_orig = self._get_frequencies(original)
        freq_res1 = self._get_frequencies(res1)
        freq_res2 = self._get_frequencies(res2)

        df = pd.DataFrame({
            'Символ': list(self.alphabet),
            'Исходный текст (%)': [freq_orig[c] for c in self.alphabet],
            'Маршрутная (%)': [freq_res1[c] for c in self.alphabet],
            'Множественная (%)': [freq_res2[c] for c in self.alphabet]
        })

        writer = pd.ExcelWriter(filename, engine='xlsxwriter')
        df.to_excel(writer, sheet_name='Анализ', index=False)

        workbook  = writer.book
        worksheet = writer.sheets['Анализ']

        def create_chart(col_index, chart_title, position):
            chart = workbook.add_chart({'type': 'column'})
            chart.add_series({
                'name':       ['Анализ', 0, col_index],
                'categories': ['Анализ', 1, 0, len(self.alphabet), 0],
                'values':     ['Анализ', 1, col_index, len(self.alphabet), col_index],
            })
            chart.set_title({'name': chart_title})
            chart.set_x_axis({'name': 'Символы'})
            chart.set_y_axis({'name': 'Частота (%)'})
            worksheet.insert_chart(position, chart)

        create_chart(1, 'Частоты: Исходный текст', 'F2')
        create_chart(2, 'Частоты: Маршрутная перестановка', 'F18')
        create_chart(3, 'Частоты: Множественная перестановка', 'F34')

        writer.close()
        print(f"✅ Анализ успешно сохранен в файл: {filename}")

# --- Запуск ---
if __name__ == "__main__":
    file_path = "input.txt"
    
    if not os.path.exists(file_path):
        print(f"❌ Ошибка: Файл {file_path} не найден! Создайте его рядом со скриптом.")
    else:
        # 1. Читаем текст из файла
        with open(file_path, "r", encoding="utf-8") as f:
            raw_content = f.read()

        # 2. Очищаем текст: оставляем только буквы польского алфавита и пробелы
        cipher = PolishCipher()
        clean_text = "".join([char.upper() for char in raw_content if char.upper() in cipher.alphabet])
        
        if len(clean_text) == 0:
            print("❌ Файл пуст или не содержит подходящих символов.")
        else:
            print(f"📝 Текст загружен. Длина: {len(clean_text)} символов.")

            # 3. Шифруем
            # Для маршрутной рассчитаем размеры таблицы автоматически
            cols_route = 20
            rows_route = math.ceil(len(clean_text) / cols_route)
            
            res1 = cipher.route_encrypt(clean_text, rows_route, cols_route)
            res2 = cipher.multiple_permutation_encrypt(clean_text)

            # 4. Сохраняем в Excel
            cipher.save_analysis_to_excel(clean_text, res1, res2)