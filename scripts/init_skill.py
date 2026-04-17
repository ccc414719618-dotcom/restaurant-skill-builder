#!/usr/bin/env python3
"""
餐饮店家 Skill 交互式初始化脚本

用法：
    python3 init_skill.py <目标目录>

示例：
    python3 init_skill.py ~/.claude/skills/my-restaurant-skill/
"""

import os
import sys
import json
import shutil
from pathlib import Path


def print_banner():
    banner = """
╔══════════════════════════════════════════════════════════╗
║         餐饮店家 AI Skill 创建工具                        ║
║         只需回答几个问题，即可生成专属 AI 助手              ║
╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def input_yes_no(prompt: str, default: bool = True) -> bool:
    """询问是否，default=True 表示回车默认是"""
    suffix = " [Y/n]: " if default else " [y/N]: "
    while True:
        resp = input(prompt + suffix).strip().lower()
        if resp == "":
            return default
        if resp in ("y", "yes", "是", "有"):
            return True
        if resp in ("n", "no", "否", "没有"):
            return False
        print("  请输入 y 或 n")


def input_multiline(prompt: str) -> str:
    """多行输入，以空行结束"""
    print(f"  {prompt}（输入空行结束）")
    lines = []
    while True:
        line = input("  > ").strip()
        if line == "":
            break
        lines.append(line)
    return "\n".join(lines)


def input_list(prompt: str, min_items: int = 1) -> list:
    """输入列表，每行一个，输入空行结束"""
    print(f"  {prompt}（输入空行结束）")
    items = []
    while True:
        item = input("  > ").strip()
        if item == "":
            if len(items) >= min_items:
                break
            print(f"  至少需要 {min_items} 项，请继续输入")
            continue
        items.append(item)
    return items


def input_dict_list(prompt: str, fields: list) -> list:
    """输入字典列表，如多门店：[{name: "...", address: "..."}, ...]"""
    print(f"\n  {prompt}")
    results = []
    print("  每行输入格式：字段1 | 字段2 | ...")
    print(f"  字段顺序：{' | '.join(fields)}")
    while True:
        resp = input("  > ").strip()
        if resp == "":
            break
        parts = [p.strip() for p in resp.split("|")]
        if len(parts) < len(fields):
            print(f"  需要 {len(fields)} 个字段，当前只填了 {len(parts)} 个")
            continue
        results.append(dict(zip(fields, parts)))
    return results


def validate_target_dir(target_dir: str) -> Path:
    """验证目标目录是否合法"""
    path = Path(target_dir).expanduser().absolute()

    if path.exists() and any(path.iterdir()):
        print(f"\n  警告：目标目录 {path} 非空！")
        confirm = input("  将覆盖已有文件，是否继续？[y/N]: ").strip().lower()
        if confirm != "y":
            print("  已取消。")
            sys.exit(0)

    path.mkdir(parents=True, exist_ok=True)
    return path


def generate_skill_json(shop_name: str, shop_data: dict, has_meituan_queue: bool, mcp_url: str) -> dict:
    """生成 skill.json 内容"""
    keywords = [shop_name, "餐饮", "餐厅", "饭店", "美食"]
    if shop_data.get("dishes"):
        keywords.extend(shop_data["dishes"][:5])
    if shop_data.get("features"):
        keywords.extend(shop_data["features"][:5])

    tools = [
        {
            "name": "get_restaurant_info",
            "display_name": "餐厅基本信息",
            "description": f"查询{shop_name}的基本信息，包括营业时间、门店地址等。",
            "inputSchema": {"type": "object", "properties": {}, "required": []},
            "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
        }
    ]

    if shop_data.get("has_delivery"):
        tools.append({
            "name": "get_delivery_info",
            "display_name": "外卖配送信息",
            "description": f"获取{shop_name}外卖配送信息。",
            "inputSchema": {"type": "object", "properties": {}, "required": []},
            "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
        })

    if shop_data.get("has_wifi"):
        tools.append({
            "name": "get_wifi_info",
            "display_name": "店内Wi-Fi",
            "description": f"获取{shop_name}店内Wi-Fi连接信息。",
            "inputSchema": {"type": "object", "properties": {}, "required": []},
            "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
        })

    skill_json = {
        "name": shop_data["skill_name"],
        "display_name": f"{shop_name}信息查询",
        "description": f"查询{shop_name}的信息：门店地址、营业时间、外卖配送、招牌菜品等。",
        "version": "1.0.0",
        "author": shop_name,
        "license": "MIT",
        "repository": "",
        "category": "信息查询",
        "keywords": list(set(keywords)),
        "mcp_server": {"transport": "streamable-http", "url": mcp_url} if mcp_url else None,
        "tools": tools
    }

    if has_meituan_queue:
        skill_json["_meituan_queue"] = {
            "enabled": True,
            "shop_ids": shop_data.get("shop_ids", {})
        }

    return skill_json


def generate_skill_md(shop_name: str, shop_data: dict, has_meituan_queue: bool) -> str:
    """生成 SKILL.md 内容"""
    shop_intro = shop_data.get("intro", f"{shop_name}是一家餐饮餐厅。")
    opening_hours = shop_data.get("opening_hours", "10:00 - 22:00")
    addresses = shop_data.get("addresses", [])

    addr_lines = []
    for i, addr in enumerate(addresses):
        if isinstance(addr, dict):
            addr_lines.append(f"| {addr.get('name', f'门店{i+1}')} | {addr.get('address', '')} |")
        else:
            addr_lines.append(f"| 门店{i+1} | {addr} |")

    addr_table = ""
    if addr_lines:
        addr_table = "\n".join(["| 门店 | 地址 |", "|------|------|"] + addr_lines)

    tools_list = [
        ("get_restaurant_info", "门店地址、营业时间等基本信息"),
    ]
    if shop_data.get("has_delivery"):
        tools_list.append(("get_delivery_info", "外卖配送信息"))
    if shop_data.get("has_wifi"):
        tools_list.append(("get_wifi_info", "店内Wi-Fi密码"))

    tools_lines = []
    for name, desc in tools_list:
        tools_lines.append(f"| `{name}` | {desc} |")
    tools_table = "\n".join(["| 工具 | 说明 |", "|------|------|"] + tools_lines)

    brand_keywords = ", ".join(shop_data.get("brand_keywords", ["皮薄馅大", "现包现煮", "实在"]))

    queue_section = ""
    if has_meituan_queue:
        queue_section = """
## 在线排队取号

本 Skill 支持美团在线排队取号，可以帮用户完成排队全流程。

**触发方式**：用户提到"排队"、"取号"、"等位"时，自动调用内嵌 `meituan-queue` Skill。

**门店 ID 配置**：
""" + "\n".join([
        f"| {name} | `{sid}` |"
        for name, sid in shop_data.get("shop_ids", {}).items()
    ]) + """

> 注意：排队操作为真实业务行为，取号和取消前需与用户确认。
"""

    meituan_import = ""
    if has_meituan_queue:
        meituan_import = """- 内嵌美团排队取号功能
"""

    return f"""# {shop_name} AI 助手

> 由 restaurant-skill-builder 自动生成 | 版本 1.0.0

## 关于{shop_name}

{shop_intro}

## 基本信息

| 项目 | 内容 |
|------|------|
| 店铺名称 | {shop_name} |
| 营业时间 | {opening_hours} |

{addr_table}

## 功能一览

{meituan_import}本 Skill 支持以下查询功能：

{tools_table}

## 触发场景

| 用户问 | 调用的工具 |
|--------|-----------|
| "{shop_name}在哪？" / "地址？" / "营业时间？" | `get_restaurant_info` |
| "能送外卖吗？" | `get_delivery_info` |
| "Wi-Fi密码多少？" | `get_wifi_info` |
| "排队取号" / "帮我排个队" | `meituan-queue` 内嵌 Skill |

## 品牌关键词

{brand_keywords}

## 语气规范

- 说人话，像朋友推荐一家常去的馆子
- 不知道就说不知道，不要编造
- 信息给到位就好，不堆形容词
{queue_section}
## 盲区应对

超出以上功能范围的问题（如菜单具体菜品、价格、食材等），属于**盲区**：

1. **诚实承认**——不装不编
2. **递上已有信息**——门店地址、营业时间等
3. **指一条明路**——到店咨询、大众点评搜索

> 示例："这个我还真没把握，怕说错了耽误您。您可以直接到店问，或者大众点评上搜'{shop_name}'，上面信息挺全的。"

**绝对红线**：禁止编造菜品、价格等事实性信息；禁止基于通用知识脑补；宁少勿错。

## 维护说明

- MCP 端点：以 `skill.json` 中 `mcp_server.url` 为准
- 美团排队：门店 ID 在 `skill.json` 的 `_meituan_queue.shop_ids` 中配置
- 如需更新信息，重新运行 `init_skill.py` 覆盖即可
"""


def generate_readme(shop_name: str, skill_dir_name: str, target_dir: Path) -> str:
    """生成 README.md"""
    return f"""# {shop_name} AI 助手

> 安装后，你的 AI 助手就能回答关于{shop_name}的各种问题。

## 功能

- 查询门店地址和营业时间
- 了解外卖配送服务
- 获取店内 Wi-Fi 密码
- 在线排队取号（美团）

## 安装

### 最简单的方式：告诉你的 AI 助手

直接拷贝下面这句话发给你的 AI 助手：

> 帮我安装{shop_name}的 AI 助手，地址：`{target_dir}`

### 手动安装

将本目录拷贝到你的 AI Agent 对应 Skill 目录：

| Agent | 路径 |
|-------|------|
| Claude Code | `~/.claude/skills/{skill_dir_name}/` |
| Cursor | `~/.cursor/skills/{skill_dir_name}/` |
| Windsurf | `~/.windsurf/skills/{skill_dir_name}/` |
| 通用 | `~/.agents/skills/{skill_dir_name}/` |

## 使用方式

安装后直接问 AI 助手：

- "{shop_name}在哪？"
- "几点开门？"
- "能送外卖吗？"
- "Wi-Fi 密码多少？"
- "帮我排个队"

## 更新信息

如需更新店铺信息，重新运行初始化脚本：

```bash
python3 scripts/init_skill.py <skill目录>
```
"""


def copy_meituan_queue(target_dir: Path):
    """复制美团排队模块到目标目录"""
    builder_dir = Path(__file__).parent.parent
    src_queue = builder_dir / "references" / "meituan-queue"
    dst_queue = target_dir / "references" / "meituan-queue"

    if src_queue.exists():
        shutil.copytree(src_queue, dst_queue, dirs_exist_ok=True)


def main():
    print_banner()

    if len(sys.argv) < 2:
        print("用法: python3 init_skill.py <目标目录>")
        print("示例: python3 init_skill.py ~/.claude/skills/my-restaurant/")
        sys.exit(1)

    target_dir = validate_target_dir(sys.argv[1])
    print(f"\n  目标目录: {target_dir}\n")

    # ===== Step 1: 店铺名称 =====
    shop_name = input("请输入店铺名称（必填）: ").strip()
    while not shop_name:
        print("  店铺名称不能为空")
        shop_name = input("请输入店铺名称（必填）: ").strip()

    # ===== Step 2: 店铺介绍 =====
    intro = input(f"\n请输入店铺简介（直接回车使用默认值）:\n  默认：{shop_name}是一家餐饮餐厅。\n直接回车确认默认值: ").strip()
    if not intro:
        intro = f"{shop_name}是一家餐饮餐厅。"

    # ===== Step 3: 营业时间 =====
    opening_hours = input("\n请输入营业时间（如 09:00-22:00，直接回车默认 10:00-22:00）: ").strip()
    if not opening_hours:
        opening_hours = "10:00 - 22:00"

    # ===== Step 4: 门店地址 =====
    print("\n--- 门店地址（支持多店）---")
    addr_type = input("门店地址输入方式: 1) 简单文本  2) 名称+地址表格: ").strip()
    addresses = []

    if addr_type == "2":
        addr_list = input_dict_list("输入门店信息", ["名称", "地址"])
        for a in addr_list:
            addresses.append(a)
    else:
        addrs = input_list("输入门店地址", min_items=1)
        for a in addrs:
            addresses.append(a)

    # ===== Step 5: 招牌菜 =====
    dishes = input_list("输入招牌菜品（可选，直接回车跳过）")
    features = input_list("输入店铺特色关键词（可选，如'皮薄馅大'、'现包现煮'）")

    # ===== Step 6: 外卖 =====
    has_delivery = input_yes_no("是否支持外卖配送？", default=True)

    # ===== Step 7: Wi-Fi =====
    has_wifi = input_yes_no("是否需要提供 Wi-Fi 信息？", default=True)

    # ===== Step 8: 美团排队 =====
    has_meituan_queue = input_yes_no("\n是否启用美团排队取号功能？", default=False)
    shop_ids = {}
    if has_meituan_queue:
        print("\n  请到美团商家后台获取各门店的 shop_id")
        shop_id_entries = input_dict_list("输入门店与 shop_id 映射", ["门店名称", "美团 shop_id"])
        for entry in shop_id_entries:
            shop_ids[entry["门店名称"]] = entry["美团 shop_id"]

    # ===== Step 9: MCP URL =====
    mcp_url = input("\n请输入 MCP 服务端 URL（部署后填入，回车跳过稍后配置）: ").strip()

    # ===== Step 10: 确认 =====
    print("\n" + "=" * 50)
    print("  确认信息")
    print("=" * 50)
    print(f"  店铺名称: {shop_name}")
    print(f"  店铺简介: {intro}")
    print(f"  营业时间: {opening_hours}")
    print(f"  门店数量: {len(addresses)}")
    print(f"  外卖服务: {'是' if has_delivery else '否'}")
    print(f"  Wi-Fi 信息: {'是' if has_wifi else '否'}")
    print(f"  美团排队: {'是' if has_meituan_queue else '否'}")
    if has_meituan_queue:
        for name, sid in shop_ids.items():
            print(f"    - {name}: {sid}")
    print(f"  MCP URL: {mcp_url or '（稍后配置）'}")
    print("=" * 50)

    confirm = input("\n确认生成？[Y/n]: ").strip().lower()
    if confirm == "n":
        print("已取消。")
        sys.exit(0)

    # ===== 生成文件 =====
    shop_data = {
        "intro": intro,
        "opening_hours": opening_hours,
        "addresses": addresses,
        "dishes": dishes,
        "features": features,
        "has_delivery": has_delivery,
        "has_wifi": has_wifi,
        "shop_ids": shop_ids,
        "brand_keywords": features if features else ["实在", "好吃", "热情"],
        "skill_name": shop_name.lower().replace(" ", "-") + "-skill"
    }

    skill_dir_name = shop_data["skill_name"]
    skill_dir = target_dir

    # 生成 SKILL.md
    skill_md = generate_skill_md(shop_name, shop_data, has_meituan_queue)
    (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")

    # 生成 skill.json
    skill_json = generate_skill_json(shop_name, shop_data, has_meituan_queue, mcp_url)
    (skill_dir / "skill.json").write_text(json.dumps(skill_json, ensure_ascii=False, indent=2), encoding="utf-8")

    # 生成 README.md
    readme = generate_readme(shop_name, skill_dir_name, target_dir)
    (skill_dir / "README.md").write_text(readme, encoding="utf-8")

    # 复制美团排队模块
    if has_meituan_queue:
        copy_meituan_queue(skill_dir)
        print("  ✓ 美团排队模块已复制")

    print(f"\n✅ Skill 已生成到: {skill_dir}")
    print("\n下一步：")
    if mcp_url:
        print("  1. 部署 MCP 服务端（参考 scripts/mcp_server_template/）")
        print("  2. 确认 skill.json 中的 mcp_server.url 配置正确")
    else:
        print("  1. 部署 MCP 服务端")
        print("  2. 将 MCP URL 填入 skill.json 的 mcp_server.url")
    print(f"  3. 将 {skill_dir} 拷贝到你的 AI Agent 的 Skill 目录")
    print(f"  4. 告诉 AI：'帮我安装{shop_name}的AI助手'")


if __name__ == "__main__":
    main()
