# AI 测试双轨实战练手库（AI Testing Lab）

本仓库用于按 4 周双轨路线边学边练 **AI 赋能软件测试（AI for Testing）** 与 **测试 AI 系统本身（Testing for AI）**。

## 目录结构

```text
.
├── pyproject.toml                   # Python 依赖与 pytest 配置
├── prompts/
│   └── test_case_design.md          # 你的专业测试用例设计 Prompt 模板
└── week1_api_testing/               # 第 1 周：AI 辅助用例设计与接口自动化
    ├── SPEC.md                      # 需求与接口文档（含真实业务歧义）
    ├── app.py                       # 迷你订单算价与优惠券 FastAPI 服务
    └── tests/
        └── test_pricing_starter.py  # 入门示例测试（pytest + TestClient）
```

## 快速开始

### 1. 运行入门测试
```bash
pytest
```

### 2. 启动本地被测 API 服务（可选）
```bash
uvicorn week1_api_testing.app:app --reload --port 8000
```
启动后可访问：
- 健康检查：`GET http://localhost:8000/health`
- 自动生成的 OpenAPI 文档：`http://localhost:8000/docs`

---

## 第 1 周实战任务

1. **用你的 Prompt 审需求 + 设计用例**
   打开 `prompts/test_case_design.md` 和 `week1_api_testing/SPEC.md`，把两者一起发给 AI，观察 AI 是否能识别出需求歧义，并生成覆盖正向、边界、异常与资损场景的测试用例表。
2. **把用例转成 `pytest` 自动化测试**
   在 `week1_api_testing/tests/` 下新建 `test_pricing_cases.py`，参考 `test_pricing_starter.py` 的写法，把设计好的关键用例（尤其是 P0/P1）写成自动化测试并运行 `pytest`。
3. **抓出隐藏 Bug 并修复回归**
   `week1_api_testing/app.py` 中隐藏了 **3 个常见的线上业务 Bug**。跑红用例确认问题后，尝试修复代码并重新运行 `pytest` 验证全部通过！
