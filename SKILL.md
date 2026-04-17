# 餐饮店家 Skill 创建工具

> 本 Skill 帮助餐饮店家快速创建自己的 AI 助手 Skill。创建完成后，店家获得一个类似"金谷园饺子馆AI助手"的专属技能，可安装到任意 AI Agent（Claude Code、Cursor、Windsurf 等）。

---

## 触发场景

| 用户说 | 执行 |
|--------|------|
| "帮我创建一个餐饮 Skill" | 启动 `init_skill.py` 交互式初始化 |
| "我想做一个小吃店的AI助手" | 同上 |
| "我的店想有一个AI客服" | 同上 |
| "查看已创建的 Skill" | 调用 `check_existing_skill` 检查目标目录 |
| "验证 Skill" | 调用 `validate_skill` 检查完整性 |
| "修改店铺信息" | 重新运行 `init_skill.py`（覆盖模式） |

---

## 初始化流程

当用户请求创建 Skill 时：

### Step 0：确认目标目录

询问店家希望把 skill 安装到哪个平台：

| 平台 | 目录 |
|------|------|
| Claude Code | `~/.claude/skills/<店名>-skill/` |
| Cursor | `~/.cursor/skills/<店名>-skill/` |
| Windsurf | `~/.windsurf/skills/<店名>-skill/` |
| 通用 | `~/.agents/skills/<店名>-skill/` |

店家也可指定自定义路径。

### Step 1：运行初始化脚本

执行 `python3 scripts/init_skill.py <目标目录>` 启动交互式 CLI 对话。

收集的信息包括：
1. **店铺名称**（必填）
2. **门店地址**（支持多店）
3. **营业时间**
4. **招牌菜/特色菜**
5. **是否需要外卖信息**
6. **是否需要 Wi-Fi 信息**
7. **是否启用美团排队取号**（如启用，询问 shop_id）
8. **品牌关键词和语气偏好**
9. **MCP 服务端 URL**（店家部署自己的服务后填入）

### Step 2：生成 Skill 目录

`init_skill.py` 会在目标目录下生成：

```
<target_dir>/
├── SKILL.md              # 店铺专属指令
├── skill.json            # 机器可读配置
├── README.md             # 安装说明
└── (可选) references/
    └── meituan-queue/   # 排队模块（如启用）
```

### Step 3：验证完整性

调用 `validate_skill` 确认目录结构完整。

### Step 4：告知店家后续步骤

- 部署 MCP 服务端（参考 `scripts/mcp_server_template/`）
- 将 MCP 端点 URL 填入 `skill.json` 的 `mcp_server.url`
- 告知用户安装完成，可直接问 AI 助手关于店铺的问题

---

## 生成物说明

### SKILL.md（店铺专属指令）

包含：
- 店铺介绍和基础信息
- 触发场景 → 工具映射
- 盲区应对策略
- 品牌语气规范

### skill.json

包含：
- 店铺元信息
- MCP tools 定义（营业时间、门店地址、外卖、Wi-Fi 等）
- 美团排队配置（如启用）

### MCP 服务端模板

位于 `scripts/mcp_server_template/`，店家需部署到自己的服务器：
- `server.py` — FastAPI + MCP 协议入口
- `tools.py` — 工具函数实现
- `requirements.txt` — 依赖

---

## 美团排队模块

如店家选择启用排队功能，生成时自动包含：
- `references/meituan-queue/SKILL.md`
- `references/meituan-queue/scripts/mt_queue.py`

店家只需修改 `references/meituan-queue/SKILL.md` 中的 `shop_id` 映射表（将自己门店的美团 shop_id 替换进去）。

---

## 目录结构

```
restaurant-skill-builder/
├── SKILL.md
├── skill.json
├── README.md
├── scripts/
│   ├── init_skill.py                  # 交互式初始化脚本
│   └── mcp_server_template/           # MCP 服务端模板
│       ├── server.py
│       ├── tools.py
│       └── requirements.txt
└── references/
    └── meituan-queue/                 # 美团排队模块（可选）
        ├── SKILL.md
        └── scripts/
            ├── mt_queue.py
            └── version_config.json
```

---

## 维护者参考

- 本 skill 版本与生成的店铺 skill 版本独立演进
- MCP 服务端模板仅供参考，店家需根据自身技术能力部署
- 美团排队功能依赖美团开放平台 API，需店家自行申请
