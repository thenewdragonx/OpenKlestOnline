export function choose(index, language, previous, random=Math.random, completed=[]){
 if(index.schema!==1 || !index.languages) throw Error('Некорректный индекс');
 const ids=language==='all'?Object.values(index.languages).flat():index.languages[language];
 if(!Array.isArray(ids)||!ids.length||ids.some(id=>! /^[a-f0-9]{64}$/.test(id))) throw Error('Нет доступных кроссвордов');
 const done=new Set(completed);
 const unseen=ids.filter(id=>!done.has(id)&&id!==previous);
 const pool=unseen.length?unseen:ids.length>1?ids.filter(id=>id!==previous):ids;
 return pool[Math.floor(random()*pool.length)];
}
