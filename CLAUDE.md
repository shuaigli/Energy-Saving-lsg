# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# 项目概览

本项目是「智慧小店 AI 省电省水系统」：面向小微商业（奶茶店/便利店/小餐饮）的 AI 节能闭环系统，同时覆盖**电**与**水**两大能耗介质。核心闭环为「AI 分析数据 → 出方案 → 控设备」。

仓库布局：
- `需求文档/` — 需求与设计文档（PRD v2.0、PRD v1.0、技术文档 v2.0、架构图）。文档即产品事实来源。
- `HA/` — **全部代码**（已解压入库）。版本 v1.0.0，完成度见 `HA/docs/completion_report_v1.0.md`。
- `HA-project.tar.gz` — 代码发布压缩包（磁盘保留，不入 git）。

> 以下路径均指 `HA/` 目录。开发前先读 `HA/README.md`（快速开始）与 `HA/docs/completion_report_v1.0.md`（完成度与已知限制）。

# 常用命令

## 启动（Docker Compose，推荐）

在 `HA/` 下：

```bash
docker compose up --build          # 构建并启动全部服务
docker compose up influxdb mosquitto redis   # 仅启动基础设施
docker compose logs -f backend     # 跟踪后端日志
```

Compose 编排 6 个服务：`influxdb`(8086)、`mosquitto`(1883/9001)、`redis`(6379)、`backend`(8000)、`frontend`(3000)、`frontend-v2`(3001)。后端启动前会等待 influxdb/mosquitto/redis 健康检查通过。

## 本地开发（不经 Docker）

```bash
# 后端 (Python 3.11)
cd backend && pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000   # 必须从 backend/ 目录运行（依赖相对导入）

# 前端 v1 / v2 (Vite + React + Tailwind)
cd frontend && npm install && npm run dev    # 或 pnpm（有 pnpm-lock.yaml）
cd frontend-v2 && npm install && npm run dev
```

## 脚本（Python，从 `HA/` 根目录运行）

```bash
python scripts/generate_mock_data.py   # 生成 14 天模拟用电/用水数据 → data/mock/
python scripts/seed_influxdb.py        # 将模拟数据导入 InfluxDB
python scripts/train_models.py         # 训练 LSTM+LightGBM 模型 → data/models/
```

> ⚠️ `seed_influxdb.py` 依赖 `data/mock/mock_data_1min.parquet`，该文件**未**包含在 tar 包内（只有小时级 csv/json）。需先运行 `generate_mock_data.py` 生成。

## 测试

`backend/tests/` 目前为**空目录，没有任何测试**。尚无 lint/format 工具配置。

# 系统架构

「云端训练 + 边缘推理 + HA 自动控制」混合架构。当前代码为**单机/边缘侧完整闭环**（采集→预测→优化→控制→报告），云端训练部分尚未实现（`train_models.py` 为本地训练脚本）。

## 核心数据流

```
设备(MQTT) → collector 采集 → InfluxDB → predictor 预测24h → optimizer 优化求解
    → controller (HA REST API) 执行 → 效果反馈 → anomaly 异常检测 → reporter 报告
```

## 后端模块（`backend/app/`）

FastAPI 应用，路由挂载于 `/api/v1`（见 `main.py`）。核心模块：

| 模块 | 职责 | 关键文件 |
|---|---|---|
| `api/` | 路由、Pydantic 请求/响应模型、WebSocket | `routes.py`、`schemas.py` |
| `collector/` | MQTT 订阅 → 设备协议解析 → 批量写入 InfluxDB | `service.py`、`adapters.py` |
| `predictor/` | 24h 预测：ONNX(LSTM) + Pickle(LightGBM) 加权集成 | `service.py`、`inference.py`、`lstm_model.py`、`lgbm_model.py`、`trainer.py` |
| `optimizer/` | CVXPY 约束优化求解、三套策略定义 | `solver.py`、`constraints.py`、`strategies.py` |
| `controller/` | HA 设备控制、水阀安全、每日调度执行器 | `ha_client.py`、`service.py`、`safety.py`、`valve_controller.py`、`device_scheduler.py` |
| `anomaly/` | 3σ 偏离基线检测、漏水检测、告警 | `detector.py`、`alerter.py` |
| `reporter/` | 省电省水报告生成 | `service.py`、`templates.py` |
| `common/` | InfluxDB 连接、MQTT 客户端、日志 | `db.py`、`mqtt.py`、`logger.py` |

**关键模式**：所有服务模块在模块级导出**全局单例**（`prediction_service`、`optimization_service`、`control_service`、`anomaly_detector`、`ha_client`、`safety_manager`、`db`、`mqtt_client`），其他模块直接 import 使用。新增服务遵循同样的单例模式。

> ⚠️ `DataCollector`（`collector/service.py`）已实现但**未在应用启动时拉起**——`app/__init__.py` 的 lifespan 只启动了 `DeviceScheduler`。若需真实设备数据采集，需在 lifespan 中显式调用 `collector.start()`。

# 控制模式与安全（三阶段上线）

控制模式由 `settings.yaml` 的 `control_mode` / 环境变量 `CONTROL_MODE` 决定：

- `simulate`（默认）— 只做预测+优化，**不下发**任何控制指令
- `dry_run` — 仅验证与 HA 的通信，不执行
- `live` — 真实下发控制（`DeviceScheduler._execute_plan`）

设备→HA 实体映射硬编码在 `device_scheduler._get_ha_entity()`（如 `ice_maker_01`→`switch.ice_maker_01`、`ac_01`→`climate.ac_01`）。HA 控制经 REST API：`POST /api/services/{domain}/turn_on|turn_off`、`POST /api/services/climate/set_temperature`。

**水阀三层安全机制**（`controller/safety.py`，配置见 `config/valve_whitelist.yaml`）：
1. 白名单校验（未注册水阀默认拒绝）
2. 双重确认（`request_confirmation`，当前为 5s 同步等待，生产应接 MQTT/WebSocket）
3. 漏水自动断水（流量 > 0.5 m³/h 且持续 > 10min 自动关阀）

# 预测与优化

**预测**：`predictor/inference.py` 的 `ONNXInferenceEngine` 加载 `data/models/` 下预训练模型（`lstm_model.onnx` + `lgbm_model.pkl` + `scaler_params.npz`），输出 0.6×LSTM + 0.4×LightGBM 加权集成结果。模型未就绪时自动降级为模拟预测（`prediction_service` 内置日间用电曲线模板）。

**优化**：`optimizer/solver.py` 用 CVXPY 建凸优化问题（决策变量 = 设备×24h 功率），目标为最小化峰谷电价电费 + 舒适度惩罚，求解器尝试 CLARABEL→OSQP，失败则降级贪心算法（按目标省电百分比整体降功率）。

**三套策略**（`config/strategies.yaml`，`optimizer/strategies.py` 加载）：
- `extreme_saving` 极致省电（目标省电 25%/省水 20%，舒适权重 0.1）
- `balanced` 平衡推荐·默认（18%/12%，权重 0.5）
- `comfort_first` 舒适优先（10%/5%，权重 0.9）

# 配置体系

配置由 `backend/app/config.py` 的 `Settings` 类聚合，**YAML 为源 + 环境变量可覆盖**（pydantic-settings）。`settings.yaml` 的 `devices_config`/`strategies_config`/`safety_config` 分别指向其他 YAML：

- `config/settings.yaml` — 全局：控制模式、InfluxDB/MQTT/Redis/HA 连接、电价水价、预测/优化/异常阈值、调度 cron（每日 02:00）
- `config/devices.yaml` — 设备清单（额定功率、HA 实体映射、MQTT 主题、约束：制冰量/温度范围/营业时段）
- `config/strategies.yaml` — 三套策略参数
- `config/valve_whitelist.yaml` — 水阀安全白名单、防长流、漏水、紧急关阀触发

Docker Compose 中 InfluxDB 初始 token/bucket 等由 `.env` 提供（默认 dev 值，见 `.env.example`）。**开发/演示勿改 .env 为真实凭据**。

# 前端

两个同构 Vite + React 18 + Tailwind + ECharts 应用（路由页面相同：Dashboard/Devices/Prediction/Strategy/Reports/Alerts，`src/services/api.js` 调用后端 `/api/v1`）：
- `frontend/` — 浅色简约风（端口 3000）
- `frontend-v2/` — 科技大屏风（端口 3001）

两者仅视觉主题不同。Dockerfile 用 `npm install`（pnpm-lock 仅供本地 `pnpm install` 使用）。

# 数据模型（InfluxDB bucket: `energy_data`）

- `power`：tags(device_id, store_id)，fields watts/voltage/current，1min
- `water`：tags(device_id, store_id)，fields liters/flow_rate/total_liters
- `environment`：tags(device_id, store_id)，fields temperature/humidity

写入见 `common/db.py`（`write_power`/`write_water`/`write_batch`），查询返回 DataFrame（`get_device_power_history` 等）。

# 沟通规则（硬性约束）

- **请始终使用中文回复**，代码注释和解释也使用中文，除非用户明确要求英文。
- **绝不**在生产环境执行 `DROP`/`TRUNCATE` 或 `DELETE` 等危险操作。
- **绝不**将 API 密钥、密码等秘钥硬编码在代码中（`.env` 只放开发默认值）。
- **绝不**在未获得明确确认时，修改当前任务范围外的文件。
- 在提出修改建议时，请提供代码示例或对比。
- 对不确定的事情，要主动提问，不要猜测。
