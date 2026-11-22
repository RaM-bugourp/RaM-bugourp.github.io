# RaM · 个人网站

中文个人首页、Markdown帖子、作品集、友链与关于页。视觉为纸色/炭黑/朱红的编辑手记，不含远端字体、跟踪、服务器或公开CMS。原AI出活工作室完整保留为次级分区。

正式地址：**https://ram-bugourp.github.io/**。源码提交到main后，由GitHub Actions自动测试、构建并部署；当前部署状态以仓库 **Actions → Build personal site** 的实际结果为准。提交成功不等于部署成功。

## 快速开始

Node22+；无需第三方npm依赖。Windows明确使用npm.cmd：

```powershell
npm.cmd ci --ignore-scripts
npm.cmd run build
npm.cmd test
npm.cmd run preview -- --port 4173
```

打开 http://127.0.0.1:4173/ 。真实静态产物在dist，预览无写入API，仅127.0.0.1，Ctrl+C关闭。Node原生test使用--test-isolation=none避免Windows受限环境子进程pipe，不跳断言。

发帖命令 `npm.cmd run new:post -- my-first-post "我的第一篇帖子"`，默认draft:true。完整GitHub网页新建/编辑/提交、最小frontmatter、Actions启用/结果/回退见 [PUBLISHING.md](PUBLISHING.md)。内容事实源content/posts；无Token网页后台或localStorage假发布。

## 路由与目录

- `/` 个人首页；`/posts/` 列表/搜索/标签；`/posts/<slug>/` 真实静态详情；`/works/`、`/friends/`、`/about/`；404、rss.xml、sitemap.xml、robots.txt。
- `/studio/` 原工作室；原`/services.html`、`/templates/*`、`/assets/*`仍可达。新个人页不加载旧app/catalog/core脚本。
- `site/` 新视觉/脚本；`tools/build.mjs` 构建；`tools/markdown.mjs`受限安全Markdown；`content/posts/*.md`文章。
- `public/legacy/` 旧38blob源，和`preservation/snapshot/`全SHA原字节；preservation/commit.json、tree.json、manifest.json核实远端750d265ce4a0c5cec4152e77f75aa9130193ccbb的38blob/12tree。
- 生成旧页仅3项最小适配：`studio/index.html`、`studio/services.html`、`services.html`，增加一次可见无JS返回个人站banner。personal-manifest.json记录精确banner，测试剥离恰好一次后Buffer SHA等于原件。不能声称这3生成页原字节，其余旧文件原SHA不变。
- root桥仅8旧业务hash和group白名单；无JS提供手动入口。详见PUBLISHING。旧首页QR仍指根个人站，原services QR仍去15项服务页，QQ不是收款码。

## 验证

`npm.cmd test` 9组，含38blob双源+三页精确剥离、25/15/10/6、路由/SEO、root/project、新增Markdown真构建/草稿不发布/动态数量/删除示例/空公开/改名回归、XSS与元数据负测、精确桥、dist净化预算。临时夹具只在.test-output，不进入content/dist。

```powershell
# 实际Edge/CDP，Python websockets 17+，需本机Edge
python tools/test_cdp.py
# 一般不受限环境也可跑Playwright版（当前沙箱driver命名管道被拒，保留失败）
npm.cmd run test:browser
```

CDP使用文件/DEVNULL子进程stdio和loopback TCP，不提权、不改沙箱/系统策略。矩阵root与/project/×320/390/1440，搜索标签空态/详情/作品/友链/工作室25SKU与services15/website10/QR/8旧hash/4group/三返回导航/无JS/键盘与reduced-motion，收集截图/pageerror/HTTP错误。浏览器/服务启动由测试自己关闭，独立evidence目录每次时间戳不覆盖历史。截图不是人工视觉签收；本地测试不证明线上Pages/真手机/扫码/生产容量。

`BASE_PATH=/project/`及`SITE_ORIGIN=https://ram-bugourp.github.io`配置根/项目前缀；静态文章直达不靠SPA回退，参见PUBLISHING。

## 事实与限制

作者只署名RaM，不编学历/职业/客户。两篇初始内容逐篇标明代理原创说明，不冒充个人经历。作品仅现有仓库可打开演示或真实运行截图库，明确非客户项目；友链无实际朋友即真实空态。外部原样例链接保留但可用性不作永久承诺。

自动发布入口是 `.github/workflows/pages.yml`：main 提交触发测试、静态构建与 Pages 部署。公开仓库仅保留运行所需源码与旧站快照，不包含本机验收证据或内部规划。构建成功不等于浏览器、真机或人工视觉验收；部署结果请查看对应 Actions 运行。
