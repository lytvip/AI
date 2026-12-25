# 数据源清单（用户提供+实测）

## 用户提供 2026-12-25
- 短线侠 https://duanxianxia.com/#/ — A股短线情绪/涨停梯队/封板率，首页免登录，深度页登录/会员；情绪指标/主力流入黑箱口径，只作情绪参考不进事实层。09:42示例：情绪41、封板率70%、涨停14/跌停12、量能2198亿。
- 汪汪队ETF跟踪器 https://dog.etftrack.cc.cd/#market-overview — 宽基ETF份额申赎/国家队代理信号，全站免费、口径披露较好、可定时抓取；归因不可验证，份额增减≠汇金交易，只作资金面观察并与交易所份额披露交叉验证。12-24份额+53.5亿份、净申赎估算+90亿。

## 用户举例6站实测 2026-12-25 09:44
- irates.today — 免费JSON、方法/修正日志最完整，事实层首选；注意10Y读数与富途冲突须复核时点口径。
- MacroFinance.ai AI CDS — DTCC/SEC SDR源，免费CSV/JSON，事实层；逐名校验last trade date，成交稀疏。
- Silicon Data — GPU租金指数免费30日，Pro $998/月；报价非成交，事实层带标注。
- CoinGlass加密 — 持仓/费率事实层，热力图参考；走官方API。
- CoinGlass美股 — 时点标注弱，参考层。
- MacroMicro牛熊 — 11月49.64（前63.94），月频黑箱，参考层。
## 自找候选
CanSeeMarket、TrendForce、QuoteGPU、Alternative.me恐贪API、FRED OAS、Kresmion主权利差、GovSpending利率、证券时报南向、智通AH、TWSE/JPX/KRX、EIA库存。分层见对话记录。

## 四路搜集汇总 2026-12-25
A港15站、日韩台加密外汇12站、半导体大宗13站、美股宏观18入口。事实层首选：QDII Monitor、Agu、QuantStudio南向、恒生AH、巨潮、K-Export Stars、Taipei Ticker、Ornn OCPI、MemoryIndex、SMM稀土、Cboe日统计、CFTC COT(半周频)、ICI流量、财政部收益率曲线、TGA、SOMA、FINRA融资。参考层：MacroMicro牛熊、CNN恐贪、短线侠情绪、汪汪队、FactSet前瞻PE、GDPNow。禁用：WorldGovernmentBonds CDS、北向净流入、主力净流入进事实层。
冲突裁决：10年美债财政部官方12-24为5.04%（2年4.85%），与富途5.036%一致；irates 4.36%作废标记，该站利率停用待澄清。
