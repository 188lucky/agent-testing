# TRAINING_LOG

## 课程状态

- 当前课次：01｜确认能力、搭建本地环境（已收口；等待指令进入第 02 课）
- 更新时间：2026-12-19

## 环境信息

- 工作区路径：`/Users/steven/Documents/Agent测试`（注意：目录名不是教材建议的 `toolshop-agent-lab`）
- Git 仓库：否（`git status` 返回退出码 128：`fatal: not a git repository`）
- Antigravity 客户端形态与版本：桌面 App（具体版本号待确认）
- 当前选择模型（界面显示名称）：`Gemini Helium (Medium)`（来自会话设置，若界面显示不同请核对）
- 操作系统 / 架构 / Shell：`macOS 15.1.1 (Build 24B91)` / `arm64` / `/bin/zsh`
- Git：`git version 2.39.5 (Apple Git-154)`
- Python：`/usr/bin/python3` → `Python 3.9.6`（缺少 `3.12`）
- `uv`：`/Users/steven/.local/bin/uv` → `uv 0.14.0 (5fa93ac02 2026-12-17 aarch64-apple-darwin)`（提示：`/Users/steven/.local/bin` 不在默认 `PATH` 中）
- Python 3.12（由 `uv` 管理）：`/Users/steven/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin/python3.12`（`3.12.16`）
- `brew` / `node`：未在默认 `PATH` 与 `/opt/homebrew/bin` 找到
- Docker Desktop：`/Applications/Docker.app/Contents/Resources/bin/docker`
  - Client / Server：`29.10.2`（`linux/aarch64`，守护进程运行中）
  - Compose：`v5.8.1`
  - 发现已有 orphan 容器：`cron`、`pst-phpmyadmin-1`、`pst-mailcatcher-1`（未删除）
- 被测应用（Toolshop）：
  - 仓库独立路径：`/Users/steven/Documents/practice-software-testing`
  - 分支：`main`（远端无 `sprint5` 分支或 tag；`sprint5` 为子目录，`SPRINT=sprint5`）
  - 固定 commit：`c78f7ed6bb0bd30ad1b3cbd91c5193210f404d1b`
  - 本地地址（来自 README，端口 `4200`/`8091`/`8000`/`3306` 启动前均空闲）：
    - UI：`http://localhost:4200`
    - API：`http://localhost:8091`（状态检查 `/status`，商品列表 `/products?page=1`）
    - Swagger：`http://localhost:8091/api/documentation`
  - 启动 / 停止命令（在 `/Users/steven/Documents/practice-software-testing` 下）：
    - 启动：`/Applications/Docker.app/Contents/Resources/bin/docker compose -f docker-compose.yml up -d`
    - 停止：`/Applications/Docker.app/Contents/Resources/bin/docker compose -f docker-compose.yml down`（不加 `-v`，避免删除数据卷）
- 权限与沙箱设置：待确认（之前终端曾拦截 `~/.docker/config.json` 与 Docker socket，本次后续调用已成功执行）
- 账号与密钥配置位置：`/Users/steven/Documents/practice-software-testing/.env`（仅检查了键名 `SPRINT=sprint5`，未输出其他值）

## 01｜确认能力、搭建本地环境（已收口）

- 分层就绪结论（不合并为模糊 PASS）：
  - **服务已启动**：PASS（`pst-mariadb-1`、`pst-laravel-api-1`、`pst-web-1`、`pst-angular-ui-1` 运行中；`pst-composer-1` 已 `Exited (0)`）
  - **就绪检查通过（API / Swagger / UI HTTP）**：PASS
    - `GET http://localhost:8091/status` → `HTTP 200`，`application/json;charset=UTF-8`，`{"version":"5.0","environment":"local","app_name":"Toolshop"}`
    - `GET http://localhost:8091/products?page=1`（`migrate:fresh --seed` 后）→ `HTTP 200`，返回真实分页 JSON（含 `Combination Pliers`）
    - `GET http://localhost:8091/api/documentation` → `HTTP 200`，`text/html; charset=utf-8`
    - `GET http://localhost:4200` → `HTTP 200`，`text/html`
  - **Antigravity 内置浏览器探索**：BLOCKED（`BROWSER_HOST_FACTS` 记录已访问 `http://localhost:4200`，但浏览器子代理报 `ISOLATED_WORLD_UNAVAILABLE: Electron isolated world execution is required for agentBrowser`，无法获取 DOM 快照或截图；不代表本机无法用 `pytest-playwright` 做 UI 自动化）
- 关键现象记录：
  - `pst-composer-1` 安装依赖完成前，`/status` 与 `/products?page=1` 均返回 `HTTP 200`，但响应体为 PHP Fatal error（缺少 `vendor/autoload.php`）——证明不能只靠 HTTP 200 判断就绪。
  - 依赖安装完成后、数据库迁移前，`/products?page=1` 返回 `HTTP 500` `{"message":"Something went wrong"}`；执行 `php artisan migrate:fresh --seed` 后恢复返回真实商品 JSON。
- 实际命令与退出码（关键项）：
  - `docker info` → 退出码 `0`（`29.10.2 linux/aarch64`）
  - `git clone --depth 1 https://github.com/testsmith-io/practice-software-testing.git /Users/steven/Documents/practice-software-testing` → 退出码 `0`
  - `curl -LsSf https://astral.sh/uv/install.sh | sh && ~/.local/bin/uv python install 3.12` → 退出码 `0`
  - `docker compose -f docker-compose.yml up -d` → 退出码 `0`
  - `docker exec pst-laravel-api-1 php artisan migrate:fresh --seed` → 退出码 `0`
- 修改文件：
  - 更新 `TRAINING_LOG.md`
  - （未修改被测应用业务代码，未创建完整测试框架）
- 我的练习：已完成（概念部分）
  - 区分了 UI（`http://localhost:4200`）与 API（`http://localhost:8091`，已纠正 API 返回结构化 JSON 而非页面资源），准确说出 Swagger（`http://localhost:8091/api/documentation`）用于定义 API 路径、参数与响应格式。
  - 只读请求验证：`curl -i --max-time 5 http://localhost:8091/status`（由会话终端代为执行，退出码 `0`）→ `HTTP/1.1 200 OK`，`Content-Type: application/json;charset=UTF-8`，`{"version":"5.0","environment":"local","app_name":"Toolshop"}`。
- 我的复述题：已回答——“还没有判断一条关键业务字段/值”（补充：当时响应体实际是 HTML 形式的 PHP Fatal error，而非合法业务 JSON）。
- 下一步：等待学习者发送第 02 课指令（`docs/test-plan.md` 与业务预期设计）。

## 00｜课程初始化

- 已确认预期：
  - 仅完成总控规则与最小学习日志初始化，不执行第 01～12 课。
  - 不修改全局规则，不复制规则到 `GEMINI.md`。
- 完成的练习：无（初始化阶段）
- 修改文件：
  - 新增 `.agents/rules/00-training.md`
  - 新增 `TRAINING_LOG.md`
- 实际命令、工作目录及退出码：
  - `ls -la`（工作目录：`/Users/steven/Documents/Agent测试`）→ 退出码 `0`
  - `git status`（工作目录：`/Users/steven/Documents/Agent测试`）→ 退出码 `128`（非 Git 仓库）
- 证据路径：
  - `.agents/rules/00-training.md`
  - `TRAINING_LOG.md`
- 测试状态：NOT RUN
- 未解决问题：
  - 需在客户端 Customizations / Rules 中人工核对 `.agents/rules/00-training.md` 是否已被识别为 `always_on` 规则。
  - 需确认是否继续在当前目录 `/Users/steven/Documents/Agent测试` 学习，还是另建/重命名为 `toolshop-agent-lab`；以及是否初始化 Git 仓库。
- 下一步：
  - 核对规则加载状态后，由学习者发送第 01 课指令。
