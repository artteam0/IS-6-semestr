const fs = require('fs');
const { performance } = require('perf_hooks');
const xlsx = require('xlsx');

// Польский алфавит (32 символа)
const ALPHABET = "aąbcćdeęfghijklłmnńoópqrsśtuvwyzźż";
const N = ALPHABET.length; // 32

/**
 * ПОРТА: Биграммный метод
 * Превращает пару букв в одно трехзначное число (001 - 1024)
 */
function portaEncryptMethodical(text) {
    let encryptedNumbers = [];
    // Очистка текста: только польские буквы
    let cleanText = text.toLowerCase().replace(/[^a-ąbcćdeęfghijklłmnńoópqrsśtuvwyzźż]/g, '');
    
    // Дополнение до четности
    if (cleanText.length % 2 !== 0) cleanText += 'x';

    for (let i = 0; i < cleanText.length; i += 2) {
        const rowChar = cleanText[i];
        const colChar = cleanText[i + 1];

        const rowIdx = ALPHABET.indexOf(rowChar);
        const colIdx = ALPHABET.indexOf(colChar);

        if (rowIdx !== -1 && colIdx !== -1) {
            // Формула: (RowIndex * 32) + ColIndex + 1
            const cellValue = (rowIdx * N) + colIdx + 1;
            encryptedNumbers.push(cellValue.toString().padStart(3, '0'));
        }
    }
    return encryptedNumbers;
}

function portaDecryptMethodical(numbers) {
    let result = '';
    for (let numStr of numbers) {
        const val = parseInt(numStr, 10) - 1;
        const rowIdx = Math.floor(val / N);
        const colIdx = val % N;
        result += ALPHABET[rowIdx] + ALPHABET[colIdx];
    }
    return result;
}

function calculateFrequencies(data, isPortaNumeric = false) {
    const counts = {};
    let total = 0;

    if (isPortaNumeric) {
        // Для Порты считаем частоту каждой буквы, входящей в биграммы
        data.forEach(numStr => {
            const val = parseInt(numStr, 10) - 1;
            const rIdx = Math.floor(val / N);
            const cIdx = val % N;
            [ALPHABET[rIdx], ALPHABET[cIdx]].forEach(char => {
                counts[char] = (counts[char] || 0) + 1;
                total++;
            });
        });
    } else {
        for (let char of data.toLowerCase()) {
            if (ALPHABET.includes(char)) {
                counts[char] = (counts[char] || 0) + 1;
                total++;
            }
        }
    }

    const frequencies = {};
    for (let char of ALPHABET) {
        frequencies[char] = total > 0 ? Number(((counts[char] || 0) / total * 100).toFixed(4)) : 0;
    }
    return frequencies;
}

function exportToExcel(originalText, encPortaNumbers) {
    const origFreq = calculateFrequencies(originalText);
    const portaFreq = calculateFrequencies(encPortaNumbers, true);

    const data = [];
    for (let char of ALPHABET) {
        data.push({
            'Индекс': ALPHABET.indexOf(char),
            'Символ': char.toUpperCase(),
            'Исходный текст (%)': origFreq[char],
            'Порта (биграммы) (%)': portaFreq[char]
        });
    }

    const worksheet = xlsx.utils.json_to_sheet(data);
    const workbook = xlsx.utils.book_new();
    xlsx.utils.book_append_sheet(workbook, worksheet, "Анализ Порта");
    xlsx.writeFile(workbook, 'porta_analysis.xlsx');
    console.log('✅ Файл porta_analysis.xlsx создан.');
}

function main() {
    const INPUT_FILE = 'input.txt';
    let rawText = '';

    try {
        rawText = fs.readFileSync(INPUT_FILE, 'utf8');
    } catch (e) {
        console.log(`❌ Файл ${INPUT_FILE} не найден!`);
        return;
    }

    // Шифрование
    const startEnc = performance.now();
    const encrypted = portaEncryptMethodical(rawText);
    const timeEnc = performance.now() - startEnc;

    // Дешифрование
    const startDec = performance.now();
    const decrypted = portaDecryptMethodical(encrypted);
    const timeDec = performance.now() - startDec;

    console.log(`--- Результаты (Порта, PL) ---`);
    console.log(`Зашифрование: ${timeEnc.toFixed(4)} мс`);
    console.log(`Расшифрование: ${timeDec.toFixed(4)} мс`);
    console.log(`Коды (первые 5): ${encrypted.slice(0, 5).join(' ')}`);

    // Сохранение кодов в текстовый файл
    fs.writeFileSync('encrypted_porta_codes.txt', encrypted.join(' '));

    // Экспорт частот для гистограммы
    exportToExcel(rawText, encrypted);
}

main();