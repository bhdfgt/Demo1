# 迷你订单算价与优惠券服务需求文档（SPEC）

## 1. 业务背景
电商结算页提供订单价格试算和正式下单核销优惠券能力，用于计算用户实际应付金额。

## 2. 业务规则
1. **满减活动**：订单原始金额满 100 元减 20 元。
2. **VIP 折扣**：VIP 用户额外享受 9 折优惠。
3. **优惠券抵扣**：下单或试算时可选填 1 张优惠码，优惠券分为 10 元、30 元等面额：
   - 优惠码不存在时，应返回错误（`404`）。
   - 已使用的优惠码不能再次使用，应返回冲突错误（`409`）。
   - 已过期的优惠码不能使用，应返回错误（`400`）。
   - 每个优惠码仅可成功核销 1 次。
4. **实付保底规则**：叠加所有优惠后，最终实付金额（`final_amount`）最低为 `0.01` 元，不允许出现 0 元或负数。
5. **金额合法性**：商品原始金额 `amount` 必须大于 `0`。

## 3. 接口定义

### 3.1 健康检查
- `GET /health`
- 返回：`200 OK`，`{"status": "ok"}`

### 3.2 查询优惠券状态
- `GET /api/coupons/{code}`
- 返回：`200 OK`
  ```json
  {
    "code": "SAVE10",
    "discount_amount": 10.0,
    "used": false,
    "expired": false
  }
  ```
- 若优惠码不存在，返回 `404`。

### 3.3 价格试算
- `POST /api/price/calculate`
- 请求体：
  ```json
  {
    "amount": 120.0,
    "is_vip": false,
    "coupon_code": "SAVE10"
  }
  ```
  - `amount` (float, 必填)：商品原始金额
  - `is_vip` (bool, 可选，默认 `false`)：是否 VIP 用户
  - `coupon_code` (string | null, 可选)：优惠码
- 响应体（`200 OK`）：
  ```json
  {
    "original_amount": 120.0,
    "full_reduction": 20.0,
    "vip_discount": 0.0,
    "coupon_discount": 10.0,
    "final_amount": 90.0,
    "coupon_code": "SAVE10"
  }
  ```

### 3.4 正式下单（并核销优惠券）
- `POST /api/orders`
- 请求体：
  ```json
  {
    "user_id": "user_001",
    "amount": 120.0,
    "is_vip": false,
    "coupon_code": "SAVE10"
  }
  ```
  - `user_id` (string, 必填)：下单用户 ID
  - 其余字段同价格试算接口
- 响应体（`201 Created`）：包含 `order_id`、`user_id` 及价格明细。

## 4. 内置测试数据（初始优惠券）
| 优惠码 | 面额 | 初始是否已使用 | 是否已过期 |
| :--- | :--- | :--- | :--- |
| `SAVE10` | 10.0 元 | 否 | 否 |
| `SAVE30` | 30.0 元 | 否 | 否 |
| `USED10` | 10.0 元 | 是 | 否 |
| `EXPIRED10` | 10.0 元 | 否 | 是 |

## 5. 不在本次范围
- 支付网关扣款与退款流程
- 压力测试与高并发性能指标
