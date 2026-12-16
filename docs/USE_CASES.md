# 直接复制的任务提示词

[返回首页](../README.md) · [先安装或读取 Skill](GETTING_STARTED.md)

这些提示词不自动授予文件、网络、代码或账号权限。开始前，确保模型实际读取了 SKILL.md 和对应模块。把方括号中的内容替换成自己的任务。

## 1. 原创研究：从材料到框架

```text
使用 research-mother，领域包为 example-domain。
研究问题：[你的科学问题]；目标期刊：[名称，可暂不确定]。
读取我上传的文献、代码、数据说明、结果和已有稿件。
先输出证据矩阵和“论点—证据—图表—章节”对应表，再按原创研究路线推进。
方法描述必须对应实际配置与运行记录；未运行的分析标为计划，不写成结果。
```

## 2. 写综述：不要逐篇排摘要

```text
使用 research-mother，写一篇关于[主题]的[叙述性/范围/系统]综述。
先建立检索方案与纳入标准，再阅读全文并提取证据。
按研究问题、方法和适用条件比较结论，形成主题框架，避免逐篇堆摘要。
保留检索时间、筛选理由、原文位置和争议；过程不足时不要称为系统综述。
```

## 3. 检索最近 30 天的论文

```text
使用 research-mother 检索截至今天最近 30 天与[具体问题]相关的新论文。
区分在线发表、纸本出版、预印本版本和数据库收录时间，并补查延迟收录记录。
结合当前可用的多源检索，核验标题、DOI、发表状态和相关性。
输出候选与纳入理由；读到全文后再判断对稿件的贡献，不把元数据当全文证据。
给出覆盖范围、截断或失败情况，不宣称遍历了整个互联网。
```

这是本次检索任务，不会自动设置未来定时订阅。

## 4. 从数十篇 PDF 学习目标期刊

```text
使用 research-mother 学习附件中[目标期刊]的[文章体裁]。
先核验元信息、去除重复版本，按作者组划分学习样本和留出样本。
逐篇读取全文及相关图表，记录已读范围和原文位置；提取成功不等于已读。
提炼标题、摘要、引言推进、结果量化、讨论比较、机制限定和图注职责。
把官方要求、样本中观察到的倾向和研究领域惯例分开记录。
先输出阅读卡与草案风格档案，再用留出论文和我的文本检验，不复制原句。
```

可先用少量论文核对流程，再扩充语料。默认卡片编译器要求至少 20 篇训练论文、至少三个训练作者组和一个独立留出作者组；这是工程下限，不是所有期刊的统计保证，也不是总共上传 20 个 PDF 就够了。不要靠降低阈值把试运行标成正式验证。

## 5. 给文章补证据，不防御性写作

```text
使用 research-mother 阅读我的稿件与新增文献。
每项修改必须说明补上了哪一步论证：比较、方法依据、机制约束、定位或纠错。
给出原句、改句、位置、来源和贡献；没有实质贡献时明确建议不加。
明确观测到的现象直接表达；证据不足的机制只限定对应句子。
保留真正影响解释的限制，不堆泛泛的免责声明，不为了引用数量补句子。
```

## 6. 润色英文，保持物理含义

```text
使用 research-mother 润色以下英文，调用 writing-review 模块及适用的已验证期刊档案。
保留所有数字、单位、仪器名称、外部指标、引用和证据强度。
用具体动词替换空泛名词化表达，改善旧信息到新信息的衔接和句式节奏。
区分观测事实与机制推断；不新增缺乏证据的因果关系，也不把每句话都加 may。
直接给出修订后的英文，下方用中文说明三个关键修改。
```

## 7. 根据代码写 Methods

```text
使用 research-mother 读取实际执行的代码、配置、输入说明和运行日志。
梳理筛选、质量控制、坐标/时间定义、分箱、基线、平滑、统计与不确定度口径。
生成 Methods，并逐条关联代码位置和运行记录。
代码实现与稿件描述不一致时指出差异，不把计划的分析写成已经完成。
```

## 8. 科研绘图与图注

```text
使用 research-mother 基于我提供的真实结果作图。
先核对数据含义、单位、采样、缺测、分组和平滑，以及误差条表示什么。
保留源数据和绘图代码；定量图不能用生成图片代替计算结果。
输出图件、图注和处理记录，检查正文数值与图表一致。
```

## 9. 继续上一次工作或换研究领域

```text
使用 research-mother 读取项目目录的 project.json、domain.json、证据和审计文件。
核对已登记输入是否变化，从有效阶段继续；不要仅靠聊天记忆认定任务完成。
领域改为[新领域]时，独立建立检索词、术语、方法条件和检查清单，
不把上一个项目的基线、指标和结论带入新领域。
```

## 10. 核对引用是否真实、是否支持这句话

```text
使用 research-mother，加载 modules/evidence-integrity.md。
对我提供的稿件逐条检查参考文献。

第一遍查身份：标题、作者、年份、期刊/会议、卷期页、DOI 是否与权威记录一致。
有 DOI 就以 DOI 为主键解析，不要靠题名搜索，也不要凭记忆重打元数据。
给出四态判定：VERIFIED / MISMATCH / UNRESOLVED / RETRACTED。
UNRESOLVED 按可能杜撰处理，不得留在正文。

第二遍查出版完整性：查看出版社文章页和正式通知，独立登记 NO_SIGNAL_FOUND /
RETRACTED / WITHDRAWN / REMOVED / EXPRESSION_OF_CONCERN / CORRECTED / NOT_CHECKED，
以及来源 URL 和带时区的检查时间。CORRECTED 不是 RETRACTED；判断更正是否影响当前引用内容。
可用 scripts/research.py citation-integrity 校验账本，但它不联网替我查出版社；
NO_SIGNAL_FOUND 也不等于证明记录干净。

第三遍查支持：这篇文献是否真的支持它所在的那句话。
给出六类状态：SUPPORTS / PARTIALLY_SUPPORTS / BACKGROUND_ONLY /
CONTRADICTS / DOES_NOT_SUPPORT / CANNOT_VERIFY。
CONTRADICTS 和 DOES_NOT_SUPPORT 是硬阻断，必须删句或改句。
PARTIALLY_SUPPORTS 必须把句子收窄到文献真正覆盖的范围，不是打个勾。
不要因为题名关键词重叠就推断支持关系。

重点检查六类高风险错配：综述当原始实验、关联当因果、模拟当观测、
研究范围/条件不匹配、趋势方向相反、二手来源给精确数字。

再按句子强度核对访问深度（python scripts/access.py check <workspace>）：
背景句元数据即可、方法句至少摘要、定量句和机制句必须全文并定位页/图表；
拿不到全文的只精准卡定量/机制句，可走 Unpaywall 合法获取或显式降级，
背景/方法句不连坐，绝不使用盗版来源。

输出 audit/citation-provenance.json，含 citations、blockers、warnings、to_confirm。
查不了的显式标待确认，写明已查到什么、卡在哪、需要什么。
不要把"无法核实"写成"未发现问题"。
```

## 11. 出科研线路图和原理示意图

```text
使用 research-mother，加载 modules/figures.md，为我这项任务出三张图。

第一张科研线路图：从我拿到的数据到得出的结论，路径要能一眼看懂。
每个形状都必须代表一个具名事物，不允许出现没有含义的彩色方块。
计划版和实际版分开存，投稿前对照检查差异。

第二张原理示意图：先说明选哪种原型（架构/流程/组件/概念/对比/分类/部署）。
重点用视觉方式区分观测、推断、假说三个层级，不要混在一起。
图注里必须写明这是概念示意，不能让人误以为是观测结果。

第三张（如适用）数据图：从真实结果文件出图。
颜色不能单独承载信息，必须配形状、线型或直接标注。
优先用无障碍色板（okabe-ito 等），不要用彩虹色。
写明误差条表示什么、样本量或重采样单位。

最后用中文说明每张图的要素与配色逻辑：为什么这个形状代表这个事物，
为什么选这个颜色，颜色之间靠什么区分。
```

## 12. 降低 AI 痕迹（先保证不改坏科学）

```text
使用 research-mother，加载 modules/deai-writing.md 和 assets/deai-checklist.md，
处理我提供的稿子。

先做证据层，再做语言层，顺序不能反。

证据层先说清楚：数字、单位、有效位数、正负号、置信口径、仪器名、
引用、证据强度词，一个字符都不许改。
如果为了读起来更自信把"suggests"改成"proves"，那不是降 AI，是过度声称。
先跑字符级 diff，逐个人工确认数字没有被动过。

语言层先说明本轮具体的清晰度或论证问题；不存在问题的句子不因长度相近而改写。
拆句、合句或删副词都不是默认动作，必须保持术语、命题、引用与证据强度。

中文表达先查主语、对象、比较项、条件与指代，再决定是否拆句、合句或删重复总结。
套话、排比、标点和加粗只作定位信号，不设跨作者通用配额；无出处归因仍是证据阻断项。
不为检测器分数、句长方差或所谓“噪声预算”改文，所有调整都要能说明清晰度或论证收益。

输出：修订稿 + 五层自查记录（证据完整性 / 文献核验 / 图件 / 语言清晰度与模式复查 / 冷读）。
不承诺通过任何 AI 检测工具，不提供绕过检测的方法。
```

## 13. 投稿前跑一遍阶段闸门

```text
使用 research-mother，加载 docs/PHASE_GATES.md，对我的项目跑一遍阶段闸门。

逐项报告：Gate1 范围检索充分性、Gate2 证据基础充分性、Gate3 设计可执行性、
Gate4 结果可靠性、Gate5 稿件质量评分。
每项给出实测值和通过线，不通过的项目说明卡在哪一条。

同时检查硬条件：UNRESOLVED 引用是否为 0、高风险错配是否为 0、
线路图与示意图是否产出、数据图是否经人工视觉审查、降 AI 自查第一层是否全过。

再按 modules/submission-availability.md 建立数据/代码可用性清单，运行
scripts/availability.py check。公开材料要有具体定位、持久标识与未登录检查；
受限材料要写清限制原因、申请路径和条件。“完全可复现”只有非作者独立复跑记录才能使用。

阈值是工程下限，不是统计保证。如果某项不过，告诉我该回哪个阶段补，
不要用调低阈值的方式让它通过。

最强结论只能说"可进入人工投稿复核"。不要给录用概率，不要保证录用。
```

## 14. 返修：逐条回应审稿意见

```text
使用 research-mother 处理我的返修。
把审稿意见逐条编号：R1.1、R2.1、AC.1、MR.1。

每条给五格：意见 / 回应 / 改了什么 / 改在哪 / 剩下的限制。
回应里的每个断言都要能指到具体位置（节号/表号/图号/公式号/行号/文献编号）。

不同意的意见也要回应，给出理由和证据，不要假装同意也不要回避。
不要动模板：不用负 vspace、不改字号、不缩边距塞内容。
不回应自动审稿工具产生的意见。
不要为了满足审稿人编造新结果、新样本量、新显著性检验或新伦理审批。
无法核实的事实标 UNVERIFIED，写明需要在哪个链接确认。

修改循环最多 3 轮，每轮之后重跑一遍科学审查。
输出 audit/response-letter.md 和 submission-checklist.md。
```

## 15. 省 token（精简模式）

```text
使用 research-mother，加载 modules/lean-mode.md 和 docs/TOKEN_ACCOUNTING.md，
以 full 档运行精简模式。

管这些：产出物数量、模块加载、重复读取、回复长度、工具调用次数、依赖引入。
先爬梯子：真的需要吗 → 项目里已有吗 → 标准库或现成脚本能做吗 → 能一句话吗 → 才动手。

绝不砍这些：数字、单位、有效位数、符号、证据强度、
引用的身份核验与支持核验、待确认标记、失败运行记录、
数据审计结论、图件的人工视觉审查、隐私与授权、我明确要求的东西。

为省 token 而砍掉的东西，用 ponytail: 注释标出上限和升级路径。
没有标记的简化等于埋雷。

每轮结束报一行累计：
累计 token（口径 A 写入量 · 方法标签）：<数字>
对话本身 token：无法从本地读取
这一行必须带口径和方法。不许把估算标成实测，不许省略第二行。
```

## 16. 单独查一次 token 台账

```text
使用 research-mother 跑一次 token 统计。

先测交付物当前体积（口径 B 快照）：
python scripts/lean.py measure <交付目录> --root <交付目录>

再记一步并看累计（口径 A 写入量）：
python scripts/lean.py ledger <workspace> <step> --artifacts <文件...>
python scripts/lean.py report <workspace>

报告时说明：口径 A 与口径 B 的差值就是返工的规模。
差值大说明改了很多轮，这是信号，不要抹平。

如果这台机器没有 tiktoken，会自动降级为字符估算，
必须在输出里标成 heuristic:... 而不是 tiktoken:...
```

## 17. 获取目标期刊的最新论文当写作参考

```text
使用 research-mother，加载 modules/journal-sourcing.md。
目标期刊：[期刊名]；研究方向：[方向]；想要篇数：[N]。

先做定向检索拿到元数据（Crossref 只是元数据后端，不是全网检索器），
再生成获取计划与人工下载清单。

自动获取只对开放获取或我已明确授权的副本执行，
绝不绕过付费墙、登录或验证码。拿不到的不要删、不要假装读过，
留在清单里让我自己下载。

清单要给出：稳定 ID、建议文件名、标题、期刊、年份、DOI 链接。
我会按建议文件名命名后放进 private-corpus/inbox/，
然后告诉你"放好了"，你再跑 corpus.py ingest。

每篇的最终状态都要回填：
fetched / manual_download_required / not_accessible / failed。
拿不到的必须明确记录为 not_accessible，且不能用来支撑任何论断。

样本要按作者组划分 train / heldout，至少留一个未参与提炼的作者组。
并写下这条限制：开放获取样本在期刊、作者、主题分布上可能有偏，
不是该刊的无偏样本。
```

## 18. 看 token 看板

```text
使用 research-mother，把 token 台账导出成可视化看板：
python scripts/lean.py report <workspace> --html <workspace>/audit/token-dashboard.html

然后告诉我：累计（口径 A）、步数、单步最大是多少，
哪一步最贵，以及对话本身 token 为什么显示"无法测量"。

不要把这个数说成账单。它只统计产出物文件。
```

## 19. 稿子写完了，让 3–5 位审稿人挑毛病

```text
使用 research-mother，加载 modules/reviewer-panel.md 和 docs/PHASE_GATES.md。
我的稿件在：[路径]。请建一个 4 人审稿panel（处理编辑 / 领域专家 / 方法统计 / 怀疑论者）。

每位审稿人独立打七个维度的分（各 0-5，满分 35，通过线 28）：
论证清晰度、完整性、文献支持、方法清晰度、原创性表达、组织与衔接、期刊契合度。

要求：
- 每位审稿人至少提 1 条科学类意见，不能只挑格式。
- 不许把分数平均成一个数。分歧大就明说分歧，由我决定。
- 严重度用 blocker / major / minor / positive；
  需要我补数据的意见标 requires_author_data，不要编造数据来"解决"它。
- 不许给出录用概率，也不许说这是真实审稿意见。

输出 review/panel.json 和 review/review.md。
```

## 20. 出一份讲解版 Word，讲给我自己听

```text
使用 research-mother，加载 modules/explainer-docx.md。
基于我的论文生成一份讲解版 Word，读者是不懂这个方向的人（比如我家人）。

七节固定结构：一句话结论 / 为什么要做 / 你怎么做的 / 得到了什么 /
这些说明什么 / 有什么限制 / 术语表。

硬要求：
- 第一节必须同时写出"这项研究没有回答什么"。
- 所有数字与论文逐项一致，不许凭记忆写。
- 每个术语用人话解释，不抄教科书定义。
- 观测 / 与…一致 / 机制推断三级在措辞上分开。
- 不许出现论文里没有的结论；不许为了好懂删掉限定条件。

生成命令：python scripts/ooxml.py docx <spec.json> <out.docx>
生成后确认校验报告的 problems 为空。
```

## 21. 做一张会议海报（先答三个问题）

```text
使用 research-mother，加载 modules/poster.md。

先不要动手。用 `python scripts/poster.py choices` 打印选项，然后问我三件事：
1. 海报尺寸（A0 / A1 / A2 / A3 / A4 / 大会竖版 900×1200 / 大会横版 1200×900 / 屏幕 16:9）
2. 海报语言（中文 / English）
3. 输出形式（直接输出图片 / 输出为 PPT）

三件都答完再继续，不许替我默认。

我答完之后：生成 spec，渲染，然后把
尺寸、栏数、填充率、重叠检测结果、残留占位符 都报给我。
重叠不为 none 就是失败，不要当成功交付。
送印前提醒我确认中文字体没有被替换成方框。
```

## 22. 做汇报幻灯片（第三方技能，先看缺失依赖）

```text
使用 research-mother 处理幻灯片任务。
先读 skills/ppt/MISSING_DEPENDENCIES.md，把缺什么、哪些步骤跑不了告诉我。

注意该技能需要 lark-cli，并且缺 5 个 Python 工具（xml_lint / xml_inspect /
iconpark_tool / color_contrast_check / gen_svg_charts）与 2 个 XML 文件
（schema 定义与图表范例）。技能自己要求的"每页提交前必跑的静态校验"因此跑不了。

在缺失前提下，只做能做的：设计系统选择、版式与叙事规则、文案与结构。
凡是依赖缺失工具才能做的（lint、图标检索、图表生成），
明确标为"无法执行"，不要报告为已通过。
```

## 23. 跑完整的论文写作流水线

```text
使用 research-mother，加载 modules/paper-orchestrator.md，按四阶段跑。

阶段0（可选）：如果我要写引言，先用 modules/intro-distillation.md
蒸馏导师引言的段落逻辑，只输出框架，禁止复制导师原句。
引言我定稿后再存入引言箱原始存档。

阶段1：其余章节写作。每段都要跑完五道关卡，顺序不许变：
内容过滤器 → 主题锚定 → 靶心校验 → 去AI味润色 → 引文校验与布控。

核心主旨与核心科学问题我写作前给你，作为永久参照基准，全程不变。
domain_keywords 我填自己的仪器名与参数名。

五道关卡里：
- 前序驳回就让该段落停下，后续关卡不要假装跑过；
- 第4关我如果不给润色结果，这一关就不算通过；
- 每一关边界都要跑一次红锁校验，数字被改动，或已识别的近似限定、阈值方向、严格性被改变，都要驳回；不认识的数量表达还要人工核对。

全部通过的段落才允许入箱存档，并告诉我哪些段落没入库、卡在哪一关。
```

## 24. 单独查一次五道关卡

```text
使用 research-mother 跑 scripts/gates.py：

python scripts/gates.py run manuscript.json \
  --out review/gates.json --report review/gates.md

然后告诉我：
1. 每段卡在哪一关、为什么；
2. 可入库与不可入库的段落清单；
3. 哪些段落是"未执行"而不是"通过"——不要把没跑的关卡报成通过。

注意：图文一致性只在我提供了图件数值时比对，没提供就报 cannot_check，
不要猜图里画了什么。
```

## 25. Token 刹车与四箱压缩

```text
使用 research-mother，加载 modules/four-box-compression.md。

先看刹车：
python scripts/boxes.py budget --window <N> --history <N> --query <N> --reserve <N>

这四个数我从平台用量页拿给你。如果我有哪个没给，你必须返回 unknown
并告诉我缺哪个，不要用估算值替我做决定。

到阈值后：
1. python scripts/boxes.py locks <ws> <box> 看每箱的红黄绿分布；
2. python scripts/boxes.py search <ws> 二分搜索每箱最大可行倍率；
3. 报告：各箱压缩率、红锁召回率（必须 100%）、黄锁保留率、丢失条目清单；
4. 结果箱 C 不许压缩；超过箱子上限就报错，不要硬压。

最后导出：
python scripts/boxes.py export <ws> --out export/full.md --provenance export/prov.json
导出必须只用原始存档，并把 source=original_archive 的来源证明给我看。
```

## 26. 图件护栏：三类图与无障碍配色硬检查

```text
使用 research-mother，加载 modules/figures.md。
先跑 python scripts/figures.py init <workspace> 生成 manifest 骨架，
我把每张图（roadmap/schematic/data）的源数据、绘图脚本、坐标轴、掩膜、
配色、系列数、冗余通道、不确定度、图注、输出文件、人眼审查署名填进去。

然后跑 python scripts/figures.py check <workspace>，按阻断项逐条修：
数据图只用无障碍色板（okabe-ito/tol/viridis/cividis 等），禁用 jet/rainbow；
多系列必须有形状/线型/纹理/直接标注的冗余通道；超过 6 个系列拆图；
每张图至少一个矢量输出；source_data→script→outputs 文件真实存在；
示意图必须标 conceptual 与“概念示意/Conceptual”；
每张图先填稿件最终排版 target_width_mm；visual_review=passed 必须有 reviewed_by、
reviewed_at、与目标宽度一致的 reviewed_width_mm，并在 output_sha256 中记录每个当前输出文件
在人眼审查时的 lowercase SHA-256。任何输出或目标宽度变化都会让旧审查失效，需要按新的
最终物理尺寸重新打开文件、逐张检查并更新记录。

脚本通过只代表文件链齐全且审查记录绑定当前文件，图是否科学、美观、数字一致，
仍由我逐张人眼核对，不要用脚本通过替代看图。
```

## 27. 上游改了：变更影响分析与回退

```text
使用 research-mother，加载 modules/change-management.md。
我改了 [文件/产物]，先判断变更级别（L0 排版 / L1 表述 / L2 结果 /
L3 设计方法 / L4 问题或证据基础），再跑：
python scripts/impact.py analyze <workspace> --changed <文件> [--strict]

按报告执行：冻结现场 → 确认回退站点 → 从该站正向重做（重跑/重画/重写/重核）
→ 重新 checkpoint 更新哈希基线 → 从该站 gate 一路重过到 P6。
明确告诉我哪些产物可安全保留、哪些必须重做、每条传导链是什么。
阈值或纳入标准若改动，必须在 audit/review.md 记旧值→新值与理由，
并评估之前被纳入/排除的条目是否翻转；不准手改结果数字、不准改了上游不传播。
```

## 28. 付费墙文献：判断哪些句子还能写、合法找全文

```text
使用 research-mother，加载 modules/evidence-integrity.md 的访问分级一节。
对我引用了某付费墙文献的句子，先标 sentence_tier（background/method/
quantitative/causal），跑 python scripts/access.py check <workspace>。

背景句、方法句在元数据/摘要可支撑时保留；定量句和机制句若只有摘要，
跑 python scripts/access.py resolve <DOI> --email <我的邮箱>，
只使用 Unpaywall 返回的出版社/机构库/作者自存档合法版本，
注意 green 版本可能是 accepted manuscript，引用以正式版页码为准。

如果我提供了工作区内的合法全文，用 reading.py card 的 --file 和 --pin-source
固定读到的版本。全文更新后，请列出受影响的证据 ID，复读并确认定位，再重新做引用双检。

找不到合法全文时，明确把该句标 待确认：要么我通过图书馆获取，
要么把句子显式降级改写，不要硬写、不要静默降级，也不要使用盗版来源；
无网络时如实报错，不要伪造可访问性。
```

## 29. 多轮检索：什么时候该停，什么时候不能停

```text
使用 research-mother，加载 modules/literature.md。
围绕[研究问题]执行多轮扩展检索，每轮记录完整查询、去重后的新记录、
实际纳入证据矩阵的来源、真正改变支持/反驳/限定/缺口判断的来源数，
以及当前项目范围内仍必须覆盖的缺口。

开始前和我确认本项目的最大轮数 budget、连续低收益容忍 patience、
最低矩阵变化来源数 min_new；这些是成本控制参数，不是科学充分性阈值。
用 scripts/research.py search-progress 生成判定与收益轨迹。

重复命中、只补元数据或未读全文的机制主张不能算 matrix-changing。
若低收益但仍有必需覆盖缺口，继续定向补查；若预算耗尽仍有缺口，
转 AUTHOR_ACTION_REQUIRED，让我选择缩小范围、增加资源或接受覆盖限制。
任何停止都要列出薄弱区域，不得声称穷尽文献。
```

## 30. 种子文献与引文链：检索有没有漏掉已知关键研究

```text
使用 research-mother，加载 modules/literature.md。
先把我提供的关键研究逐条做身份核验，记录 DOI/PMID/题名定位、
identity_status 和当前检索是否找回；不要把题名相似候选自动当成同一篇。

和我确认本项目是否要求 backward、forward 或双向引文链，写入
required_chain_directions。每个渠道记录 COMPLETE、ZERO_HITS 或 FAILED，
以及去重后的新增记录数和来源快照；失败不能写成零命中。

用 scripts/research.py seed-coverage 生成审计。若已核验种子未找回，
按 SEARCH_GAP 修订检索式/数据库后再筛选；若身份或渠道有问题，显式转人工。
即使 PASS，也只说明这些种子与声明的渠道被覆盖，不得宣称穷尽文献。
```

## 31. 稿件已有、目标期刊未定：建立可审查短名单

```text
使用 research-mother，加载 modules/journal-matching.md。
读取我的稿件或结构化摘要，先提取文章类型、主题、方法、最强结果和作者约束；
没有稿件信息时先列缺口，不要直接报一串名刊。

从稿件参考文献、近期相似论文和核心文献引文邻居建立候选池，记录每条查询的
来源、时间、上限和命中数。对每个候选回到期刊官网核验 scope、文章类型，
以及我声明的开放获取、费用、篇幅、周期或预印本政策约束。

先运行：
python scripts/journal_match.py init journal-match.json
填写账本后运行：
python scripts/journal_match.py check journal-match.json --out audit/journal-match.json

按 strong_fit / plausible / stretch / blocked 交付，逐刊说明稿件特征对应的论文证据、
官网事实、冲突和待确认项。只主动推荐 strong_fit；没有 strong 时告诉我需要补查什么。
不要给录用概率，不要用影响因子或总排名替代适配判断，不要把检查器 PASS 写成“期刊适投”。
```
