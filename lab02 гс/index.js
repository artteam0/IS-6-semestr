const fs = require('fs');

const fioRus = "кулешов артем алексеевич";
const fioFra = "koulechov artiom alekseevitch";
const fioBul = "кулешов артьом алексеевич";

function analyzeText(text) {
    const cleanText = text.toLowerCase().replace(/[^а-яa-zäöüßéèêàùâçîïœ ]/g, '');
    const charMap = {};
    for (let char of cleanText) {
        charMap[char] = (charMap[char] || 0) + 1;
    }

    const total = cleanText.length;
    let entropy = 0;
    const stats = [];

    for (let char in charMap) {
        const p = charMap[char] / total;
        entropy -= p * Math.log2(p);
        stats.push({ char, p });
    }

    return { entropy, stats: stats.sort((a, b) => b.p - a.p) };
}

const fraData = analyzeText(fs.readFileSync('fra.txt', 'utf8'));
const bulData = analyzeText(fs.readFileSync('bul.txt', 'utf8'));

console.log(`Энтропия FR: ${fraData.entropy.toFixed(4)} бит/симв`);
console.log(`Энтропия BG: ${bulData.entropy.toFixed(4)} бит/симв\n`);

const binEntropy = 0.9880; 
console.log(`Энтропия бинарного алфавита: ${binEntropy.toFixed(4)} бит/бит\n`);

const infoFra = fioFra.length * fraData.entropy;
const infoBul = fioBul.length * bulData.entropy;
const binLenFra = fioFra.length * 8;
const binLenBul = fioBul.length * 8;

console.log(`FR т ${fioFra.length}: ${infoFra.toFixed(4)} бит`);
console.log(`FR б ${binLenFra}: ${(binLenFra * binEntropy).toFixed(4)} бит`);
console.log(`BG т ${fioBul.length}: ${infoBul.toFixed(4)} бит`);
console.log(`BG б ${binLenBul}: ${(binLenBul * binEntropy).toFixed(4)} бит\n`);

[0.1, 0.5, 1.0].forEach(p => {
    const hYX = (p === 0 || p === 1) ? 0 : -(p * Math.log2(p) + (1 - p) * Math.log2(1 - p));
    const hE = 1 - hYX;
    const totalInfo = binLenFra * hE;
    console.log(`p = ${p}: H(Y|X) = ${hYX.toFixed(4)}, He = ${hE.toFixed(4)}, I = ${totalInfo.toFixed(4)} бит`);
});

const csvContentFra = fraData.stats.map(s => `${s.char === ' ' ? '(space)' : s.char},${s.p.toFixed(4)}`).join('\n');
fs.writeFileSync('stats_fra.csv', 'Symbol,Probability\n' + csvContentFra);
const csvContentBul = bulData.stats.map(s => `${s.char === ' ' ? '(space)' : s.char},${s.p.toFixed(4)}`).join('\n');
fs.writeFileSync('stats_bul.csv', 'Symbol,Probability\n' + csvContentBul);