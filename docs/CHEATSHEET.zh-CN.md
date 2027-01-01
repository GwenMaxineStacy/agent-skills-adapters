# 96 个 Agent Skills 中文使用速查表

> 本文件由 `scripts/build.py` 从 `upstream/*.json` 与 `locales/zh-CN/*.json` 自动生成，请勿手工编辑。

## 按使用场景分类

### 需求表达（4）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `reframe` | 专业术语转换 | 找出准确的专业概念和相邻领域的成熟解法 | 知道自己要做什么但说不清专业名词，想借用成熟理论和术语 | 使用 reframe 技能把我对离线任务冲突合并的描述转换成专业术语并重写需求。 | Lauren Tan (poteto) | B 类（纯通用，仅增加中文显示元数据） |
| `sharpen` | 提示词优化 | 把普通需求深化成专业、可验证的任务指令 | 任务描述还太笼统，想提升任务深度和验收标准而不是盲目扩范围 | 使用 sharpen 技能优化我这个需求：给接口加限流并做压测。 | Lauren Tan (poteto) | B 类（纯通用，仅增加中文显示元数据） |
| `to-spec` | 对话转产品规约 | 直接将已讨论清楚的对话内容综合整理成正式规约并发布到工单系统 | 已经通过追问聊透了方案，直接落盘成无废话的正式 Spec 文档 | 使用 to-spec 技能把我们刚才敲定的离线同步方案整理成正式规约。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `wait-what` | 重讲清晰版本 | 打断刚才没讲明白的回复，换更直白清晰的方式重新表达 | 觉得 Agent 上一条回复绕口、跳步或没说到点子上时 | 使用 wait-what 技能，你刚才关于并发锁的解释太绕了，换个直白方式重新讲一遍。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### 需求澄清（5）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `grill-me` | 深度追问拷打 | 通过持续追问打磨方案或设计，直到每个关键分支都明确落定 | 方案刚有雏形、存在隐含假设，想被逐项拷问补齐漏洞时 | 使用 grill-me 技能拷打我这套多租户权限隔离设计方案。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `grilling` | 决策压力访谈 | 沿决策树逐项追问并主动查证代码事实，逼出清晰可执行的设计 | 需要高强度压力测试一个想法、技术选型或架构决策时 | 使用 grilling 技能压力测试我们把配置中心迁移到本地文件的决定。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `in-your-own-words` | 目标复述对齐 | 让 Agent 用自己的话复述你的目标与待解问题 | 复杂任务开工前，快速确认 Agent 没有理解偏题 | 使用 in-your-own-words 技能先复述你对我刚才需求的完整理解。 | Lauren Tan (poteto) | B 类（纯通用，仅增加中文显示元数据） |
| `loop-me` | 工作流规约访谈 | 通过追问把个人或团队的重复工作回路整理成清晰可落地的工作流规约 | 想梳理日常高频重复流程并将其自动化或规范化时 | 使用 loop-me 技能帮我梳理每周发版与变更日志整理的自动化工作流。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `to-questionnaire` | 决策问卷生成 | 把当前无法单方面敲定的关键问题整理成结构化问卷发给干系人填写 | 需要向不在场的产品、客户或队友异步收集明确决策答案时 | 使用 to-questionnaire 技能把这几个计费策略待定项整理成一份给产品经理的问卷。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### 项目理解（3）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `how` | 实现原理分析 | 调查功能的运行机制、架构分层和调用链 | 改代码前搞清某功能怎么跑、该放哪一层或归哪个模块负责 | 使用 how 技能分析当前项目中认证中间件的完整执行流程和分层边界。 | Lauren Tan (poteto) | C 类（已将 Cursor Task 适配为通用独立只读子代理） |
| `research` | 一手资料调研 | 基于高可信度官方文档与源码开展深度调研并输出 Markdown 结论 | 需要核实 API 行为、技术方案细节或把阅读查证工作沉淀成文档时 | 使用 research 技能调研 SQLite WAL 模式在 Windows 多进程下的锁行为并写报告。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `why` | 历史设计溯源 | 从提交和 PR 记录中查明代码当初为什么这样设计 | 遇到反直觉逻辑、历史阈值或回归问题，想知道当年决策依据 | 使用 why 技能查明缓存失效阈值为什么设成 300 秒，给出提交记录依据。 | Lauren Tan (poteto) | B 类（纯通用，仅增加中文显示元数据） |

### 架构设计（20）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `architect` | 架构边界设计 | 设计模块边界、接口与数据流 | 设计模块边界、接口与数据流 | 请用 architect 检查当前任务中涉及的架构边界设计。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `codebase-design` | 深模块架构设计 | 用深模块、接缝与接口词汇设计高内聚、易测试的模块结构 | 设计新模块接口、评估解耦接缝或消除浅层透传封装时 | 使用 codebase-design 技能评估通知模块的接口深度并给出更合理的接缝设计。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `improve-codebase-architecture` | 架构深化体检 | 扫描代码库寻找模块深化重构机会，输出可视化 HTML 报告并逐项探讨 | 代码库变臃肿、抽象过碎，想系统性找出最值得合并深化的重构点 | 使用 improve-codebase-architecture 技能扫描 src/ 目录并生成架构深化建议报告。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `principle-boundary-discipline` | 原则：严守系统边界 | 在系统边界集中校验与错误处理，内部信任类型并保持纯函数 | 编写校验、错误处理或框架适配层时 | 请用 principle-boundary-discipline 梳理入口校验与核心纯逻辑的边界。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-exhaust-the-design-space` | 原则：探索设计空间 | 无先例时先做 2-3 个竞品原型并排对比，再敲定方案 | 面对代码库中无先例的新交互或架构决策时 | 请用 principle-exhaust-the-design-space 产出 2 到 3 个对比原型再做决定。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-foundational-thinking` | 原则：先定底层结构 | 写逻辑前先定核心类型、数据结构与并发共享关系 | 开始写业务逻辑前，设计核心类型、数据结构或并发模型时 | 请用 principle-foundational-thinking 先确定核心数据结构再展开实现。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-laziness-protocol` | 原则：极简改动原则 | 优先删减与最小改动，克制新增抽象层与多余封装 | 重构、评估 diff 规模，或想增加抽象层和封装时 | 请用 principle-laziness-protocol 审视当前改动，去掉不必要的抽象与冗余代码。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-make-operations-idempotent` | 原则：操作幂等 | 确保命令或流程中断重试多次后，最终结果始终一致 | 设计可能遭遇中断、重启或重试的命令、生命周期或处理循环时 | 请用 principle-make-operations-idempotent 确保该部署脚本重复执行结果一致。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-migrate-callers-then-delete-legacy-apis` | 原则：迁移后即删旧接口 | 引入新内部接口时同批迁移调用方并删除旧接口，不留兼容层 | 引入新的内部 API 且旧调用方仍存在时 | 请用 principle-migrate-callers-then-delete-legacy-apis 同批迁移调用方并移除旧接口。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-model-the-domain` | 原则：领域建模 | 用显式领域模型替代分散的条件分支和跨文件隐式结构假设 | 编写有状态逻辑、分支繁杂或跨文件重复假设数据结构时 | 请用 principle-model-the-domain 提炼显式领域模型替换分散分支。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-outcome-oriented-execution` | 原则：面向终态执行 | 按阶段重写或迁移时直奔目标架构，不写一次性过渡兼容层 | 进行有明确阶段边界的重写与架构迁移时 | 请用 principle-outcome-oriented-execution 直接收敛到目标架构，避免过渡兼容代码。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-redesign-from-first-principles` | 原则：从第一性原理重新设计 | 将新需求融入既有设计时，按从零设计重新构思而非打补丁 | 将新需求整合到现有设计中时 | 请用 principle-redesign-from-first-principles 按第一性原理重新设计该模块，而非硬打补丁。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-separate-before-serializing-shared-state` | 原则：先隔离再串行共享状态 | 多方并发写同一状态时先拆开隔离，非共享不可再排队串行 | 多个并发执行体可能写入同一文件、分支、键或状态对象时 | 请用 principle-separate-before-serializing-shared-state 先拆分共享写入再考虑串行化。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-subtract-before-you-add` | 原则：先减后增 | 新增、重构或重写前先清理死代码与冗余校验，再基于精简底座构建 | 安排功能新增、重构或重写顺序时 | 请用 principle-subtract-before-you-add 先删除死代码与冗余逻辑，再实现新需求。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-type-system-discipline` | 原则：类型系统约束 | 用类型系统把非法状态挡在编译期，在入口校验外部数据并覆盖全部分支 | 在静态类型语言中设计类型、函数签名或边界解析时 | 请用 principle-type-system-discipline 收紧类型定义，让非法状态在编译期被拦截。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `prototype` | 一次性原型验证 | 快速构建可抛弃的最小原型，直接验证状态模型、逻辑或 UI 交互手感 | 靠空想拿不准状态流转或界面交互是否顺手，需要最快跑出实验样本 | 使用 prototype 技能做一个极简交互原型，验证多选筛选器的状态重置逻辑。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `setup-ts-deep-modules` | TS 深模块约束 | 限制 TypeScript 模块只能走入口文件导出，隐藏内部实现 | 想用自动化规则防止 TS monorepo 跨包私自导入内部实现文件时 | 使用 setup-ts-deep-modules 技能为当前 TS 仓库配置 dependency-cruiser 模块边界检查。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `software-factory` | 软件工厂架构 | 用统一词汇设计自动处理工单、PR 与定时运行的 Agent 软件工厂 | 规划由工单、代码托管、执行器与审查刹车组成的自动化研发流水线时 | 使用 software-factory 技能帮我设计一套基于 GitHub Issues 和定时巡检的自动化维护工厂。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `statechart` | 状态机验证 | 校验状态机模型（TLA+/Lean 4）并画出 Mermaid 状态图 | 设计并发协议、复杂状态流转或形式化证明，想穷举最短缺陷路径 | 使用 statechart 技能为订单状态机编写 TLA+ 规约并用 TLC 检查是否存在死锁或非法跳转。 | Lauren Tan (poteto) | B 类（上游原生支持 Windows Node 22.18+，排除 scripts/test/ 后发布 56 个运行时与配置项并经 TLA+/Lean 实测） |
| `wayfinder` | 大型项目探路图 | 将超出单次会话容量的大型工程拆成共享决策工单地图，逐个攻克不确定性 | 面对跨多轮会话、未知项众多的超大型项目，需要先探路再全面开工 | 使用 wayfinder 技能为整套插件架构升级建立决策探路地图。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### 领域建模（2）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `domain-modeling` | 领域建模与术语 | 梳理代码库领域概念，编写或维护 GLOSSARY.md 与架构决策 ADR | 统一团队与 Agent 的业务术语，或沉淀重要架构决策记录 | 使用 domain-modeling 技能为计费子系统梳理核心概念并生成 GLOSSARY.md。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `grill-with-docs` | 追问并沉淀文档 | 在深度追问打磨方案的同时，同步产出 ADR 和领域术语表 | 既要澄清关键设计决策，又想把定下来的术语和理由直接落盘成文档 | 使用 grill-with-docs 技能拷打同步引擎方案，并同步生成 ADR 与术语表。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### 功能开发（4）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `implement` | 按工单实现功能 | 依据既有规约或工单一步步落地代码实现并完成验证 | 已经拿到清晰的 Spec 或 Ticket，准备直接进入编码交付阶段 | 使用 implement 技能按 #42 工单的要求实现 Webhook 重试队列。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `implement-spec` | 按规约全量落地 | 将 to-spec 和 to-tickets 产出的规约与工单按依赖顺序实现为代码 | 完成了规约编写与工单拆分，需要按阻塞依赖逐个切片交付代码 | 使用 implement-spec 技能按当前规约和工单列表推进整个功能模块开发。 | Matt Pocock | C 类（按任务依赖和工作树权限分派） |
| `migrate-to-shoehorn` | 测试断言迁移 | 将 TypeScript 测试文件中的 as 类型断言迁移到 shoehorn 类型安全工具 | TS 项目测试里充斥大量 `as any`/`as Foo` 构造部分测试数据时 | 使用 migrate-to-shoehorn 技能把 tests/user.test.ts 中的 as 断言迁移为 fromPartial。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `to-tickets` | 规约拆解工单 | 把方案拆成带前后依赖、每张都能独立跑通的工单 | 要把大规约拆成可独立交付、依赖清晰的开发任务单时 | 使用 to-tickets 技能把刚才的规约拆解成带前置依赖顺序的开发工单。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### Bug 调查（1）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `diagnosing-bugs` | 疑难缺陷定位 | 先构建快速稳定复现回路，再提出可证伪假设并定位根因 | 遇到难复现 Bug、偶发故障或性能退化，避免盲猜代码直接排障 | 使用 diagnosing-bugs 技能排查导出大文件时偶发 OOM 的根因。 | Matt Pocock | C 类（跨平台可用，已补充 Windows PowerShell HITL 脚本） |

### 测试驱动开发（1）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `tdd` | 测试驱动开发 | 严格遵循红-绿-重构循环，先写失败的行为测试再编写最小实现 | 开发新功能或修复 Bug，需要用测试锁定外部行为而非耦合内部实现 | 使用 tdd 技能按红-绿-重构节奏实现配置文件的版本迁移解析器。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### 代码审查（4）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `blast-radius` | 修改影响分析 | 排查本次改动在修改范围之外可能连带破坏的功能，并实测验证 | 审查看似很小但心里没底的改动，担心破坏下游隐式契约 | 使用 blast-radius 技能检查这次序列化字段变更的影响面，并跑代码证明安全前提。 | Lauren Tan (poteto) | C 类（已将范围外 unslop 改为可选依赖） |
| `code-review` | 双维度代码审查 | 并行从代码规范和需求规约两个维度审查变更差异 | 提交 PR 或合并分支前，检查改动是否符合仓库标准与原始需求 | 使用 code-review 技能审查当前分支相对 main 的全部改动。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `interrogate` | 对抗式审查 | 多路审查尝试击穿改动或设计，只保留实测复现的缺陷 | 核心改动合入前做高强度挑刺，排除纸上谈兵的空泛意见 | 使用 interrogate 技能对当前分支的并发队列改动做对抗式审查，只汇报可复现问题。 | Lauren Tan (poteto) | C 类（已适配跨 Agent 独立对抗审查子代理） |
| `pr` | PR 说明撰写 | 提炼变更动机、核心改动与验证结果，写出清晰好审的 Pull Request 正文 | 准备提交 PR，希望审阅者一眼看懂背景、改动范围与测试证据 | 使用 pr 技能根据当前分支 diff 和提交记录撰写一份清晰的 PR 说明。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### 多 Agent 协作（8）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `arena` | 多方案竞争 | 让多个独立候选并行解决同一问题并择优整合 | 高价值架构或关键实现怕一次锁定错误方向，需要多方案对比嫁接 | 使用 arena 技能让多个独立候选分别设计插件隔离方案，评判后整合最优版。 | Lauren Tan (poteto) | C 类（已适配跨 Agent 并行候选、模型路由与跨平台临时目录） |
| `claude-handoff` | Claude 后台交接 | 将当前会话整理为摘要并直接拉起 Claude Code 后台会话接力 | 仅限 Claude Code 环境，需要把当前上下文直接交给后台新会话继续执行 | 使用 claude-handoff 技能把当前排查进度交接给后台新会话继续修复。 | Matt Pocock | D 类（Claude Code 专属后台交接，跨平台请用 handoff） |
| `ea` | 全权执行助理 | 把复杂任务直接交办出去，由子代理分工推进并持续沉淀 Wiki 记忆 | 希望少管上下文细节、持续委托推进多阶段长期事务时 | 使用 ea 技能接手这个季度依赖升级计划，拆解推进并把进展记入项目 Wiki。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `handoff` | 会话交接摘要 | 将当前对话浓缩成高信噪比交接文档，方便下一个 Agent 无缝接手 | 上下文快满了或准备换新会话继续干活，需要干净交接进度与关键文件 | 使用 handoff 技能把当前的重构进度整理成给下一个会话的交接文档。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `poteto-mode` | Poteto 工程模式 | 以简洁直接、刻意分工、实测验证为核心的端到端工程工作流 | 需要完整工程规范、多阶段 playbook 与严格验证交付的中大型任务 | 使用 poteto-mode 技能按 bug-fix 剧本定位并修复支付回调重复入账问题。 | Lauren Tan (poteto) | C 类（已递归适配主文件与 20 个配套文件（worker/playbooks）的跨 Agent 调度与权限边界） |
| `review-work-trail` | 验收日志与跨模盲审 | 主代理核验干活方证据日志并发起跨厂商盲审把关 | 主代理在收单交付前核验决策日志、验证证据指针并发起跨厂商盲审 | 请用 review-work-trail 核验当前任务的 decisions.tsv 并完成跨厂商盲审。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `show-me-your-work` | 记录决策与验收证据 | 干活方记录决策日志、实测步骤和可复核证据指针 | 干活方在执行修复、用户流程和交付任务时记录可复核的决策日志与实测证据 | 请用 show-me-your-work 记录当前任务的决策日志和实测证据。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `swarm` | 并行任务协作 | 按任务依赖和模型适配度派单、交叉复核并汇总遗漏 | 按任务依赖和模型适配度派单、交叉复核并汇总遗漏 | 请用 swarm 检查当前任务中涉及的并行任务协作。 | Lauren Tan (poteto) | C 类（Alma Lead 线程或原生 Codex 子代理） |

### 性能优化（1）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `benchmark-checklist` | 性能测试审查 | 核查性能测试的瓶颈、调优、误差与真实执行，防假加速 | 准备汇报加速比、对比库性能或排查性能回归数据时 | 使用 benchmark-checklist 技能审查这份导出速度提升 30% 的压测报告是否可信。 | Lauren Tan (poteto) | C 类（已补充 Windows 性能监控与剖析等效命令） |

### 自动化验收（2）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `create-verification-skill` | 生成验收技能 | 为当前项目生成可真实启动、驱动并取证的专属验收技能 | 项目缺少模拟真实用户端到端操作的自动化验证方式时 | 使用 create-verification-skill 技能为当前 Web 应用创建一套可实跑取证的验收技能。 | Lauren Tan (poteto) | C 类（已解耦 .cursor/skills 硬编码路径） |
| `maintain-verification-skill` | 维护验收技能 | 对照源码和实跑逐项巡检并修正过时的项目验收技能与功能地图 | 业务迭代后定期巡检已有验收技能，防止功能地图和脚本腐烂 | 使用 maintain-verification-skill 技能巡检当前项目的验收技能并修复过时项。 | Lauren Tan (poteto) | C 类（已解耦 .cursor/skills 发现路径） |

### 文档编写（7）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `perfect-docs` | 专业文档体系 | 按快速开始、学习、指南与参考四层结构编写或审计开源库文档站 | 规划、重构或审查技术库文档站，确保代码示例与源码导出一致 | 使用 perfect-docs 技能审计 docs/ 目录结构并指出缺失的 API 参考与断链。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `technical-writing` | 技术写作 | 为技术读者组织说明、变更与示例 | 为技术读者组织说明、变更与示例 | 请用 technical-writing 检查当前任务中涉及的技术写作。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `unslop` | 清理套话 | 删去模板化语句并保留事实和限定条件 | 删去模板化语句并保留事实和限定条件 | 请用 unslop 检查当前任务中涉及的清理套话。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `writing-beats` | 写作节拍编排 | 将零散素材编排成递进式写作节拍，确保每个概念在被引用前已铺垫清楚 | 素材攒够了但不知怎么组织叙事顺序与逻辑递进时 | 使用 writing-beats 技能把我这些技术笔记编排成一篇架构演进文章的节拍大纲。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `writing-for-agents` | Agent 文档编写指南 | 编写与维护高质量 SKILL.md、AGENTS.md 和 CLAUDE.md 的核心工程原则 | 新建或重构任何给 Agent 读的技能文件、全局规则或提示词文档时 | 使用 writing-for-agents 技能审查并精简这个仓库的 AGENTS.md。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `writing-fragments` | 写作素材挖掘 | 发散探索并挖掘原始观点、案例与核心关键词，暂不急于定结构 | 动笔前处于灵感探索期，想把脑子里的碎片想法充分挖出来 | 使用 writing-fragments 技能帮我围绕多 Agent 协作踩坑挖掘原始写作素材。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `writing-shape` | 逐段打磨成文 | 将零散素材或节拍大纲逐段雕琢成结构紧凑、流畅可读的成品文章 | 素材和逻辑顺序已确定，准备一段一段打磨成可发布的文章 | 使用 writing-shape 技能根据这份节拍大纲逐段写成最终技术博客。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### 项目维护（6）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `figure-it-out` | 自主调查 | 调查可自行核实的技术阻塞 | 调查可自行核实的技术阻塞 | 请用 figure-it-out 检查当前任务中涉及的自主调查。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `git-guardrails-claude-code` | Git 危险操作护栏 | 给 Claude Code 加安全拦截，防止误执行强推、硬重置等危险 Git 命令 | 仅限 Claude Code 环境，需要强制拦截 git push/reset --hard 等破坏性命令 | 使用 git-guardrails-claude-code 技能为当前项目安装危险 Git 命令拦截钩子。 | Matt Pocock | D 类（Claude Code 专属 PreToolUse Hook，保留平台专属定位） |
| `scaffold-exercises` | 课程练习脚手架 | 按规范生成包含题目、解答与讲解目录的课程练习结构并校验 Lint | 开发技术教程或课程仓库，需要批量生成标准格式的练习目录 | 使用 scaffold-exercises 技能为第 3 章异步模式生成 4 个练习目录脚手架。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `setup-matt-pocock-skills` | 工程技能初始化 | 为当前仓库配置工单跟踪器、分诊标签体系和领域文档布局 | 首次在某个仓库启用 Matt 工程技能套件前做一次性基础配置 | 使用 setup-matt-pocock-skills 技能为当前仓库初始化本地工单和领域文档配置。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `triage` | Issue 与 PR 分诊 | 按状态机对外部 Issue 和 PR 进行分类、复现核实并产出可直接交付 Agent 的任务简报 | 集中清理仓库积压的 Bug 报告、功能请求和外部贡献 PR 时 | 使用 triage 技能分诊仓库中最新 10 个未标记的 Issue 并给出处理简报。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `wizard` | 人工操作向导脚本 | 生成交互式 Bash 向导脚本，一步步引导人工完成密钥配置、后台点击等必手动作业 | 涉及云平台控制台点击、密钥录入、一次性迁移等只能由人执行的繁琐步骤 | 使用 wizard 技能生成一个交互式脚本，引导我完成 Cloudflare 与 GitHub Secrets 配置。 | Matt Pocock | C 类（Bash 向导生成，Windows 需 Git Bash/WSL） |

### 经验总结（3）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `correct` | 重复错误防范 | 把反复踩坑的错误升级为架构、类型、Lint 或测试防线 | 发现 Agent 或团队在仓库里反复犯同一类错误时 | 使用 correct 技能分析最近 20 个提交里重复出现的错误，并设计更高层级的防错校验。 | Lauren Tan (poteto) | C 类（已明确尊重宿主 Git 提交与全局规则修改授权） |
| `retro` | 开发会话复盘 | 复盘本次编码会话中的卡点、导航成本与规范缺口，沉淀改进项 | 完成一次复杂任务或排障后，总结如何让下一次 Agent 协作更顺畅 | 使用 retro 技能复盘刚才这次排查过程，看看有哪些约定值得补进项目规范。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |
| `teach` | 工作区互动教学 | 在当前工作区内按学习记录、任务关卡和参考资料体系化带练新技能 | 想通过动手任务系统学习一门新技术、语言或架构概念时 | 使用 teach 技能在这个工作区带我从零动手掌握 Rust 异步运行时原理。 | Matt Pocock | B 类（跨平台可用，仅更新中文显示元数据） |

### 规划协作（1）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `ask-matt-and-poteto` | Matt 与 Poteto 技能导航 | 根据当前场景从 Matt 与 Poteto 全部技能和原则中推荐最佳工作流 | 不确定当前任务该用 Matt 还是 Poteto 的哪个技能、剧本或原则时 | 请用 ask-matt-and-poteto 推荐最适合当前任务的技能组合。 | Matt Pocock | C 类（按可用技能选择工作流） |

### 工具配置（1）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `automate-me` | 提炼个人工作流 | 将个人偏好与工作习惯提炼为专属工作流技能 | 想把自己的偏好、风格或重复工作法沉淀成专属技能时 | 请用 automate-me 把我的工作习惯整理成专属模式技能。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |

### 沟通表达（3）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `bro` | 大白话重述 | 用通俗大白话重述上一条回复，去掉专业术语 | 上一条回复过于专业晦涩，想换通俗口语重讲时 | 请用 bro 把刚才的结论用大白话再讲一遍。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `ketchup` | 进展速览 | 用简明文字与小图快速同步上次发言以来的所有变化 | 离开一段时间后想快速了解会话进展与待办事项时 | 请用 ketchup 汇总我上次发言以来的全部改动和待决定事项。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `ketchup-video` | 进展短视频 | 生成带字幕的简短幻灯片视频同步近期进展与待办 | 希望以带字幕的短视频形式快速回顾近期进展时 | 请用 ketchup-video 把刚才的改动进展做成带字幕的简短视频。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |

### 排障验证（7）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `create-formal-verification-skill` | 生成形式验证技能 | 为高风险核心代码生成项目级形式化验证技能 | 为测试难覆盖、出错代价极高的核心逻辑建立形式化验证时 | 请用 create-formal-verification-skill 为状态机核心生成形式化验证技能。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `maintain-formal-verification-skill` | 维护形式验证技能 | 代码变更后同步更新项目形式化验证，保持模型与代码一致 | 核心代码改动后需要同步校准既有形式化验证模型时 | 请用 maintain-formal-verification-skill 核对近期提交并更新形式化验证。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-attack-the-premise` | 原则：质疑前提 | 同一前提下的多次修复均失败时，先写明并直接验证该前提 | 基于同一前提的两次及以上修复都在同一检查点失败时 | 请用 principle-attack-the-premise 写明当前修复依赖的共同前提并直接验证。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-explain-the-number` | 原则：深究指标含义 | 采信性能或评测数据前，先查清瓶颈并排除测错对象 | 测量、采信或汇报加速比、回归、吞吐、延迟或评测结果前 | 请用 principle-explain-the-number 核查这组性能数据的真实瓶颈与测量口径。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-fix-root-causes` | 原则：修复根因 | 顺着症状追查系统最初出错的位置并根治，不靠防御判断掩盖 | 排查缺陷并准备修复异常状态时 | 请用 principle-fix-root-causes 追查该报错的最初成因并在源头修复。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-prove-it-works` | 原则：实证验证 | 宣称完成前对照真实产物运行并核对结果，不靠编译通过或自述 | 任务收尾、准备宣告完成之前 | 请用 principle-prove-it-works 实跑功能并核对实际输出与差异后再宣告完成。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-test-behavior-not-implementation` | 原则：测试行为而非实现 | 断言调用方可见行为，确保重构内部实现时测试不误报 | 编写、修改或维护测试用例时 | 请用 principle-test-behavior-not-implementation 改写测试，只断言外部可观察行为。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |

### 产品体验（2）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `make-bot-ui` | 机器人界面设计 | 设计对话机器人或 Agent 交互界面与状态反馈体验 | 设计或优化 Bot、Chat UI 或 Agent 交互界面时 | 请用 make-bot-ui 设计这个协作机器人的交互界面与状态提示。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-experience-first` | 原则：体验优先 | 权衡产品与 UX 时优先用户感受，宁可少而精也不要多而糙 | 出现产品体验、交互质量或功能范围取舍时 | 请用 principle-experience-first 评估当前功能范围与交互打磨优先级。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |

### 代码质量（3）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `no-comments` | 清理冗余注释 | 审查并清理多余代码注释，将必要约束转为代码或检查 | 代码里充斥废话注释、需要精简并将约束结构化时 | 请用 no-comments 清理当前改动中的多余注释并保留必要约束。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-minimize-reader-load` | 原则：降低阅读负担 | 减少调用层级与隐藏状态，合并单调用方封装并缩小可变作用域 | 审查或整理难以追踪调用链和状态变化的代码时 | 请用 principle-minimize-reader-load 精简嵌套封装并缩小可变状态范围。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `typescript-best-practices` | TypeScript 最佳实践 | 读写 .ts/.tsx 代码时应用的 TypeScript 类型与工程最佳实践 | 阅读、编写或重构任何 TypeScript（.ts/.tsx）代码时 | 请用 typescript-best-practices 审查这段 TypeScript 代码的类型设计。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |

### 工程效率（5）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `no-prose` | 精简代理规范文本 | 把冗长的 Agent 文字规范改成代码、类型、Lint 或测试等硬约束 | 代理指令或规范文档过长，需要把规则下沉为自动化检查时 | 请用 no-prose 审计这份规范文档，把可校验规则改为 Lint 或测试。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-build-the-lever` | 原则：打造杠杆工具 | 用脚本、生成器或技能替代手工操作，让工具本身可复现可复查 | 面对非琐碎的修改、迁移、分析或检查工作时 | 请用 principle-build-the-lever 编写可复跑的脚本或检查工具替代手工操作。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-encode-lessons-in-structure` | 原则：用结构固化经验 | 将重复提醒转为 lint、元数据标记、运行时检查或脚本 | 发现自己第二次写相同提示，或同一纠偏反复出现时 | 请用 principle-encode-lessons-in-structure 把这条反复出错的规范固化为自动检查。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-sequence-verifiable-units` | 原则：按可验证单元推进 | 把多步工作拆成可独立验证的小单元，步步核验并有序交付 | 执行批量修改、迁移或组织提交与 PR 顺序时 | 请用 principle-sequence-verifiable-units 将本次迁移拆分为可逐个验证的小步骤。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `reflect` | 沉淀会话经验 | 从当前会话提炼可复用经验并直接更新到对应技能 | 想把本轮会话踩过的坑或有效做法直接写回既有技能时 | 请用 reflect 提炼本次排查经验并更新对应技能。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |

### 协作效率（3）

| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |
|---|---|---|---|---|---|---|
| `principle-guard-the-context-window` | 原则：保护上下文窗口 | 将大输出、长文件和批量读取交给子代理，主线程只留摘要 | 上下文即将膨胀，出现大输出、长文件或反复读取时 | 请用 principle-guard-the-context-window 将批量检索交给子代理并只保留摘要。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `principle-never-block-on-the-human` | 原则：可逆工作自主推进 | 面对可逆且低风险的工作直接推进，不因琐碎确认阻塞流程 | 对可逆操作犹豫是否要停下来向人确认时 | 请用 principle-never-block-on-the-human 自主推进当前可逆改动并汇报结果。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |
| `recall` | 恢复工作上下文 | 从聊天记录、现场状态和共享记录中重建近期工作上下文 | 切换会话或长时间中断后需要快速找回近期上下文时 | 请用 recall 重建我最近在这个项目上的工作上下文。 | Lauren Tan (poteto) | C 类（按宿主授权与角色执行） |

## 容易混淆的技能对比

- **how vs why**：`how` 查“现在代码怎么运行、归哪一层管”；`why` 查 Git 提交与 PR 记录里的“当初为什么这么设计”。
- **sharpen vs reframe**：`sharpen` 在现有需求上提高深度与可验证标准；`reframe` 帮你把模糊描述翻译成准确的专业术语并借用相邻领域成熟解法。
- **arena vs interrogate**：`arena` 让多个独立候选并行产出实现/方案再择优嫁接；`interrogate` 让多个对抗审查者专门找茬并只保留实测复现的缺陷，不做修复。
- **blast-radius vs code-review**：`blast-radius` 专注排查 diff 之外的隐式破坏并用实测代码证明“安全前提”；`code-review` 并行对照仓库规范与需求规约做全面审查。
- **correct vs diagnosing-bugs**：`diagnosing-bugs` 解决眼前单个疑难 Bug（先建复现回路再定位）；`correct` 针对反复出现的错误类型，升级为架构/类型/Lint/测试级长期防线。
- **create-verification-skill vs maintain-verification-skill**：`create-verification-skill` 从零为项目生成可实跑取证的验收技能和功能地图；`maintain-verification-skill` 在业务演进后巡检并修复过时的地图和脚本。
- **poteto-mode vs software-factory**：`poteto-mode` 是单任务/多阶段实时开发的端到端工程模式与剧本库；`software-factory` 是设计“工单 → 自动执行器 → 审查刹车 → 合并”整套自动化研发工厂的架构语言。
- **handoff vs claude-handoff**：`handoff` 生成跨客户端通用的交接摘要文档；`claude-handoff` 是 Claude Code 专属版本，会直接调用 `claude --bg` 拉起后台会话。
- **grill-me vs grill-with-docs vs grilling**：`grilling` 是底层追问引擎（模型可自动触发）；`grill-me` 是手动触发的纯方案拷打；`grill-with-docs` 在拷打的同时把敲定的概念和决策直接落盘成术语表与 ADR。
