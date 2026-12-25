# 看盘深读 C组：KLineChart / lightweight-charts / terminal-zero / opentick

方法：2026-12-25 克隆 --depth 1 到 /tmp 只读（README/目录/关键源码），未运行未装依赖。四仓均找到。

| 仓库 | 许可证 | 版本/最近提交 | 定位 |
|---|---|---|---|
| klinecharts/KLineChart | Apache-2.0（NOTICE含TradingView署名） | v10.1.1，2026-11-17 | K线图表库，开箱即用 |
| tradingview/lightweight-charts | Apache-2.0+页面署名链接要求 | v5.4.0，2026-12-18 | 金融图表渲染库 |
| RitOnchain/terminal-zero | MIT | 2026-12-20（新建约数日） | 彭博式全球终端单页 |
| RitOnchain/opentick | MIT | 2026-12-20（新建约数日） | TradingView式看盘终端 |

---

## 一、KLineChart

### 数据获取/格式接口
- 不取数，只定契约：KLineData = {timestamp, open, high, low, close, volume?, turnover?, 自定义字段}，时间戳毫秒。
- DataLoader 接口：getBars（按type/timestamp/symbol/period回调，支持向前加载更多）+ subscribeBar/unsubscribeBar（实时推送单根）。这是把“取数”与“画图”解耦的标准做法——我们的管线只需实现这个接口就能喂图，历史懒加载与实时增量都有位。
- 借鉴：逐只卡一图的数据层照此契约：静态快照走getBars，盘中增量走subscribeBar，报告与看盘共用同一数据接口。

### 指标公式
- 内置27个指标（MA/EMA/SMA/BOLL/MACD/RSI/KDJ量比VR/OBV/WR/CCI/DMI/BIAS/ROC/MTM/PSY/BRAR/EMV/PVT/AO/TRIX/CR/BBI/SAR/AVGPRICE/VOL），每个是指标模板：name/calcParams/figures（线定义）/calc纯函数/regenerateFigures（参数变了图例跟着变）。
- MA实现是滑动和O(n)，参数[5,10,30,60]，不足周期不画不填零。
- 借鉴：指标模板化（参数+图例+纯函数）正是我们逐只卡技术行该有的形态；自定义指标可注册，如溢价带、相对基准超额、回撤路径都能做成模板而非每卡手写SVG。

### 展示交互性能
- Canvas、零依赖、gzip约50k；16种画线（趋势线/射线/水平线/价格线/平行线/斐波那契/标注/标签/画笔）；多窗格、十字光标、移动端触摸、热键、i18n、样式全配置。
- simpleTag/simpleAnnotation可把触发价/失效线直接标在图上——与我们裁决带触发失效天然契合。
- 坑：无内置测试目录（find无test），质量靠文档与使用量；Pro包（自选/周期选择/datafeed UI）多年未更新，看盘外壳要自己搭；v10大版本升级不免费。

## 二、lightweight-charts

### 数据获取/格式接口
- 同样不取数。数据模型：WhitespaceData（只有time的占位点，缺失不填零、时间轴不断）→ SingleValueData / OhlcData / CandlestickData；time可为日期字符串/时间戳/业务日对象。
- setData全量 + update增量（同time更新最后一根），historicalUpdate可改历史点。
- 借鉴：Whitespace占位正是我们“缺日画—不当0”的图表层实现；update增量适合盘中盯盘逐笔刷新不重绘全图。

### 指标公式
- 核心库故意不带指标与画线，靠插件体系（series primitive/pane primitive）与indicator-examples（指标示例工程）自建；插件目录有现成件（markers、水印、up-down markers）。
- 借鉴/代价：渲染与扩展架构最干净，但MA/MACD/画线全要自己写或拼插件，逐只卡上线速度慢于KLineChart。

### 展示交互性能
- Canvas分层渲染、数据合并（conflation，缩放时抽稀）、动量滚动、磁吸十字光标、价格线、yield curve专用图；体积小、几十张图同页不卡——22只卡同页正是这个场景。
- 测试最强：e2e图形回归+交互+内存泄漏测试+单元测试，size-limit守体积。
- 坑：Apache-2.0之外有署名要求——页面须加NOTICE署名与TradingView链接（或开attributionLogo），报告分享版要注意；无指标画线开箱件。

## 三、terminal-zero（排雷为主，学思路）
- 数据：46个免费源，34个浏览器直读、12个快照（30分钟到一周刷新）；股票价格来自Hyperliquid/Kraken的代币化/跟踪价，非交易所官方报价，页面明说tracking price；宏观走World Bank/IMF/BLS/FRED/BIS等官方源。浏览器直连各源、无中间服务器，限流算用户自己的。
- 展示：30个彭博式命令（WEI/MON/GP/EQS/YCRV/ECO…）开面板，面板可缩放全屏导出CSV，整屏可分享链接，每面板有Ask Claude按钮把数据复制成prompt；单页约200KB无框架无CDN无追踪。
- 学：命令式开面板、每面板标数据源、跟踪价明示、整屏链接分享、数据一键转prompt。
- 不学/坑：项目新建数日、Rattle语言生态极小（原生版难维护）、A股覆盖基本为零、跟踪价不能当官方价用于决策、46源浏览器直连在国内网络与限流下不可靠。

## 四、opentick（排雷为主，学思路）
- 数据：演示用Binance真实价，原生二进制内置可复现数据生成器（离线假数据），接真源要自己实现MarketDataProvider trait；只有BTC/ETH/SOL/XRP四市场。
- 展示：8周期、8指标（SMA/EMA/BOLL/VWAP/RSI/MACD/Stochastic/ATR）、11画线（画线以时间+价格存，跨周期不漂移）、价格警报挂在画线上（30秒冷却）、Bar回放（隐藏未来逐根播放）、14档深度、纸面交易定点数记账防漂移。
- 学：画线存时间价格坐标、警报挂画线、回放练盘感、定点数记账。
- 不学/坑：新建数日、仅x86-64 Linux、加密四币与A股ETF无关、原生版默认假数据易误读、Rattle生态风险同上。

---

## 两图表库选型结论（逐只卡一图）
**选KLineChart做逐只卡一图，lightweight-charts作备选/多图同页性能兜底。**
理由：①逐只卡要指标+画线+触发失效标注，KLineChart开箱27指标16画线+simpleTag，LWC全要自建；②DataLoader契约（getBars懒加载+subscribeBar增量）正好接我们管线与盘中增量；③中文文档与A股习惯（红涨绿跌、量比VR等本土指标）现成；④gzip约50k与LWC同级，22卡同页可接受，卡片默认只渲染可见区。
LWC胜在渲染性能、测试与插件架构，若将来做全市场多图看盘墙或指标全自研，再切LWC；注意其署名链接要求。
共同纪律：两库都不取数，数据契约与口径仍归我们管线（复权、净值日期、溢价口径在喂图前定死）；缺失用占位不断轴不填零。

## 借鉴落点汇总
| 借鉴 | 来源 | 落点 |
|---|---|---|
| DataLoader契约getBars+subscribeBar | KLineChart | 逐只卡/看盘数据层 |
| 指标模板（参数+图例+纯函数）+自定义溢价带/超额/回撤指标 | KLineChart | 逐只卡一图 |
| simpleTag标触发价失效线 | KLineChart | 裁决与图同屏 |
| Whitespace缺失占位、update增量 | LWC | 历史对比/盘中刷新 |
| conflation抽稀、体积守门、图形回归测试 | LWC | 22卡同页性能与验收 |
| 命令开面板、面板标源、跟踪价明示、整屏分享 | terminal-zero | 看盘页交互 |
| 画线存时间价格、警报挂线、Bar回放 | opentick | 盯盘与复盘训练 |

## 不学清单
Rattle生态与新建仓押注；跟踪价当官方价；假数据生成器进决策链；LWC无指标硬上逐只卡拖工期；KLineChart Pro外壳（停更）照搬；图表库CDN热链（报告离线与隐私，须本地打包）。
