// Размер клетки для подгонки по ширине; крупные сетки прокручиваются.
export function fitCell(width, columns){
 if(!Number.isFinite(width)||!Number.isInteger(columns)||columns<1)return 32;
 return Math.max(24,Math.min(56,Math.floor((width-columns+1)/columns)));
}
export function adjacentWord(words,current,delta){
 if(!words.length)return null;
 const i=words.indexOf(current);
 return words[i<0?(delta<0?words.length-1:0):(i+delta+words.length)%words.length];
}
