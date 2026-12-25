# ETF盘前盘中盘后报告

## 改版前先对清单

- 先读记忆、上一版报告和已有的报告标准文件，再动手改版。把上一版的页面、模块、图表和历史对比列成清单。

- 在清单上标清本轮保留、修改、新增和拟删除的每一项，并写清为什么改、改了影响什么、优点和缺点。

- 不擅自删除或合并现有模块。用户说某类模块没意义时，先列出候选并经用户确认，再删除。

- 增量优化现有报告，不推倒重做。重做会丢模块、丢历史对比，并让样式倒退。

- 把盘前、盘中、盘后当成同一个报告的三个整页。切换时整页换内容，各时点快照保留且口径隔离，不只换一个小模块。

- 改一页时同步检查另外两页。只改当前时点页面，是漏检的常见来源。

## 取数并交叉验证

- 先盘点能拿到什么数据，再决定分析路径。不要先写结论，再找数据凑。

- 真正使用找到的多个来源，不死磕一两个站。每个来源写清取了什么、时点是什么、口径是什么。

- 对关键数字做多源交叉验证。口径冲突时明说冲突，不挑一个当定论。

- 查不到或未实测的数据标为未验证，并给出查证路径。一个来源卡住时换来源继续，不让单个未实测项堵住整份报告。

- 把黑箱指标只作参考并明确标注，不拿它当事实层证据。已停更或口径失效的序列禁用，并说明原因。

- 学习开源项目或参考网站时深读数据获取、清洗、公式、代码、分析逻辑、排版和展示，不只看外观。另交一份说明，写清学了什么、借鉴到哪、不学什么，数据获取单独成章。

- 云端部署但用户看不了的实例不算交付。交付物要能在用户实际打开的页面里看到。

## 把分析做深

- 每个维度都讲清传导链、结构、预期差、竞争解释和失效条件。能取到数据不等于分析合格。

- 每个维度加历史对比，让变化可直观看出。只报当下数值，不报它在历史里处于什么位置，判断就不成立。

- 溢价等指标先让标的和自己的历史比，给出自身区间和分位，再和同类比。只和同类比会把正常溢价误判成风险。

- 覆盖全部持仓，不抽样。抽样做出的对比要在报告外说明，不能冒充全覆盖。

- 每只持仓一张卡，一图一裁决。图按该只的主要矛盾选，不套同一模板。

- 逐只卡写清今日归因拆分、相对强弱、流动性和退出成本、在组合簇里的角色。裁决带股数、触发条件和失效条件。

- 核心仓做深卡，微仓做紧凑卡。深度按仓位和矛盾分配，不平均用力。

- 顶部放全面宏观数据，不在顶部展示单独一只ETF。指数的取舍和排序按记忆里用户确认的偏好，不自行增删。

- 板块轮动和机会进轮动池，并和持仓分析结合，不孤立罗列。

- 交易计划和复盘与逐只卡同源同数。计划带时间戳冻结，含情景、动作单和禁做清单，动作单写清股数、触发、容错、费用、执行后现金、失效和谁盯。

- 复盘逐条结算今日判断，拆盈亏与决策归因，核对纪律，教训落成规则。样本不足时不报命中率。

- 阈值由 Muse 自动盯并在触发时报告，不把盯盘工作推回给用户。报告只给观察和待执行动作，不替用户下单。

- 结论分开事实、推断和假设，正反都用具体数据打，最后收敛到唯一结论、置信度和盯什么、到什么值、然后怎样。

## 展示成深色终端

- 用深色、高级、整洁、实用的终端风格，不用廉价渐变、过度阴影和模板网格。

- 左侧是大模块导航，顶部是当前大模块的小模块。顶部导航固定且保持单行，不换行，不遮挡正文。

- 左右两侧独立滚动。滚动条同步是缺陷，不是特性。

- 每个模块开头先给一句话总结。重点用不同颜色标注，不重要文字默认折叠。

- 用图表和表格承载信息，不堆文字墙。文字只讲图表讲不清的判断。

- 每个证券代码后都加名称。只给代码会让用户无法区分。

- 报告正文只放决策内容。覆盖审计、审查过程、多视角评分和版本变化另写单独文件，不进报告。

- 数据缺口只在文末一处折叠汇总，不在各章重复标注。

## 交付前逐页自查

- 交付前真正打开报告看，不凭构建成功就说已自查。构建通过不等于页面没问题。

- 三页都截图检查，桌面和手机各一遍。逐页核对遮挡、溢出、白字白底、裁切和美观。

- 固定核对五项回归。左右独立滚动、顶栏单行固定、无隐形字、表格不被遮挡、手机不溢出。

- 和上一版对照模块清单与样式。确认没有模块悄悄消失，也没有比上一版难看。

- 审查时全文逐章看，不抽样。至少换交易员、风控、数据、普通用户和反方几个视角看实用性、准确性和可读性。

- 发现自己造成的回归时先修再交付，并在交付说明里点名。不要等用户截图指出。

- 交付说明写清本轮改了什么、为什么改、影响什么、怎么退回。

## Available connectors

- [Financial Datasets](/opt/hatch/connectors/financial_datasets/CONNECTOR.md) for company and market data that can cross-check figures fetched elsewhere.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- Use `browser.browse` on the market data and charting sites the user has pointed to or that a source inventory has verified. Carry in the exact instruments, dates and fields needed, and have the task report the values with their timestamps and calibre.

- Treat search results as a way to find sources. They never confirm a live price, premium or availability on their own.

## Alternatives for better results

- Split a large revision by module and review one module at a time when a whole-report rewrite keeps losing pieces.

- Run parallel research or review passes with different viewpoints when one pass keeps sampling instead of covering everything. Reconcile their findings against the module list before merging.

- Keep a dated archive of each snapshot and its source values when history comparisons keep disappearing between versions. Rebuild the comparison from the archive instead of from memory.
