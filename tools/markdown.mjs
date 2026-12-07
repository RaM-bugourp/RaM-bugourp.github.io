import { readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
export const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function safeUrl(s){ if(/^(https?:|mailto:)/i.test(s)||/^(?![a-z][a-z0-9+.-]*:)[^\\\s]*$/i.test(s)) return esc(s); return '#unsafe-link'; }
export function safeImageUrl(s){ if(/^(?![a-z][a-z0-9+.-]*:)[^\\\s]*$/i.test(s)) return esc(s); return '#unsafe-link'; }
export function inline(s){ const tokens=[]; const t=v=>`\u0000${tokens.push(v)-1}\u0000`; let v=s.replace(/!\[([^\]]*)\]\(([^\s)]+)\)/g,(_,a,b)=>t(`<img src="${safeImageUrl(b)}" alt="${esc(a)}">`)).replace(/`([^`]+)`/g,(_,x)=>t('<code>'+esc(x)+'</code>')).replace(/\[([^\]]+)\]\(([^\s)]+)\)/g,(_,a,b)=>t(`<a href="${safeUrl(b)}">${esc(a)}</a>`)); v=esc(v).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/(?<!\*)\*([^*]+)\*(?!\*)/g,'<em>$1</em>'); return v.replace(/\u0000(\d+)\u0000/g,(_,i)=>tokens[+i]); }
export function markdown(body){
 const out=[]; let para=[],list=[],code=null,codeLines=[];
 const flush=()=>{if(para.length){out.push('<p>'+inline(para.join(' '))+'</p>');para=[];}if(list.length){out.push('<ul>'+list.map(x=>'<li>'+inline(x)+'</li>').join('')+'</ul>');list=[];}};
 for(const line of body.split(/\r?\n/)){
 if(line.startsWith('```')){if(code!==null){out.push('<pre><code>'+esc(codeLines.join('\n'))+'</code></pre>');code=null;codeLines=[];}else{flush();code=line.slice(3);}continue;}
 if(code!==null){codeLines.push(line);continue;}
 if(!line.trim()){flush();continue;}
 let m=line.match(/^(#{1,6}) (.+)$/);if(m){flush();const level=Math.min(6,m[1].length+1);out.push(`<h${level}>${inline(m[2])}</h${level}>`);continue;}
 if(line.startsWith('- ')){if(para.length)flush();list.push(line.slice(2));continue;}
 if(line.startsWith('> ')){flush();out.push('<blockquote><p>'+inline(line.slice(2))+'</p></blockquote>');continue;}
 if(list.length)flush();para.push(line);
 }
 if(code!==null)throw Error('Unclosed code block');flush();return out.join('\n');
}
export function parsePost(text,filename){
 const m=text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/);if(!m)throw Error(filename+': frontmatter required');
 const meta={};for(const line of m[1].split(/\r?\n/)){const p=line.match(/^([a-z]+):\s*(.*)$/);if(!p||p[1] in meta)throw Error(filename+': invalid metadata');const k=p[1];if(!['title','date','summary','tags','draft','kind'].includes(k))throw Error(filename+': unknown key '+k);meta[k]=JSON.parse(p[2]);}
 const slug=filename.replace(/\.md$/,'');if(!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug))throw Error('Invalid slug');
 for(const k of ['title','date','summary','kind'])if(typeof meta[k]!=='string'||!meta[k].trim())throw Error(filename+': required '+k);
 if(!/^\d{4}-\d{2}-\d{2}$/.test(meta.date)||new Date(meta.date+'T00:00:00Z').toISOString().slice(0,10)!==meta.date)throw Error('Invalid date');
 if(!Array.isArray(meta.tags)||!meta.tags.length||meta.tags.some(x=>typeof x!=='string'||!x.trim())||typeof meta.draft!=='boolean')throw Error('Invalid tags/draft');
 return {...meta,slug,body:m[2],html:markdown(m[2]),minutes:Math.max(1,Math.ceil(m[2].length/450))};
}
export function loadPosts(dir){return readdirSync(dir).filter(x=>x.endsWith('.md')).map(f=>parsePost(readFileSync(path.join(dir,f),'utf8'),f)).filter(p=>!p.draft).sort((a,b)=>b.date.localeCompare(a.date)||a.slug.localeCompare(b.slug));}
