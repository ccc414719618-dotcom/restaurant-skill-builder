# 美团排队取号模块

> 本模块为店家创建的 Skill 提供美团在线排队取号功能。
> 店家需要将自己的美团 shop_id 填入 `skill.json` 的 `_meituan_queue.shop_ids` 字段。

## 触发条件

当用户提到以下关键词时，**必须**调用本模块：
- "排队"、"取号"、"等位"
- "帮我排个队"、"帮我取个号"
- "查询排队订单"、"取消排队"

## 使用流程

1. `index` — 查询门店排队状态和可选桌型
2. 跟用户确认桌型和人数
3. `take_number` — 取号
4. `order_detail` — 查询排队进度
5. `order_cancel` — 取消排队

## 鉴权

首次使用需要店家完成美团账号授权。Token 通过环境变量 `MT_QUEUE_TOKEN` 传入。

## 门店 ID 配置

在生成的 `skill.json` 中找到 `_meituan_queue.shop_ids`：

```json
{
  "_meituan_queue": {
    "enabled": true,
    "shop_ids": {
      "总店": "你的美团shop_id",
      "分店": "你的美团shop_id"
    }
  }
}
```

将 `shop_id` 替换为你的门店在美团开放平台的真实 ID。

## 脚本调用

```bash
python3 references/meituan-queue/scripts/mt_queue.py <command> <shop_id> [options]
```

详细用法参考：[美团排队取号文档](https://github.com/JinGuYuan/jinguyuan-dumpling-skill)
