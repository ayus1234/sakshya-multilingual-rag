const $=s=>document.getElementById(s),esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;'), modes={llm:'LLM',rag:'RAG',multilingual:'Multilingual',evidence:'Evidence-aware'},cases=rows.filter((r,i)=>i%4===0)
let selected=0,mode='evidence',lang='',dataset='',term='',localModel=false
const buttons=()=>Object.entries(modes).map(([k,v])=>'<button class="'+(mode===k?'on':'')+'" onclick="changeMode(\''+k+'\')">'+v+'</button>').join('')
function changeMode(k){mode=k;render()}
function view(n){
 document.querySelectorAll('nav button').forEach((b,i)=>b.classList.toggle('on',i===n))
 $('page').innerHTML=[
 '<h1>Explore the evidence</h1><div class="muted">Compare saved model responses to the same question across four modes.</div><section><article><aside><div class="row spread"><b>Study cases</b><small id="count"></small></div><input aria-label="Filter questions" placeholder="Search questions…" id="filter"><div class="row"><select aria-label="Dataset" id="dataset"><option value="">All datasets</option><option value="xquad">XQuAD</option><option value="synthetic">Synthetic</option></select><select aria-label="Language" id="lang"><option value="">Both languages</option><option value="en">English</option><option value="hi">हिन्दी</option></select></div></aside><div id="list"></div></article><article id="detail"></article></section>',
 '<h1>Ask a question</h1><p>Search 480 English and Hindi passages from XQuAD by keyword.</p><article><form class="row" id="ask"><input id="query" required maxlength="400" placeholder="Ask in English or Hindi…" aria-label="Question"><select id="engine" aria-label="Engine"><option value="">Passage search</option></select><button class="primary">Search</button></form><p id="hint" class="muted">Search returns source excerpts. Model outputs are available in Study explorer.</p><div class="row"><button onclick="sample(0)">Sky Digital</button><button onclick="sample(5)">सेप्टीसीमिया</button></div></article><div id="hits" aria-live="polite"></div>',
 '<h1>Evaluation results</h1><p>477 of 480 executions completed. Three Hindi XQuAD runs failed citation validation.</p><div class="row"><select id="scope" aria-label="Results breakdown" onchange="results()"><option value="">Both languages</option><option value="en">English</option><option value="hi">हिन्दी</option></select><small>Percentages · Higher coverage means more questions answered</small></div><section class="grid" id="charts"></section><h3>Synthetic conditions</h3><div id="conditions"></div><p>Correct abstention is measured on unanswerable cases. Citation hit measures ID overlap on answered runs. It does not verify support for the answer.</p>'
 ][n]
 if(n===0){$('filter').value=term;$('lang').value=lang;$('dataset').value=dataset;for(let id of ['filter','lang','dataset'])$(id).oninput=listing;listing()}
 if(n===1){$('ask').onsubmit=search;if(localModel)enable()}
 if(n===2)results()
}
function listing(){
 lang=$('lang').value;dataset=$('dataset').value;term=$('filter').value
 const ids=cases.map((r,i)=>i).filter(i=>{let r=cases[i];return (!lang||r.lang===lang)&&(!dataset||(dataset==='xquad')===(r.condition==='xquad'))&&r.question.toLowerCase().includes(term.trim().toLowerCase())})
 $('count').textContent=ids.length+' / 120'
 $('list').innerHTML=ids.map(i=>'<button id="r'+i+'" onclick="selected='+i+';render()"><small>'+cases[i].lang.toUpperCase()+' · '+cases[i].condition.replaceAll('_',' ')+'</small><br>'+esc(cases[i].question)+'</button>').join('')
 if(!ids.includes(selected))selected=ids[0]
 render()
}
function render(){
 if(selected===undefined){$('detail').textContent='No study cases match. Try a shorter phrase or clear the filters.';return}
 document.querySelectorAll('#list button').forEach(b=>b.classList.toggle('on',b.id==='r'+selected))
 const r=rows.slice(selected*4,selected*4+4).find(a=>a.mode===mode)
 let status=r.error?'Execution failed':r.condition==='xquad'?(+r.match?'Exact match':'No exact match'):(+r.match?'Correct':'Incorrect')
 $('detail').innerHTML='<div class="row spread"><label>'+r.condition.replaceAll('_',' ')+' · '+r.lang+'</label><small>Saved run &nbsp; / &nbsp; Qwen2.5 1.5B</small></div><h2>'+esc(r.question)+'</h2><div class="row">'+buttons()+'</div><div class="soft"><div class="row spread"><label>'+(r.abstained?'Abstained':'Model response')+'</label><small>'+r.seconds.toFixed(2)+' s</small></div><h2>'+esc(r.error||r.answer||'No answer')+'</h2><div>'+status+'</div></div><div class="row spread"><b>Reference answer</b>'+esc(r.gold.join(' / ')||'Unanswerable')+'</div><hr><div class="row spread"><b>Cited evidence</b><small>'+esc(r.citations.join(', ')||'No citation')+'</small></div>'+r.cited_evidence.map(t=>'<p class="muted">'+esc(t)+'</p>').join('')+'<small>Recorded model output may contain errors. Citation support awaits manual review.</small>'
}
function results(){
 let l=$('scope').value
 $('charts').innerHTML=['xquad','synthetic'].map((d,i)=>{
 let file=d+(l?'_language':'_modes'),t=tables[file].filter(r=>!l||r.lang===l)
 return '<article><label>'+(i?'Synthetic':'XQuAD')+' · '+t[0].n+' runs per mode</label>'+ (i?['correct','answerable_accuracy','correct_abstention']:['em','token_f1','coverage','citation_hit']).map(k=>'<h3>'+({correct:'Overall accuracy',em:'Exact match',token_f1:'Token F1'}[k]||k.replaceAll('_',' '))+'</h3>'+t.map(r=>'<div class="row spread">'+modes[r.mode]+'<b>'+(r[k]?r[k]+'%':'N/A')+'</b></div><div class="bar"><div style="width:'+Number(r[k])+'%;background:'+(r.mode==='evidence'?'#00867b':'#426790')+'"></div></div>').join('')).join('')+'<a download href="'+file+'.csv">Download CSV ↓</a></article>'}).join('')
 $('conditions').innerHTML='<article><label>Overall accuracy · Both languages · 20 cases per mode</label>'+tables.synthetic_condition.map(r=>'<p>'+r.condition.replaceAll('_',' ')+' · '+modes[r.mode]+' <b>'+r.correct+'%</b></p>').join('')+'</article>'
}
function sample(i){$('query').value=cases[i].question;$('ask').requestSubmit()}
const words=t=>new Set((t.toLowerCase().match(/[\p{L}\p{N}\p{M}]+/gu)||[]).filter(w=>!('what is how many the of a in and to for did do was are on क्या है हैं का की के को में और'.split(' ').includes(w))))
const index=docs.map(d=>words(d.slice(1).join(' ')))
async function search(e){
 e.preventDefault()
 let q=$('query').value.trim(),k=$('engine').value,out=$('hits')
 if(!q)return
 if(k){out.textContent='Running the local model…';try{let r=await(await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q,mode:k})})).json();out.innerHTML='<article><h2>'+esc(r.error||r.text)+'</h2>'+esc((r.citations||[]).join(', '))+(r.evidence||[]).map(t=>'<p>'+esc(t)+'</p>').join('')+'</article>'}catch{out.textContent='Local inference unavailable.'}return}
 let w=[...words(q)],scores=w.map(v=>Math.log(481/(1+index.filter(b=>b.has(v)).length)))
 let hits=index.map((a,i)=>[i,w.reduce((n,v,j)=>n+(a.has(v)?scores[j]:0),0)]).filter(a=>a[1]>0).sort((a,b)=>b[1]-a[1]).slice(0,5)
 out.innerHTML=hits.map(([i])=>{let [l,t,p]=docs[i];return '<article style="margin-top:16px"><label>'+l+' · XQuAD · '+esc(t.replaceAll('_',' '))+'</label><p>'+esc(p)+'</p></article>'}).join('')||'<p>No matching passage. Try another keyword.</p>'
}
function enable(){ $('engine').innerHTML+=Object.entries(modes).map(([k,v])=>'<option value="'+k+'">Local · '+v+'</option>').join('');$('hint').textContent='Choose a local Qwen mode for new answers or search for excerpts.'}
view(0)
if(['localhost','127.0.0.1'].includes(location.hostname))fetch('/api/status').then(r=>r.json()).then(r=>{localModel=r.ready;if(localModel&&$('engine'))enable()}).catch(()=>{})
