import {read,save,snapshot,restore,mark} from './storage.mjs';
import {Game,move} from './game.mjs';
import {fitCell, adjacentWord} from './mobile.mjs';
import {selectWord} from './selection.mjs';
import {choose} from './catalog.mjs';
const base=new URL(document.body.dataset.catalog,location.href), status=document.querySelector('#status'), next=document.querySelector('#next'), language=document.querySelector('#language');
let storage;try{storage=window.localStorage;}catch{}
const state=read(storage);language.value=state.language;
let currentId=null;
function persist(){if(currentGame&&currentId){state.current=snapshot(currentId,currentGame);if(currentGame.complete)mark(state,currentId);}document.querySelector("#statistics").textContent=`Разгадано: ${state.completed.length}`;document.querySelector("#storage-status").textContent=save(storage,state)?"":"Локальное сохранение недоступно";}
let index, previous, generation=0, columns=0;
const mobile=matchMedia("(max-width: 760px)");
const clueList=document.querySelector("#clue-list");
function layout(){clueList.open=!mobile.matches;}
mobile.addEventListener("change",layout);layout();
function setZoom(value){zoom.value=String(value);document.querySelector("#grid").style.setProperty("--cell",`${value}px`);document.querySelector("#zoom-value").textContent=`${value} px`;}
function fit(){if(columns)setZoom(fitCell(document.querySelector(".scroll").clientWidth-4,columns));}

async function json(path,signal){const r=await fetch(new URL(path,base),{signal});if(!r.ok)throw Error(`HTTP ${r.status}`);return r.json();}
let currentGame=null;
function render(p,id,resume){
 if(p.schema!==1||!Number.isInteger(p.rows)||!Number.isInteger(p.columns)||p.rows<1||p.columns<1||p.rows>256||p.columns>256||p.grid.length!==p.rows||p.grid.some(r=>r.length!==p.columns||!/^[.#]+$/.test(r)))throw Error('Некорректная сетка');
 const grid=document.querySelector('#grid'), clues=document.querySelector('#clues'), numbers=new Map(p.words.map(w=>[w.cells[0].join(','),w.number]));
 const fragment=document.createDocumentFragment(), cells=new Map(), buttons=new Map();
 const game=new Game(p.words);if(resume)restore(game,resume);currentGame=game;currentId=id;
 let active=null, word=null, highlighted=new Set(), selectedButton=null;
 const keyboard=document.querySelector('#keyboard');
 let checkedKeys=new Set();
 function refresh(changed=null){for(const k of checkedKeys){cells.get(k)?.classList.remove("correct","wrong");}checkedKeys.clear();for(const [k,c] of changed===null?cells:[[changed,cells.get(changed)]]){if(!c)continue;c.querySelector('.letter').textContent=game.values.get(k)||'';c.classList.remove('correct','wrong');}document.querySelector('#progress').textContent=`Заполнено: ${game.percent}%`;document.querySelector('#result').textContent=game.complete?'Кроссворд разгадан!':'';persist();}
 function advance(delta){if(!active)return;const k=move(word,active,delta);highlight(word,k);cells.get(k)?.focus({preventScroll:true});cells.get(k)?.scrollIntoView({block:'nearest',inline:'nearest'});}
 function enter(s){if(game.put(active,s)){refresh(active);advance(1);}}
 function erase(){if(!active)return;if(!game.values.has(active))advance(-1);game.erase(active);refresh(active);}
 function check(keys){const result=game.check(keys);for(const k of checkedKeys)cells.get(k)?.classList.remove('correct','wrong');checkedKeys.clear();for(const [k,state] of result)if(state!=='empty'){cells.get(k)?.classList.add(state);checkedKeys.add(k);}document.querySelector('#result').textContent=`Верно: ${result.filter(x=>x[1]==='correct').length} из ${result.length}`;}
 document.querySelector('#check-all').onclick=()=>check();document.querySelector('#check-word').onclick=()=>{if(word)check(word.cells.map(c=>c.join(',')));};document.querySelector('#hint').onclick=()=>{if(game.hint(active)){refresh(active);advance(1);}};
 keyboard.replaceChildren();for(const ch of (p.language_flag===1?'ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮЁ':'QWERTYUIOPASDFGHJKLZXCVBNM')){const b=document.createElement('button');b.type='button';b.textContent=ch;b.onclick=()=>enter(ch);keyboard.append(b);}const del=document.createElement('button');del.type='button';del.textContent='⌫';del.setAttribute('aria-label','Удалить букву');del.onclick=erase;keyboard.append(del);
 grid.onkeydown=e=>{if(e.ctrlKey||e.altKey||e.metaKey||e.isComposing)return;if(/^\p{L}$/u.test(e.key)){e.preventDefault();enter(e.key);}else if(e.key==='Backspace'||e.key==='Delete'){e.preventDefault();if(e.key==='Backspace')erase();else{game.erase(active);refresh(active);}}else if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)&&active){e.preventDefault();const [y,x]=active.split(',').map(Number),d={ArrowLeft:[0,-1],ArrowRight:[0,1],ArrowUp:[-1,0],ArrowDown:[1,0]}[e.key],r=y+d[0],c=x+d[1],k=`${r},${c}`;if(cells.has(k)){highlight(selectWord(p.words,r,c,word),k);cells.get(k).focus();}}};

 function highlight(w,key){cells.get(active)?.classList.remove('active');word=w;active=key;const keys=new Set(w?.cells.map(c=>c.join(','))||[]);for(const k of highlighted)if(!keys.has(k))cells.get(k)?.classList.remove('word');for(const k of keys)if(!highlighted.has(k))cells.get(k)?.classList.add('word');highlighted=keys; if(selectedButton){selectedButton.classList.remove('selected');selectedButton.setAttribute('aria-pressed','false');}selectedButton=buttons.get(w);if(selectedButton){selectedButton.classList.add('selected');selectedButton.setAttribute('aria-pressed','true');}cells.get(key)?.classList.add('active');document.querySelector('#active-clue').textContent=w?`${w.number}. ${w.question}`:'Выберите клетку или вопрос.';}
 p.grid.forEach((r,y)=>[...r].forEach((c,x)=>{const cell=document.createElement(c==='#'?'div':'button');if(c!== '#'){cell.type='button';cell.setAttribute('aria-label',`Строка ${y+1}, столбец ${x+1}`);const key=`${y},${x}`;cells.set(key,cell);const letter=document.createElement('span');letter.className='letter';cell.append(letter);cell.addEventListener('click',()=>highlight(selectWord(p.words,y,x,word,active===key),key));}cell.className='cell'+(c==='#'?' black':'');const n=numbers.get(`${y},${x}`);if(n){const s=document.createElement('small');s.textContent=n;cell.append(s);}fragment.append(cell);}));
 const cf=document.createDocumentFragment();for(const [dir,title] of [['h','По горизонтали'],['v','По вертикали']]){const h=document.createElement('h2');h.textContent=title;cf.append(h);for(const w of p.words.filter(w=>w.direction===dir).sort((a,b)=>a.number-b.number)){const q=document.createElement('button');q.type='button';q.className='clue';q.setAttribute('aria-pressed','false');q.textContent=`${w.number}. ${w.question}`;buttons.set(w,q);q.addEventListener('click',()=>{const key=w.cells[0].join(',');highlight(w,key);cells.get(key)?.focus({preventScroll:true});cells.get(key)?.scrollIntoView({block:'nearest',inline:'nearest'});});cf.append(q);}}
 grid.style.gridTemplateColumns=`repeat(${p.columns},var(--cell))`;grid.replaceChildren(fragment);clues.replaceChildren(cf);highlight(p.words[0],p.words[0]?.cells[0].join(','));refresh();
 columns=p.columns;if(state.zoom!==null)setZoom(state.zoom);else if(mobile.matches)fit();
 const ordered=[...p.words].sort((a,b)=>a.number-b.number||a.direction.localeCompare(b.direction));
 for(const [id,delta] of [["prev-word",-1],["next-word",1]]){const b=document.getElementById(id);b.disabled=!ordered.length;b.onclick=()=>{const w=adjacentWord(ordered,word,delta);if(!w)return;const key=w.cells[0].join(",");highlight(w,key);cells.get(key)?.focus({preventScroll:true});cells.get(key)?.scrollIntoView({block:"nearest",inline:"nearest"});};}
}
let pending;
async function load(resume=false){pending?.abort();pending=new AbortController();const signal=pending.signal;const token=++generation;next.disabled=true;status.textContent='Загрузка…';try{index??=await json('compact-index.json',signal);const saved=state.current;const ids=language.value==='all'?Object.values(index.languages).flat():index.languages[language.value];const id=resume&&ids?.includes(saved?.id)?saved.id:choose(index,language.value,previous,Math.random,state.completed);const p=await json(`puzzles/${id}.json`,signal);if(token!==generation)return;render(p,id,resume&&saved?.id===id?saved:null);previous=id;state.language=language.value;persist();status.textContent=`${p.columns} × ${p.rows}, слов: ${p.words.length}`;}catch(e){if(token===generation)status.textContent=`Не удалось загрузить: ${e.message}`;}finally{if(token===generation)next.disabled=false;}}
const zoom=document.querySelector('#zoom');zoom.addEventListener('input',()=>{document.querySelector('#grid').style.setProperty('--cell',`${zoom.value}px`);document.querySelector('#zoom-value').textContent=`${zoom.value} px`;state.zoom=Number(zoom.value);persist();});
document.querySelector('#fit').addEventListener('click',()=>{fit();state.zoom=null;persist();});
setInterval(()=>{if(currentGame){const s=currentGame.seconds;document.querySelector('#timer').textContent=`Время: ${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;}},1000);
next.addEventListener('click',()=>load());language.addEventListener('change',()=>load());window.addEventListener('pagehide',persist);document.addEventListener('visibilitychange',()=>{if(document.hidden)persist();});setInterval(()=>{if(currentGame&&!currentGame.complete)persist();},15000);load(true);
