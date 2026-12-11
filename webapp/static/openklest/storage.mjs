// Локальное состояние: отказ хранилища не мешает игре.
export const KEY='openklest.online.v1';
export const validId=id=>typeof id==='string'&&/^[a-f0-9]{64}$/.test(id);
export function read(storage){try{const s=JSON.parse(storage.getItem(KEY));if(s?.schema!==1)return defaults();return {schema:1,language:['0','1','all'].includes(s.language)?s.language:'1',zoom:Number.isInteger(s.zoom)&&s.zoom>=20&&s.zoom<=56?s.zoom:null,completed:Array.isArray(s.completed)?[...new Set(s.completed.filter(validId))].slice(-10000):[],current:validId(s.current?.id)?s.current:null};}catch{return defaults();}}
export function defaults(){return {schema:1,language:'1',zoom:null,completed:[],current:null};}
export function save(storage,state){try{storage.setItem(KEY,JSON.stringify(state));return true;}catch{return false;}}
export function snapshot(id,game){return {id,letters:[...game.values],seconds:game.seconds};}
export function restore(game,s){if(!s)return; if(Array.isArray(s.letters))for(const pair of s.letters.slice(0,65536)){if(Array.isArray(pair)&&typeof pair[0]==='string'&&typeof pair[1]==='string')game.put(pair[0],pair[1]);}const seconds=Number.isSafeInteger(s.seconds)&&s.seconds>=0?Math.min(s.seconds,31536000):0;game.started=Date.now()-seconds*1000;game.finished=game.complete?Date.now():null;}
export function mark(state,id){if(validId(id)&&!state.completed.includes(id))state.completed.push(id);state.completed=state.completed.slice(-10000);}
