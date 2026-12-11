import {test} from 'node:test';import assert from 'node:assert/strict';import {Game,move} from '../webapp/static/openklest/game.mjs';
const w={answer:'КОТ',cells:[[0,0],[0,1],[0,2]]};
test('ввод и регистр',()=>{const g=new Game([w]);assert(g.put('0,0','к'));assert.equal(g.values.get('0,0'),'К');});
test('недопустимый ввод',()=>{const g=new Game([w]);assert(!g.put('0,0','12'));assert(!g.put('9,9','А'));});
test('проверка',()=>{const g=new Game([w]);g.put('0,0','а');assert.deepEqual(g.check().map(x=>x[1]),['wrong','empty','empty']);});
test('подсказки и завершение',()=>{const g=new Game([w]);for(const k of g.answers.keys())g.hint(k);assert(g.complete);assert.equal(g.percent,100);assert(g.finished!==null);g.erase('0,0');assert(!g.complete);assert.equal(g.finished,null);});
test('навигация',()=>{assert.equal(move(w,'0,0',1),'0,1');assert.equal(move(w,'0,2',1),'0,2');});
test('пересечение',()=>{assert.throws(()=>new Game([w,{answer:'А',cells:[[0,0]]}]));});
test('английский',()=>{const g=new Game([{answer:'CAT',cells:w.cells}]);g.put('0,0','c');assert.equal(g.check()[0][1],'correct');});
