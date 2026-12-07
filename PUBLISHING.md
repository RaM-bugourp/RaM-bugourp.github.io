# 更新帖子与发布

## 状态与事实源

内容事实源是仓库 `content/posts/*.md`，不是浏览器缓存。main 提交由 **Build personal site** 工作流自动测试、构建和部署到 `https://ram-bugourp.github.io/`；是否成功以对应 Actions 的 build/deploy 结果及正式页面为准，不以提交成功代替上线成功。没有公开管理后台，也不需要把 GitHub Token 放进网页。作者署名 RaM；已有两篇明确标为代理原创的建站示例，可改写、移除或设草稿。

## 方案 A：直接在 GitHub 网页发帖

1. 进入目标仓库 `RaM-bugourp/RaM-bugourp.github.io` 的 `content/posts` 目录。
2. 选择 **Add file → Create new file**，文件名如 `my-first-post.md`。只能小写英文字母、数字和连字符，不加空格；它将成为 `/posts/my-first-post/`，发布后尽量不改以免旧链接失效。
3. 复制以下完整最小格式。元数据冒号后的值是 **JSON**：字符串双引号、标签字符串数组、草稿布尔值不加引号。日期写真实编辑/发布日期，不编历史经历。

```markdown
---
title: "我的第一篇帖子"
date: "2026-11-21"
summary: "用一句话概括这篇文字。"
tags: ["随笔", "记录"]
draft: true
kind: "个人帖子"
---

# 小标题

从这里写正文。支持 **强调**、*斜体*、`行内代码` 和 [链接](https://example.com)。

- 列表第一项
- 列表第二项

> 引用文字。
```

4. 首次先保持 `draft: true`，点击 **Commit changes** 提交草稿；此时**不会进入网页、RSS、站点地图**。GitHub Markdown Preview只是源文预览，不等于站点构建预览。
5. 完成正文后，把 `draft: true` 改为 `draft: false`，核对标题、摘要、标签、日期与内容真实性，再提交。
6. 仓库按下面启用 Pages 工作流后，前往 **Actions → Build personal site → 最近一次运行**，确认 `build` 和 `deploy` 都成功，再打开正式网址并刷新。失败时旧部署不应被替换；先看日志修源文件。**提交成功不代表部署成功**。
7. 修改旧帖：编辑同一文件，提交后重复观察 Actions；撤下：设 `draft: true`，提交并等部署。误改可通过 GitHub 文件 History 找到前一版恢复，或本地 revert 指定提交；不要 force push 重写历史。

## 方案 B：本地编辑与预览

要求 Node.js 22+，Python 3.11+（仅预览/浏览器测试）。Windows PowerShell若策略阻止npm.ps1，使用npm.cmd，不修改执行策略。

```powershell
# 在独立项目目录执行，不要到父Git
npm.cmd ci --ignore-scripts
npm.cmd run new:post -- my-first-post "我的第一篇帖子"
# 编辑 content/posts/my-first-post.md；默认draft:true，作者确认后改false
npm.cmd run build
npm.cmd test
npm.cmd run preview -- --port 4173
```

打开 `http://127.0.0.1:4173/`。预览只绑定本机，Ctrl+C关闭，不是公网发布。`new:post` 不覆盖同名文件，日期按Asia/Shanghai生成，请作者自行核对。测试夹具在 `.test-output` 隔离，不写正式内容；测试从当前公开文章动态取得数量/元数据，不依赖两篇初始示例。可删除示例、发布新帖或保留全草稿；`python tools/verify_publish.py` 会在完整隔离副本实跑new:post→草稿隐藏→公开→构建/CI测试连续两次→删除示例/改名/撤稿闭环。

正文支持：段落、1–6级标题（正文整体下调一级以保页面唯一h1）、无序列表、引用、星号粗体/斜体、行内代码、围栏代码块、普通链接，以及 `![替代文字](相对路径)` 图片语法。图片建议放在 `public/post-images` 并使用相对路径引用；不支持任意HTML执行、iframe、插件、自动目录或表格语法，原始HTML一律转义。链接和图片只允许http/https/mailto或不含危险协议的相对地址。不是完整CommonMark；需要新语法先扩解析器和安全测试。草稿元数据同样严格校验。

## GitHub Pages 配置与维护

以下为本站持续发布契约；迁移到其他仓库时由仓库所有者检查这些设置。备份当前 HEAD，保留正常提交历史，不在无关父仓库操作。

1. 仓库包含package/lock、所需tools、site、content、public/legacy、preservation manifest/snapshot、tests、`.github/workflows/pages.yml`。**不得提交 `.git`、`dist`、本地测试输出、浏览器证据、内部规划、本机路径、凭据或node_modules**。旧远端根文件及历史保留；Pages实际仅部署构建后的dist，不把仓库根直接作为个人站产物。
2. GitHub仓库 **Settings → Pages → Build and deployment → Source → GitHub Actions**。不再选根目录Jekyll分支发布。
3. 核对默认分支main。工作流只在push main或人工workflow_dispatch后运行；使用官方Actions内置GITHUB_TOKEN，不要自建网页Token/API。部署environment为github-pages；如有保护审批按仓库规则办理。
4. 工作流 `npm ci --ignore-scripts → npm test → npm run build` 生成dist，上传Pages artifact并deploy。工作流文件存在不证明已启用、已运行或分支保护有效；以实际运行结果为准。内置GITHUB_TOKEN和OIDC承担部署，不需添加Secrets；不要为发帖修改域名、付费或分支保护配置。
5. 正式用户站地址是 `https://ram-bugourp.github.io/`，默认BASE_PATH=/。Actions部署后必须实际检查首页、文章直达、原services/templates/QR及SHA，不用本地PASS冒充线上。

## Project前缀 / 自定义域名

另一个项目路径部署示例（本轮已在本地 `/project/` 目标验证，不表示真实发布）：

```powershell
$env:BASE_PATH='/project/'
$env:SITE_ORIGIN='https://ram-bugourp.github.io'
npm.cmd run build
python tools/preview.py --prefix /project/ --port 4174
# 完成后删除本次进程的环境变量
Remove-Item Env:BASE_PATH,Env:SITE_ORIGIN
```

个人站链接、静态资源、canonical、RSS、sitemap与404都用BASE_PATH。旧页面内部相对链接保留，因此在前缀内工作；**旧QR和旧页面中的正式绝对外链仍指原用户站，不会变成/project/**，这是保全策略而非重写二维码。域名迁移需另行确认并更新QR/绝对旧链接、DNS/CNAME和回归，不能只改SITE_ORIGIN声称全站迁移。GitHub Pages不存在路由使用真实404，不依赖SPA回退。

## 旧内容兼容与二维码语义

- 新根为个人首页；原工作室入口 `/studio/`。`services.html`、所有templates/assets/QR/许可继续原路径存在；studio完整副本解决旧页相对路径。
- 原38blob在preservation/snapshot与public/legacy逐SHA原字节保留。仅生成的 `studio/index.html`、`studio/services.html`、`services.html` 精确增加一次可见返回导航；剥离manifest记录的精确banner后逐字节SHA等于原件。没有iframe/全局导航劫持。
- root或index.html旧hash `catalog/contact/brief/share/samples/showcases/process/transparency` 自动去studio同hash；`group`首个参数值精确匹配`website/technical/creative/templates`时保留原query/hash进入studio。未知group且非旧hash不跳。`#main/#top`等个人hash不被拦截；studio不载桥接脚本，不循环。
- 无JavaScript不承诺自动跳转，个人首页始终有工作室入口与noscript说明。三处返回导航无需JS。
- **旧首页分享码仍精确指向用户站根，现将打开个人首页**，不是“扫码即到工作室”。旧分区原标签保留作历史内容，新入口和本文明确说明变化。原services码仍到`/services.html`的15项非网站服务；QQ联系码仍为联系方式、**不是收款码**，原图不重编码。

## 验证边界

`npm test`是静态和隔离Markdown发布闭环，不等于浏览器。`npm run test:browser`需Python playwright及本机Edge，根/project×320/390/1440真实本地HTTP验证。它不证明生产已部署、真人手机扫码、人工审美或外部样例永久可用。发布后需另做真实HTTPS验收。
