const $=id=>document.getElementById(id)
const hex=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('')
const hash=async b=>hex(await crypto.subtle.digest('SHA-256',b))
function download(data,name){
 const a=$('save')
 URL.revokeObjectURL(a.href)
 a.href=URL.createObjectURL(new Blob([data]))
 a.download=name
 a.textContent='Download '+name
 a.hidden=false
}
$('go').onclick=async()=>{
 $('save').hidden=true
 $('go').disabled=true
 $('result').textContent='Working…'
 try{
 const r=await run()
 $('result').textContent=typeof r==='string'?r:JSON.stringify(r,null,2)
 }catch(e){$('result').textContent=e.message}
 finally{$('go').disabled=false}
}
$('data').value="{\"timestamp\":\"2026-12-23T10:02:00Z\",\"source\":\"192.0.2.10\",\"account\":\"demo-admin\",\"outcome\":\"failure\"}\n{\"timestamp\":\"2026-12-23T10:00:00Z\",\"source\":\"192.0.2.10\",\"account\":\"demo-admin\",\"outcome\":\"failure\"}\n{\"timestamp\":\"2026-12-23T10:04:00Z\",\"source\":\"192.0.2.10\",\"account\":\"demo-admin\",\"outcome\":\"failure\"}\n{\"timestamp\":\"2026-12-23T10:05:00Z\",\"source\":\"192.0.2.10\",\"account\":\"demo-admin\",\"outcome\":\"success\"}\n{\"timestamp\":\"2026-12-23T10:06:00Z\",\"source\":\"198.51.100.7\",\"account\":\"demo-reader\",\"outcome\":\"success\"}\n"
function run(){const lines=$('data').value.trimEnd().split('\n'); if(!lines[0]&&lines.length===1)throw Error('Enter records first.')

const events=[],rejected_lines=[],findings=[],pending=new Map()
lines.forEach((line,i)=>{
 if(!line.trim())return
 try{
 const r=JSON.parse(line),t=Date.parse(r.timestamp),account=r.account.trim().toLowerCase()
 if(!account||!Number.isFinite(t)||!/(Z|[+-]\d\d:\d\d)$/.test(r.timestamp)||!['success','failure'].includes(r.outcome))throw Error()
 let source=r.source
 if(typeof source!=='string'||!/^[0-9a-f:.]+$/i.test(source))throw Error()
 if(source.includes(':'))source=new URL('http://['+source+']/').hostname.slice(1,-1)
 else if(!/^\d+\.\d+\.\d+\.\d+$/.test(source)||source.split('.').some(x=>+x>255||String(+x)!==x))throw Error()
 events.push({t,source,account,line:i+1,outcome:r.outcome})
 }catch{rejected_lines.push(i+1)}
})
for(const e of events.sort((a,b)=>a.t-b.t)){
 const {t,source,account,line}=e,k=source+' '+account
 const q=(pending.get(k)||[]).filter(x=>t-x.t<=600000)
 if(e.outcome==='failure'){q.push(e);pending.set(k,q);continue}
 if(q.length>=3)findings.push({source,account,success_time:new Date(t).toISOString(),failure_count:q.length,evidence_lines:[...q.map(x=>x.line),line]})
 pending.delete(k)
}
return {events:events.length,rejected_lines,findings}

}