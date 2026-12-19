# Toolshop（sprint5）最小测试计划

- **版本与环境**：`practice-software-testing`（`SPRINT=sprint5`，commit `c78f7ed6bb0bd30ad1b3cbd91c5193210f404d1b`）
- **本地地址**：UI `http://localhost:4200` · API `http://localhost:8091` · OpenAPI `http://localhost:8091/docs`（`OpenAPI 3.2.0` / `Toolshop API 5.0.0`）
- **预期依据图例**：
  - `[契约]`：来自在线 OpenAPI 文档 `http://localhost:8091/docs`
  - `[实测]`：来自当前本地实例的只读请求观察（不等同于业务正确性金标准）
  - `[待确认]`：文档未写死或存在业务取舍，需审查确认
- **分层原则**：组合、边界、错误状态码与数据结构放在 **API 层**；少量关键用户旅程放在 **UI 层**；同一组参数组合不在两层重复铺开。
- **说明**：当前仅完成 API 契约与部分只读接口核实；UI 页面元素/Locator 将在第 06 课通过 Playwright 实际探测确认（Antigravity 内置浏览器当前受 `ISOLATED_WORLD_UNAVAILABLE` 限制）。

## 核心测试场景（7 条）

| ID | 业务流程 | 业务风险 | 前置数据 | 操作 | 可观察的预期（失败依据） | 预期依据 | 归属 | 清理方式 |
|---|---|---|---|---|---|---|---|---|
| TS-01 | 商品查询 | 列表接口不可用或契约结构破坏 | 种子数据已导入 | `GET /products?page=1` | `HTTP 200`，`Content-Type` 为 JSON；含分页键与 `data` 数组；`data` 非空且元素含 `id`、`name`、`price` | `[契约]` + `[实测]`（具体必填字段待第 03 课核对真实响应） | API | 只读，无需清理 |
| TS-02 | 商品查询 | 关键词搜索失真或返回无关商品 | 种子数据含 `Pliers` 系列商品 | `GET /products/search?q=Pliers` | `HTTP 200` JSON；`total > 0`、`data` 非空；返回每条商品的 `name` 包含 `Pliers`（不区分大小写） | `[契约]` 支持 `q`；`[实测]` `total=4` 全部含 `Pliers`；`[待确认]` 搜索词是否匹配 `description` | API | 只读，无需清理 |
| TS-03 | 商品查询 | 不存在的搜索词异常报 500 或误返回全量 | 无 | `GET /products/search?q=__nonexistent_keyword__` | 应返回 `200` 且 `data == []`、`total == 0`（而非 `500` 或全量商品） | `[待确认]` 契约仅列出 `200/404/405`，未定义空搜索语义 | API | 只读，无需清理 |
| TS-04 | 登录认证 | 合法用户无法登录或未签发有效凭证 | 独立测试账号或环境变量配置的默认教学账号（不写死/不打印密码） | `POST /users/login`（合法邮箱+密码） | `HTTP 200` JSON；返回非空 `access_token`（具体字段名与格式第 04 课实测确认）；随后携 Token 调 `GET /users/me` 返回 `200` 且邮箱匹配 | `[契约]` `200: A token`；`[待确认]` Token 字段名与过期策略 | API | 无状态（测试结束不留持久脏数据；不把 Token 写入日志/Git） |
| TS-05 | 登录认证 | 错误密码或不存在邮箱被放行，或泄露账号存在性 | 已存在的教学账号邮箱 + 错误密码；随机不存在邮箱 | `POST /users/login`（分别测错误密码、不存在邮箱） | 均返回 `HTTP 401`（非 `200`/`500`），响应中**不含** `access_token`；不泄露明文敏感信息 | `[契约]` 声明 `401`（无描述）；`[待确认]` 两种错误是否应返回统一提示以防用户枚举 | API | 只读/失败尝试，**注意触发 `423` 锁定阈值**（避免污染默认账号，第 04 课优先用独立账号） |
| TS-06 | 购物车 | 创建购物车与加购数据丢失或数量错误 | 已知有效的 `product_id`（运行时从 `GET /products` 动态获取） | `POST /carts` → `POST /carts/{id}` 加入指定商品与数量 → `GET /carts/{id}` | 创建返回 `201` 且含购物车 `id`；加购返回 `200`；查询返回 `200` 且 `cart_items` 中包含目标 `product_id` 与预期 `quantity` | `[契约]` `POST /carts` 为 `201`、`POST /carts/{id}` 为 `200`；具体响应字段待第 04/05 课核对 | API | `DELETE /carts/{cartId}` 清理临时购物车 |
| TS-07 | 跨层核心路径 | API 正常但前端页面无法搜索并加购 | 本地 Toolshop UI/API 已就绪；有效商品数据 | 浏览器打开首页 → 搜索 `Pliers` → 打开商品详情 → 加入购物车 | 结果列表可见匹配商品；加购后购物车角标/列表显示该商品与正确数量，刷新或核对 `GET /carts/{id}` 一致 | `[待确认]` 真实页面交互、文案与 Locator 待第 06 课 Playwright 探测补齐 | UI / 跨层 | 关闭独立浏览器上下文；必要时通过 API 删除测试购物车 |

## 待确认问题（带入第 03～06 课核实）

1. `GET /products/search` 传入不存在关键字或空 `q=` 时，预期是 `200 + []` 还是 `400/404`？
2. `POST /users/login` 面对“密码错误”和“用户名不存在”时，错误状态码与提示文案是否一致？连续失败多少次会触发 `423 Account locked`？
3. `POST /users/login` 成功后返回的 Token 字段名、`token_type`、过期时间是什么？（第 04 课实测）
4. `TS-07` 中页面上搜索框、商品卡片、加购按钮、购物车角标的真实可访问名称与 DOM 定位器是什么？（第 06 课探测）
