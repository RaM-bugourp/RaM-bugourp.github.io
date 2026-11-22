---
title: "一篇 Markdown，怎样变成一篇帖子"
date: "2026-11-21"
summary: "从新建文件到生成文章页，记下这个站点最小、可持续的更新方式。"
tags: ["写作", "站点", "示例"]
draft: false
kind: "使用说明 · 代理原创"
---
> 这是一篇随站提供的使用说明，不代表作者曾发表的个人经验。

# 内容是事实源

文章放在仓库的 `content/posts` 目录，一个文件就是一篇文章。文件名会成为地址，例如 `my-first-post.md` 对应 `posts/my-first-post/`。发布后尽量不要改文件名，以免旧链接失效。

# 先写草稿

在项目目录运行新建命令，得到默认隐藏的草稿：

```sh
npm run new:post -- my-first-post "第一篇帖子"
```

写好正文后，把头部的 `draft: true` 改成 `draft: false`，检查日期、摘要和标签。所有元数据值使用 JSON 写法：字符串加双引号，标签使用字符串数组。

# 预览，再提交

```sh
npm ci
npm run build
npm test
npm run preview
```

也可以直接在 GitHub 网页打开 Markdown 文件，点编辑并提交。仓库启用随项目提供的 Pages 工作流后，提交会触发构建和部署；没有启用之前，提交文件本身不代表网站已更新。

构建会生成真实的静态文章页、RSS 与站点地图。搜索和标签只在浏览器筛选已生成的内容，**没有服务器后台，也没有公开的写入入口**。

# 不想用终端也可以

在 GitHub 的 `content/posts` 目录选择 Add file → Create new file，复制一篇现有文章的头部与格式。详细操作、草稿开关、预览与回退说明见项目的 PUBLISHING 文档。
