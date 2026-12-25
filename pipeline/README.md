# 免费市场数据管线

只用公开免费官方源，不绕付费墙/登录，不用聚合源冒充官方。失败记录缺口，绝不填假数。
服务：全球市场量化看板 / 港股晨报 / ETF报告。每日存档积累历史（昨日/近3日/近20日对比、阈值校准）。

## 运行
```bash
python3 fetch.py            # 全部源
python3 fetch.py fred_hy_oas twse_bfi82u   # 指定源
```
- 数据：`data/<source>_<as_of>.json`，含 source/url/as_of/fetched_at/note(口径) + 原始或解析值
- 幂等：同一 (source, as_of) 重跑覆盖同一文件，不产生重复记录（已实测）
- 日志：`data/run_log.jsonl` 每跑一行，逐源 ok/failed + 错误原因
- 失败处理：单源失败不阻塞其他源；失败只进日志，不写数据文件、不沿用旧值冒充新值

## 各源
| source | URL | 延迟/口径 | 限制 |
|---|---|---|---|
| twse_bfi82u | twse.com.tw/rwd/zh/fund/BFI82U?response=json&type=day | 盘后；三大法人買賣金額，单位新台币元 | 仅最新交易日（type=day）；历史靠每日存档 |
| twse_breadth | twse.com.tw/rwd/zh/afterTrading/STOCK_DAY_ALL | 盘后；全市场涨跌家数自算，universe=全部上市證券(含ETF/權證) | 接口实际返回CSV非JSON；非普通股口径，引用须标注universe |
| treasury_tga | api.fiscaldata.treasury.gov/.../operating_cash_balance | 日频滞后1工作日；单位百万美元 | **字段陷阱**：2022-04后收盘余额读 `open_today_bal`（Closing Balance行），`close_today_bal`为空 |
| fred_hy_oas | fred.stlouisfed.org/graph/fredgraph.csv?id=BAMLH0A0HYM2 | ICE BofA高收益OAS %，滞后约1天 | 无key CSV；**ICE仅保留近3年、仅限内部使用不得对外发布**；FRED对非curl客户端限速滴流，脚本内用curl子进程取此源 |
| fred_ig_oas | 同上 id=BAMLC0A0CM | ICE BofA投资级OAS % | 同上 |
| jpx_indices | jpx.co.jp/market/indices/indices_stock_price3.txt | 盘中至少1分钟延迟；TOPIX/行业指数OHLC | 涨跌家数/成交额不在此文件；外资仅周度，未纳入 |
| sse_static | sse.com.cn/aboutus/mediacenter/conference/ | 可达性探针 | 日频数据在JS页/接口，静态抓取无数值；**缺口**：需浏览器渲染或站内接口，暂不冒充数据 |
| szse_static | szse.cn/market/index.html | 可达性探针 | 中文日频由站内接口加载（需同站Referer）；**缺口**同上 |
| hkexnews_static | hkexnews.hk/index_c.htm | 可达性探针 | 实测403；公告列表JS渲染；**缺口**：需浏览器渲染/检索接口 |

## 已知缺口（不编造）
- A股日频（成交/融资/ETF份额）、港股公告/南向日统计：静态管线未打通，下一步用浏览器渲染验证后决定是否纳入自动管线；在此之前晨报引用须标注来源与时点。
- 韩股KRX：未纳入（20分钟延迟、Open API需审批T+1），引用标注韩联社转述。
- 信用利差长历史：3年上限，靠每日存档向后积累，阈值校准标注样本期。

## 建议运行时间（北京时间，未建cron，由父代理决定）
两段，配合“一期两快照”：
1. **16:30**（亚洲收盘后）：TWSE三大法人/广度、JPX收盘后指数、A/港静态探针 → 晚间版
2. **07:30**（美股收盘后、港股晨报前）：FRED利差、TGA → 次晨结算版/晨报
单段备选 07:30 一次跑全部：亚洲数据为昨日盘后值，晨报够用，但晚间版看板会缺当日亚洲数据。推荐两段。
