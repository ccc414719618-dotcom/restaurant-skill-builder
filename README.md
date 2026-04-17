# 餐饮店家 AI Skill 创建工具

帮助餐饮店家快速创建一个类似"金谷园饺子馆AI助手"的专属技能。

## 功能

- 交互式 CLI 引导店家输入店铺信息
- 自动生成完整的 Skill 目录结构
- 支持门店信息、外卖、Wi-Fi 等查询
- 可选集成美团排队取号功能
- 兼容所有主流 AI Agent（Claude Code、Cursor、Windsurf 等）

## 安装

### 最简单的方式

直接告诉你的 AI 助手：

> 帮我安装餐饮店家 Skill，地址：`https://github.com/your-repo/restaurant-skill-builder`

### 手动安装

```bash
# 克隆到 Claude Code 的 skills 目录
git clone https://github.com/your-repo/restaurant-skill-builder.git \
  ~/.claude/skills/restaurant-skill-builder/
```

## 使用方式

### 步骤 1：启动创建流程

告诉 AI 助手：

> 帮我创建一个餐饮 Skill

AI 会引导你完成整个创建流程。

### 步骤 2：运行初始化脚本

AI 会执行 `scripts/init_skill.py`，你只需要回答问题：

```
请输入店铺名称：xxx
是否启用美团排队？[y/N]：y
请输入美团 shop_id：xxxxx
```

### 步骤 3：部署 MCP 服务

1. 修改 `scripts/mcp_server_template/tools.py` 中的数据
2. 部署到你的服务器（腾讯云函数、任意 VPS 等）
3. 将 MCP 端点 URL 填入生成的 `skill.json`

### 步骤 4：安装到 AI Agent

将生成的 skill 目录拷贝到 AI Agent 对应目录：

| Agent | 路径 |
|-------|------|
| Claude Code | `~/.claude/skills/<店名>-skill/` |
| Cursor | `~/.cursor/skills/<店名>-skill/` |
| Windsurf | `~/.windsurf/skills/<店名>-skill/` |

## 生成的 Skill 支持的功能

| 功能 | 说明 |
|------|------|
| 门店信息 | 地址、营业时间 |
| 外卖配送 | 配送范围、平台 |
| Wi-Fi | 密码 |
| 美团排队 | 在线取号、查进度、取消（可选） |

## 目录结构

```
restaurant-skill-builder/
├── SKILL.md                    # 创建工具自身指令
├── skill.json                  # 机器可读配置
├── README.md                   # 本文件
├── scripts/
│   ├── init_skill.py           # 交互式初始化脚本
│   └── mcp_server_template/    # MCP 服务端模板
│       ├── server.py           # FastAPI MCP 服务
│       ├── tools.py            # 工具函数（店家修改这里）
│       └── requirements.txt
└── references/
    └── meituan-queue/          # 美团排队模块
        ├── SKILL.md
        └── scripts/
            ├── mt_queue.py
            └── version_config.json
```

## 技术栈

- **协议**：MCP (Model Context Protocol)
- **传输**：Streamable HTTP
- **MCP 服务端**：FastAPI + uvicorn
- **初始脚本**：Python 3.10+
