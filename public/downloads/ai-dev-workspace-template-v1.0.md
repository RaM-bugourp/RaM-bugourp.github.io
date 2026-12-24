# AI 开发工作区冷启动模板 v1.0

> 通用整理模板，不绑定特定 Agent、模型供应商、编辑器或部署平台。仅记录启动所需的最小信息，不复制业务源码，不制造第二份事实源。未知内容保留 `UNKNOWN`；不沿用示例或默认值。本模板不授予任何权限，也不赋予工具额外能力。
>
> 可选接入深度：`MINIMAL`（仅本档案）／`ADAPTER`（本档案＋既有规范索引）／`NATIVE`（沿用已有成熟规范，本模板只补缺口）。

## 元信息

- 版本／生成日期：`<VERSION>` · `<YYYY-MM-DD>`
- 分享范围：受众 `<AUDIENCE>`；用途 `<PURPOSE>`；转发、公开或再利用限制 `<REUSE_RULE>`
- 工作区目标与使用场景：`<GOAL_AND_SCENARIO>`
- 范围／类别：`<WORKSPACE_CATEGORY>`；非目标：`<NON_GOALS>`

## 工具链概览

- 操作系统：`<OS_AND_MAJOR_VERSION>`
- 终端：`<TERMINAL_NAME_AND_VERSION>`
- 编辑器：`<EDITOR_NAME_AND_VERSION>`
- 主要语言／运行时：`<LANGUAGE_RUNTIME_AND_MAJOR_VERSION>`
- 构建／依赖工具：`<BUILD_TOOL_AND_MAJOR_VERSION>`
- 其他：`<OTHER_TOOL_AND_MAJOR_VERSION>`

只记录产品名和已确认的大版本；不知道就写 `UNKNOWN`，不写账号、配置或敏感参数。

## 项目／工作区地图

| 抽象区域 | 职责 | 脱敏相对位置 |
|---|---|---|
| `<ABSTRACT_AREA>` | `<RESPONSIBILITY>` | `<REDACTED_RELATIVE_REFERENCE>` |
| `<ABSTRACT_AREA>` | `<RESPONSIBILITY>` | `<REDACTED_RELATIVE_REFERENCE>` |

只写抽象的相对位置，不写真实绝对路径、个人目录、私有仓库名或客户名。

## 入口与事实源

| 用途 | 引用：脱敏相对位置或占位符 | 权威范围 | 最后核对 |
|---|---|---|---|
| 项目入口 | `<ENTRY_DOC_REF>` | `<SCOPE>` | `<YYYY-MM-DD>` |
| 协作与安全规则 | `<COLLAB_GUIDE_REF>` | `<SCOPE>` | `<YYYY-MM-DD>` |
| 任务／规划 | `<TASK_SOURCE_REF>` | `<SCOPE>` | `<YYYY-MM-DD>` |
| 决策／契约 | `<ADR_OR_CONTRACT_REF>` | `<SCOPE>` | `<YYYY-MM-DD>` |
| 测试／CI | `<TEST_AND_CI_REF>` | `<SCOPE>` | `<YYYY-MM-DD>` |

已有 README、协作指南、ADR、issue tracker、测试说明或 CI 继续作为各自领域的事实源。这里只记录引用与用途，不复制全文；缺失即 `UNKNOWN`。

## 常用工作流

- 开始任务：`<START_PROCEDURE>`
- 定位代码：`<LOCATE_CODE_PROCEDURE>`；没有已确认的地图时，先向用户确认具体文件或目录，不自行扫描。
- 启动命令：`<START_COMMAND_OR_REFERENCE>`
- 测试命令：`<TEST_COMMAND_OR_REFERENCE>`
- 构建命令：`<BUILD_COMMAND_OR_REFERENCE>`
- 静态检查命令：`<STATIC_CHECK_COMMAND_OR_REFERENCE>`
- 交接：`<HANDOFF_PROCEDURE>`
- 收尾：`<CLOSEOUT_PROCEDURE>`

未确认的命令写 `UNKNOWN`。含私有参数或秘密的命令必须省略，只保留安全引用或 `UNKNOWN`。

## AI 协作规则

- 默认职责与分工：`<DEFAULT_RESPONSIBILITIES>`
- 是否允许委派及委派范围：`<DELEGATION_POLICY>`
- 交接至少记录：`<HANDOFF_FIELDS>`（建议包含改动摘要、范围、未完成事项；验证环境和证据来源另列）
- 必须人工确认的动作：`<HUMAN_CONFIRMATION_TRIGGERS>`

## 安全与授权边界

- 用户当前的明确授权与运行环境约束优先；模板不能授权扫描、写入、外发、提交、发布或部署；“未拒绝”不等于同意。
- 只读查看规则：`<READ_APPROVAL_RULE>`。只查看用户明确指定并确认的必要说明文件；未获确认时不扫描磁盘或目录。
- 本地写入与运行命令规则：`<LOCAL_WRITE_AND_COMMAND_RULE>`
- 范围变化规则：`<SCOPE_CHANGE_RULE>`
- 联网／外部服务、提交／推送／发布／部署规则：`<EXTERNAL_ACTION_CONFIRMATION_RULE>`
- 不索取或输出密码、API key、token、私钥、cookie、恢复码、真实账号标识、客户或组织机密、私人对话或真实用户数据。
- 发现疑似敏感信息时停止引用，只报告“发现疑似敏感信息，已省略”，并建议用户在本地处理。
- 建议使用占位符：`<PROJECT_ROOT>`、`<PRIVATE_REPO>`、`<TOOL_NAME>`；分享时不替换成真实值。

## 验收与证据

- 证据来源：`USER-REPORTED`＝用户陈述；`FILE-OBSERVED`＝获准文件中所见；`COMMAND-VERIFIED`＝实际执行并观察到的结果；`UNKNOWN`＝证据不足。不得把陈述或模板默认值写成运行事实。
- `PASS`：对照已声明验收条件，有证据支持通过。
- `FAIL`：有证据显示未满足已声明验收条件。
- `BLOCKED`：存在具体且已说明的阻塞。
- `UNKNOWN`：信息或证据不足，无法判断。
- `NOT-RUN`／`NOT-VERIFIED`：本次未实际运行或未取得验证证据；不等于通过或失败。
- 将实现者自测、独立复核、浏览器／真机验证、部署验证和生产验证分开写；未做的层级标 `NOT-RUN`。
- 项目验收条件：`<ACCEPTANCE_CRITERIA_OR_UNKNOWN>`

## 记忆规则

- 可长期保留：`<ALLOWED_LONG_TERM_INFO>`；未获确认不写入。
- 项目专属事实只引用既有事实源，不复制或另造事实源。
- 更新触发条件：`<UPDATE_TRIGGERS>`；更新时标注日期。
- 过期时间或复核周期：`<EXPIRY_OR_REVIEW_DATE_OR_UNKNOWN>`。不确定或过期内容标 `UNKNOWN／待确认`。
- 禁止记录秘密、真实账号、主机用户名、个人目录、精确内网地址、私有或内部 URL、组织或客户机密、私人对话、真实用户数据，以及原始配置、终端历史或扫描结果。

## 冷启动步骤｜建议 5–10 分钟

1. 阅读已确认档案，确认任务、范围、受众与授权状态。
2. 如需文件，逐项确认只读范围；没有地图时不自行扫描。
3. 只查阅批准的事实源，引用而不复制；无来源的字段留 `UNKNOWN`。
4. 用已确认来源核对工具链与命令，不靠猜测；未获授权的命令不运行。
5. 提交计划，说明范围、步骤、文件与命令，等待确认。
6. 只在已确认方案内本地执行；范围变化、外部动作或提交发布前重新确认。
7. 交接改动摘要、范围、未完成项；验证层级与证据来源分开列，未运行项标 `NOT-RUN`。
8. 项目事实或工具变化时，按获准方式更新事实源和本档案，并标注日期。

## 已知缺口与待确认事项

- `<OPEN_QUESTIONS>`
- 其他未填写字段一律 `UNKNOWN`。

## 来源与状态

- 所有事实必须能归入 `USER-REPORTED`、`FILE-OBSERVED`、`COMMAND-VERIFIED` 或 `UNKNOWN`。
- `FILE-OBSERVED` 必须来自获准查看的文件；`COMMAND-VERIFIED` 必须来自实际执行并观察的结果；未实际验证就是 `NOT-RUN`。

## 分享前检查

- [ ] 密码、API key、token、私钥、cookie、恢复码已省略。
- [ ] 个人／组织标识、客户或公司机密、私人对话、真实用户数据已省略。
- [ ] 真实绝对路径、个人目录、内网地址、私有或内部 URL、私有仓库名已省略或替换为占位符。
- [ ] 工具名称、版本、命令和项目信息只保留已确认且必要的部分；新增后重新审查。
- [ ] 受众、用途、转发／公开限制已由本人确认。
- [ ] 第三方材料使用和再分发许可已核对；公开仓库不自动代表可以复制或再分发。

**本模板是工作习惯整理工具，不是安全认证、运行时证明或项目验收结果；模板本身不授予权限。**
