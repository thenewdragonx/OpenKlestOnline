// Состояние игры не требует сети. Ключ клетки: строка,столбец.
export const normalize = s => String(s).normalize('NFC').toUpperCase();
export class Game {
 constructor(words){this.answers=new Map();this.values=new Map();this.started=Date.now();this.finished=null;this.correctCount=0;for(const w of words){const letters=Array.from(normalize(w.answer));if(letters.length!==w.cells.length)throw Error('Длина ответа');w.cells.forEach((c,i)=>{const k=c.join(',');if(this.answers.has(k)&&this.answers.get(k)!==letters[i])throw Error('Пересечение');this.answers.set(k,letters[i]);});}}
 put(k,s){const v=normalize(s);if(!this.answers.has(k)||!/^\p{L}$/u.test(v))return false;this.setValue(k,v);this.update();return true;}
 erase(k){this.setValue(k,undefined);this.update();}
 hint(k){if(!this.answers.has(k))return false;this.setValue(k,this.answers.get(k));this.update();return true;}
 check(keys=this.answers.keys()){return Array.from(keys,k=>[k,!this.values.has(k)?'empty':this.values.get(k)===this.answers.get(k)?'correct':'wrong']);}
 setValue(k,v){if(!this.answers.has(k))return;const a=this.answers.get(k);if(this.values.get(k)===a)this.correctCount--;if(v===undefined)this.values.delete(k);else this.values.set(k,v);if(v===a)this.correctCount++;}
 get complete(){return this.answers.size>0&&this.correctCount===this.answers.size;}
 get percent(){return Math.round(100*this.values.size/Math.max(1,this.answers.size));}
 update(){this.finished=this.complete?(this.finished??Date.now()):null;}
 get seconds(){return Math.max(0,Math.floor(((this.finished??Date.now())-this.started)/1000));}
}
export function move(word,key,delta){const keys=word?.cells.map(c=>c.join(','))??[];const i=keys.indexOf(key);return i<0?key:keys[Math.max(0,Math.min(keys.length-1,i+delta))];}
