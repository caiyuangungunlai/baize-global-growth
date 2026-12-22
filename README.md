# BAIZE Global Buyer Engine｜白泽全球买家开发引擎

> **WHITE SPACE｜白泽** · AI-Powered Global Business Growth Partner
> Discover Markets. Find Buyers. Build Relationships. Grow Revenue.

## 🌐 网页版工具（点开直接用，不用装）

**https://caiyuangungunlai.github.io/baize-global-growth/**

手机/电脑点开就能用：输入参数出结果，可复制/下载。免费版直接用，付费档见爱发电 https://afdian.com/a/opcbaize
**这是一个直接能用的工具，不是文章。** 输入产品信息，立刻生成一整套海外买家开发工作包：
市场研究、买家画像、目标买家清单模板、开发信草稿、CRM 跟进表、佣金测算。
零依赖、零配置、本地运行（Python 3 标准库），不发送任何邮件，不编造买家，不承诺订单。

## 在线网页版（GitHub Pages，直接能用）

**https://caiyuangungunlai.github.io/baize-global-growth/**

- **免费版 ¥0**：市场评分与核实检索式、买家画像、20 行买家清单模板下载。
- **付费版 ¥99 工作流包档 / ¥499 一对一诊断档**（爱发电 https://afdian.com/a/opcbaize ，只需付 1 个月）：
  解锁完整买家清单导入评分、开发信全套、CRM 跟进表、佣金测算与报告导出。
  付款后私信发送付款截图领取解锁码，在网页上方输入解锁（本机浏览器校验，页面只存解锁码哈希）。
- 诚实边界不变：不编造买家、不自动发信、不承诺订单；付费买的是完整工作流与服务，不是名单数量。

## 快速开始（任选一种）

```bash
# 1) 一键跑通示例（工业球阀 → UAE/德国/越南）
python3 baize.py demo

# 2) 网页界面：填表生成 + 下载全部文件（或双击 start.sh / start.bat）
python3 baize.py serve            # 打开 （本地运行后浏览器打开）

# 3) 交互问答：按提示填产品信息
python3 baize.py wizard

# 4) 命令行生成你自己的产品工作包
python3 baize.py generate \
  --name "industrial ball valves" --company "Example Valve Co" \
  --category industrial-parts --countries UAE,Germany,Vietnam \
  --keywords valve,pipeline,industrial,fittings \
  --hs 8481.80 --price "USD 8-45/pc FOB" --moq "500 pcs" \
  --certs "CE, ISO 9001" --strengths "stable quality, 25-day lead time" \
  --buyers examples/buyers.csv

# 5) 佣金测算（基础费 + 回款佣金，示例非保证）
python3 baize.py commission --received 1000000 --rate 0.02
```

品类 `--category`：`industrial-parts` 工业零部件 / `packaging` 包装 /
`agri-machinery` 农机 / `lighting-electrical` 照明电气 /
`food-processing` 食品加工设备 / `other` 其他。

## 生成什么（output/<产品>-<日期>/）

| 文件 | 内容 | 怎么用 |
|---|---|---|
| `report.md` | 市场研究评分 + 核实清单与检索式 + 买家画像 | 先按检索式核实真实数据，再定首选市场 |
| `buyers-template.csv` | 20 行目标买家清单模板 | 逐家调研真实买家填入，每行必须有 `source_url` |
| `buyers.csv` | 导入真实买家后的匹配评分 | 未核实/无来源/不匹配的自动拦截，不可开发 |
| `outreach.md` | 3 封英文开发信草稿 + 中文参考 | 人工审核、逐家改写匹配点后定向发送，保留退订 |
| `crm.csv` | CRM 跟进表（阶段/归因/下一步/日期） | 每天按 `next_action_date` 跟进，阶段只向前 |
| `commission.json` | 基础费 + 回款佣金测算 | 示例测算，非收入保证 |
| `product.json` | 本次输入存档 | 下次 `--input product.json` 直接复用 |

## 真实买家怎么导入

按 `buyers-template.csv` 的字段填真实调研结果，保存为 CSV 后：

```bash
python3 baize.py generate --input examples/product.json --buyers my-buyers.csv
```

工具按关键词匹配度打分；**只有 `verified=yes`、有 `source_url`、且匹配度 > 0 的买家
才标记为可开发**，其余拦截并写明原因。示例见 `examples/buyers.csv`（虚构示例行，
真实使用必须替换为核验过的真实买家）。

## 诚实边界（写进工具里的规则）

- 市场评分是**起始假设**，工具同时给出核实检索式；禁止把假设当数据对客户汇报。
- **不编造买家**：清单是模板 + 评分，真实买家靠调研核实。
- 开发信是**草稿**：人工审核、个性化、保留退订、拒绝后立即停止；不做群发自动化。
- 佣金只按合同约定、**已实际回款**的新增订单测算；不承诺订单或收入。

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 这是什么服务

白泽不是传统外贸代理，也不是卖邮箱名单的获客公司。我们是 **AI 驱动的全球 B2B
商业增长服务**：帮助中国有产品、有供应链、有交付能力的企业，找到海外真正有
采购需求的客户，持续协助从市场研究、客户开发、询盘到订单跟进。客户买的不是
数据数量，而是四个结果：知道去哪里卖、卖给谁、获得有效商业对话、转化为订单。

核心服务五段：Market Intelligence 市场情报 / Buyer Intelligence 采购商情报 /
AI Lead Generation 客户开发 / Sales Pipeline 销售转化 / Customer Growth 客户经营。
架构与五 Agent 设计见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)，
合规见 [docs/COMPLIANCE.md](docs/COMPLIANCE.md)，引擎代码 `baize_engine.py`，
命令行 `baize.py`，网页界面 `web/index.html`。

## 首批客户画像（ICP）

**中国中小型工业品出口制造商**，首选切入：工业设备及零部件（机械零件、五金配件、泵阀、传动部件、工业耗材）；其后依次考虑包装材料与商业用品、农业机械、商业照明与电气、食品加工设备。

企业特征：

- 有自己的工厂或稳定供应链，产品与目录成熟；
- 已有国内客户或少量海外客户，具备出口合规条件；
- 有销售人员，但没有专门的海外增长团队；
- 老板想拓展海外，却缺持续、可预测的买家开发渠道。

决策人：创始人 / 总经理、外贸负责人、海外销售负责人。

第一阶段只做**一个产品细分、一个国家、一个买家群体**，先验证，再复制。完全没有出口经验的工厂不是首批客户——那会把服务拖成免费外贸顾问。

## 收费试点（测试报价，按工作量调整）

| 套餐 | 交付 | 参考收费 |
|---|---|---|
| 市场验证 | 市场研究、买家画像、首批采购商名单 | ¥1,999–2,999 / 项目 |
| 买家增长 | 持续研究、客户开发、询盘管理 | ¥3,999–6,999 / 月 |
| 全球销售伙伴 | 多市场开发、销售协作、CRM、复购运营 | ¥8,000–15,000 / 月 |

标准合作结构示例：**基础服务费 ¥4,999 / 月**（一个市场、一个产品线试点）**+ 新增订单佣金 1%–3%**，按合同约定、白泽开发且可追踪归因的**实际回款**计算。不采用纯利润分成（成本与利润难以独立核验）。

合同须事先写清：客户登记与归因确认、首单与复购是否计佣、其他渠道下单如何处理、退款/折让/退货/坏账扣除、佣金支付时间、客户保护期与终止后尾佣期限、存量关系与新开发关系的区分。建议先做 **90 天试点**，不一开始签长约。

## 90 天路线图

- **第 1–15 天 行业与产品验证**：筛选 20 家出口制造商，访谈至少 5 家，研究 3 个细分方向，选定一个目标国家，做出一份买家研究样板。
- **第 16–30 天 第一个付费试点**：服务介绍、联系 30 家潜在客户、争取 5 次有效商务沟通与 1 家付费试点、建立客户与买家数据库。
- **第 31–60 天 证明获客价值**：采购商数据库、匹配与人工核验、合规定向开发、跟踪询盘/会议/报价、销售数据看板。
- **第 61–90 天 长期合作**：转化复盘、买家质量分析、工作流优化、谈长期服务费与佣金、形成标准化产品。

90 天验证的不是「保证出单」，而是：能否持续产生真实合格的商业机会，企业是否愿意持续付费。

## 合规底线

- 定向研究、个性化联系、人工审核；**不做垃圾邮件自动化**，不无差别群发。
- 不同国家对商业联系信息、营销邮件与个人数据的规则不同（例如英国对企业邮箱与个体经营者个人联系方式的适用规则并不相同）。公开邮箱不等于可无限制群发。
- 每条联系信息保留来源记录与合法处理依据，提供退订与拒绝联系机制，拒绝后立即停止。
- 样板中的买家必须是真实核验的潜在买家，禁止 AI 编造名单；未经客户授权，不代表工厂对外报价。
- 不承诺订单、收入或回款时间；所有测算标注为示例。

## 技术系统（内部先行，不先做平台）

先搭内部使用的 **Global Buyer Intelligence System**，有真实客户再产品化。架构与五 Agent 设计见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)，合规见 [docs/COMPLIANCE.md](docs/COMPLIANCE.md)，可运行骨架见 [`agents/`](agents/)。

## 商业愿景三阶段

1. **现金流**：Global Growth Agency——为中国企业提供海外市场研究、买家开发与销售增长服务。
2. **产品化**：Global Growth OS——把客户开发、CRM、市场情报、销售协作做成标准化 Agent 系统。
3. **网络化**：WHITE SPACE Agent Network——不同企业、国家与商业 Agent 在授权内寻找合作、匹配供需、协同完成商业任务。

先帮一家中国制造企业获得一个真正的海外客户，再把能力复制给一百家。白泽的价值不是发了多少封邮件，而是建立了多少真实商业关系、创造了多少可验证的新增订单。

## 快速开始（骨架示例）

```bash
python3 agents/run_pipeline.py --input examples/sample_input.json
```

零依赖、离线可运行：用示例数据走完 市场评分 → 买家匹配 → 开发草稿（待人工审核）→ 管线登记 四步，并输出 JSON。接入真实数据源与模型 API 时，只替换各 Agent 的实现，不改编排接口。

## 许可证

MIT。方法与骨架可自由使用；对外服务时请遵守目标市场的数据与营销合规要求。
