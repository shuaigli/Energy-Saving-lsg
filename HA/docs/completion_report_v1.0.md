# 完成度检查报告 — V1.0

- 检查日期：2026-08-04
- 检查依据：《智慧小店 AI 省电省水系统 需求文档 PRD v2.0》《技术文档 v2.0》
- 结论：**Demo/MVP 级完成度**，单店 AI 省电省水闭环已跑通；云端平台（M5）未实现

## 一、功能模块完成度

| 模块 | 需求 | 状态 | 说明 / 代码位置 |
|---|---|---|---|
| M1 数据采集与治理 | F1.1 用电采集 | ⚠️ 已实现未接线 | `backend/app/collector/service.py` 完整（MQTT 订阅→适配器解析→批量写 InfluxDB），但 `app/__init__.py` lifespan 仅启动 DeviceScheduler，**未调用 `collector.start()`** |
| | F1.2 用水采集 | ⚠️ 同上 | `collector` 已支持 water/environment 主题 |
| M2 AI 大脑 | F2.1 预测模型 | ✅ | `predictor/inference.py` ONNX(LSTM)+pickle(LightGBM) 加权集成；`trainer.py` 训练流程完整；模型文件已附 |
| | F2.2 优化引擎 | ✅ | `optimizer/solver.py` CVXPY 凸优化（CLARABEL→OSQP），失败降级贪心 |
| | F2.3 策略套餐 | ✅ | `config/strategies.yaml` 三套策略，`optimizer/strategies.py` 加载 |
| | F2.4 异常检测 | ✅ | `anomaly/detector.py` 3σ 偏离 + 漏水检测；`alerter.py` 企微/钉钉推送 |
| | F2.5 自评估/迭代 | ⚠️ 部分 | `predictor/model_registry.py` 有版本注册/灰度/回滚，但**未接入推理引擎加载路径** |
| M3 控制执行 | F3.1 策略一键执行 | ⚠️ | `controller/ha_client.py` + `device_scheduler.py` 已实现；依赖 `live` 模式 + 真实 HA 实例 |
| | F3.2 调度计划自动执行 | ⚠️ | APScheduler 每日 02:00 触发 预测→优化→下发；仅 live 模式真正下发 |
| | F3.3 人工覆盖/暂停 | ❌ | 无对应 API（routes 中无 strategy pause / manual override 端点） |
| | F3.4 执行反馈闭环 | ❌ | 无实际执行效果采集回写 InfluxDB 的逻辑 |
| M4 可视化与报告 | F4.1-F4.5 | ⚠️ 部分 | `reporter/service.py` 日报/周报/月报已实现但**数据为内置模拟值**（未查真实 DB）；两前端各 6 页面齐全；多店看板未实现 |
| M5 云端平台 | F5.1-F5.4 | ❌ **未实现** | 无云端训练、OTA 下发、多店汇聚、运营后台（对应技术文档 Phase 2） |

## 二、PRD 验收标准对照

| 验收项 | 状态 | 说明 |
|---|---|---|
| AC-01 预测模型上线（每日 02:00 推理） | ✅ | ONNX 模型 + `device_scheduler` 每日 02:00 cron 已配置 |
| AC-02 策略套餐生成（每日 3 套） | ✅ | `optimize/compare` 端点可生成三套并对比 |
| AC-03 策略一键执行（30s 内动作） | ⚠️ | 需 `live` 模式 + 真实 HA，未在模拟环境验证 |
| AC-04 省电省水日报推送 | ⚠️ | 报告可生成；webhook 推送默认关闭、无定时任务 |
| AC-05 异常检测告警（2σ，5min） | ⚠️ | 检测器已实现；基线更新需显式调用；告警冷却/升级逻辑存在但 webhook 默认关闭 |
| AC-06 云端训练下发（每周 OTA） | ❌ | 未实现（本地 `train_models.py` 仅为训练脚本） |
| AC-07 模型回滚 | ⚠️ | `model_registry.rollback()` 已实现，未接入推理加载 |
| AC-08~12 运营效果（省电 20%/省水 15%/MAPE≤8%/可用性/执行成功率） | ⏸️ | 需真实硬件与试点部署验证，代码无法直接判定 |

## 三、技术选型落地情况（对照技术文档 v2.0）

| 选型 | 状态 | 说明 |
|---|---|---|
| Python + ONNX Runtime 边缘推理 | ✅ | `predictor/inference.py` |
| CVXPY + HiGHS 优化求解 | ⚠️ | 实际用 CLARABEL→OSQP（HiGHS 需另装）；Demo 级够用 |
| LSTM+Attention（电）/ LightGBM（水） | ✅ | 双模型集成，权重 0.6/0.4 |
| HomeAssistant REST API 控制 | ✅ | `controller/ha_client.py` |
| Zigbee 设备适配（涂鸦/Aqara） | ✅ | `collector/adapters.py` |
| InfluxDB 2.x / Mosquitto MQTT | ✅ | compose 编排 + `common/db.py`、`common/mqtt.py` |
| 企微/钉钉 Webhook 日报/告警 | ⚠️ | 已实现，默认关闭 |
| 云端训练 / 模型 OTA | ❌ | 未实现 |

## 四、工程与技术债清单

1. `DataCollector` 未在应用启动时拉起（`app/__init__.py` lifespan）
2. WebSocket 管理器（`api/websocket.py`）无路由注册，前端无法实时推送
3. `ModelRegistry` 未接入 `inference_engine` 的模型加载路径
4. `backend/tests/` 为空，无任何测试
5. 报告与 dashboard 部分数据为硬编码模拟值，未接真实 InfluxDB 查询
6. `seed_influxdb.py` 依赖 `mock_data_1min.parquet`（需先运行 `generate_mock_data.py` 生成）
7. 前端图表数据部分硬编码（如 Dashboard 优化前后曲线）
8. 设备→HA 实体映射硬编码在 `device_scheduler._get_ha_entity()`，新增设备需改代码
9. `safety.request_confirmation` 为 5s 同步等待，生产应接 MQTT/WebSocket 异步确认
10. `models/lstm_model.onnx.data` 为推理外部数据文件（正常产物，需随模型发布）

## 五、实施路线对照（技术文档 v2.0）

| 阶段 | 对应状态 |
|---|---|
| Phase 0 硬件 PoC | ✅ 已完成（代码层） |
| Phase 1 AI 闭环 MVP | ✅ 基本完成（单店闭环），少量未接线项 |
| Phase 2 多店+云端 | ❌ 未开始 |
| Phase 3 规模化 | ❌ 未开始 |

**V1.0 定位**：Phase 1 交付态（AI 闭环 MVP），代码可运行、可演示；云端化是明确的下一阶段工作。
