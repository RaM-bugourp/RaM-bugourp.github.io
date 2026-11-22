import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const [slug,title]=process.argv.slice(2);
if(!slug||!title||!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)){console.error('Usage: npm run new:post -- my-post "文章标题"');process.exit(1);}
const date=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
const file=path.join(root,'content/posts',slug+'.md');
try{fs.writeFileSync(file,`---
title: ${JSON.stringify(title)}
date: ${JSON.stringify(date)}
summary: "请填写一句话摘要"
tags: ["随笔"]
draft: true
kind: "个人帖子"
---

从这里开始写。确认日期、内容与署名后，把 draft 改为 false。
`,{flag:'wx'});console.log('Created draft: content/posts/'+slug+'.md');}catch(e){console.error(e.code==='EEXIST'?'Post already exists; refusing overwrite':e.message);process.exit(1);}
