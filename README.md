# 小生鲜超市防收银员监守自盗系统（原型）

这是一个可落地的**收银风控原型系统**，用于识别以下高风险行为：

- 未扫码直接放行（数量与金额不匹配）
- 频繁取消、反复重扫
- 大额折扣、异常改价
- 班次末尾异常退款
- 同一会员/手机号高频“人情单”

## 功能概览

1. **交易事件采集**：接收 POS 上传的交易事件。
2. **规则风控引擎**：对每笔小票实时打分并触发告警。
3. **日结巡检报表**：按收银员输出风险摘要。

## 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

服务默认运行在 `http://127.0.0.1:8000`。

## API 示例

### 1) 上报交易

```bash
curl -X POST http://127.0.0.1:8000/events \
  -H 'Content-Type: application/json' \
  -d '{
    "store_id":"S001",
    "cashier_id":"C023",
    "ticket_id":"T20260514001",
    "timestamp":"2026-05-14T09:21:30Z",
    "items":[
      {"sku":"apple_fuji","qty":2,"scan_qty":1,"unit_price":6.5,"discount_rate":0.0},
      {"sku":"beef_250g","qty":1,"scan_qty":1,"unit_price":18.0,"discount_rate":0.45}
    ],
    "void_count":3,
    "rescan_count":2,
    "refund_amount":0,
    "member_id":"M888"
  }'
```

### 2) 查询风险列表

```bash
curl 'http://127.0.0.1:8000/alerts?cashier_id=C023'
```

## 规则说明（可配置）

- **R1 漏扫风险**：`sum(qty - scan_qty) >= 1`。
- **R2 异常取消/重扫**：`void_count + rescan_count >= 4`。
- **R3 超阈值折扣**：任一商品 `discount_rate >= 0.35`。
- **R4 班次末尾退款**：退款金额超过阈值，且发生在收班前 30 分钟。
- **R5 会员高频绑定**：同一 cashier 与同一 member 在短窗口内高频出现。

## 生产化建议

- 接入摄像头与小票时间戳对齐（人货单一致性）
- 增加“称重商品重量偏差”校验
- 告警分级：提示/复核/锁机
- 与排班系统联动，按班次核算异常率

> 注意：本项目为演示原型，不包含人脸识别等敏感能力。
