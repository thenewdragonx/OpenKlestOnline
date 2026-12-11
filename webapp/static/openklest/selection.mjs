// Выбор слова на пересечении; повторное нажатие меняет направление.
export function selectWord(words,y,x,current,repeat=false){
 const candidates=words.filter(w=>w.cells.some(([r,c])=>r===y&&c===x));
 if(!candidates.length)return null;
 const i=candidates.indexOf(current);
 return i<0?candidates[0]:candidates[(i+(repeat?1:0))%candidates.length];
}
