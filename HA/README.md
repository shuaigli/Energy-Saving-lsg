# 智慧小店 AI 省电省水系统

面向小微商业（奶茶店/便利店/小餐饮）的 AI 节能闭环系统，同时覆盖**电**与**水**两大能耗介质。核心闭环：**AI 分析数据 → 出方案 → 控设备**。

- 版本：v1.0.0
- 架构：云端训练 + 边缘推理 + HomeAssistant 自动控制

> 本目录为**代码仓库**；产品需求与设计文档见仓库根的 `需求文档/`。

## 核心特性

- **AI 预测**：LSTM+Attention 与 LightGBM 加权集成，预测未来 24h 逐时功率/水量（0.6 / 0.4）
- **约束优化**：CVXPY 凸优化求解设备调度方案，最小化峰谷电价电费 + 水费；求解失败自动降级贪心算法
- **三套策略**：极致省电 / 平衡推荐（默认）/ 舒适优先，参数化配置
- **HA 自动控制**：经 HomeAssistant REST API 下发到插座/空调/水阀，控制模式三阶段（simulate → dry_run → live）
- **水阀三层安全**：白名单校验 + 动作前双重确认 + 漏水自动断水
- **异常检测**：3σ 基线偏离 + 漏水识别（流量 > 0.5m³/h 且持续 > 10min），企微/钉钉告警
- **省电省水报告**：日报/周报/月报，含"省了 X 杯奶茶"等值换算
- **双前端**：`frontend`（浅色简约风）与 `frontend-v2`（科技大屏风）

## 系统架构

```
设备(Zigbee/WiFi) → MQTT → collector采集 → InfluxDB ─┐
                                                      ├→ predictor预测24h → optimizer优化求解
HA REST API ← controller执行 ← device_scheduler调度 ←┘
     │
     ├→ anomaly异常检测 → alerter告警推送(企微/钉钉)
     └→ reporter报告生成
```

- **云端 AI 平台**（规划中，M5）：模型训练/OTA 下发/多店管理 — 尚未实现
- **边缘节点**：本代码库（单机全链路 Demo），可运行于树莓派 4B 或 x86
- **设备层**：智能插座 / 空调伴侣 / 水阀 / 温湿度传感器，设备抽象为 MQTT 实体

## 快速开始

### Docker Compose（推荐）

```bash
cp .env.example .env      # 可选：修改默认配置
docker compose up --build
```

启动后访问：

| 服务 | 地址 |
|---|---|
| 后端 API | http://localhost:8000 |
| API 文档 (Swagger) | http://localhost:8000/docs |
| 前端 v1 | http://localhost:3000 |
| 前端 v2 | http://localhost:3001 |
| InfluxDB | http://localhost:8086 |

> 默认 `control_mode=simulate`：系统执行预测与优化，但**不下发任何控制指令**，可放心演示。

### 本地开发（不经 Docker）

```bash
# 后端（Python 3.11）
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000    # 必须在 backend/ 目录下运行

# 前端 v1 / v2
cd frontend && npm install && npm run dev    # 或 pnpm install
cd frontend-v2 && npm install && npm run dev
```

## 数据与模型脚本（在 `HA/` 根目录运行）

```bash
python scripts/generate_mock_data.py   # 生成 14 天模拟用电/用水数据 → data/mock/
python scripts/seed_influxdb.py        # 将模拟数据导入 InfluxDB（需先生成 1min parquet）
python scripts/train_models.py         # 训练 LSTM+LightGBM 模型 → data/models/
```

> `data/models/` 已附带预训练模型，`docker compose up` 即可直接体验预测/优化，无需重新训练。

## 三阶段控制模式

由 `config/settings.yaml` 的 `control_mode` 或环境变量 `CONTROL_MODE` 决定：

| 模式 | 行为 |
|---|---|
| `simulate`（默认） | 只做预测 + 优化，**不下发**任何控制指令 |
| `dry_run` | 验证与 HomeAssistant 通信是否正常，不执行 |
| `live` | 真实下发控制指令（需配置 `HA_BASE_URL` 与 `HA_ACCESS_TOKEN`） |

## 目录结构

```
HA/
├── backend/               # FastAPI 后端（Python 3.11）
│   ├── app/
│   │   ├── api/           # 路由、请求/响应模型、WebSocket
│   │   ├── collector/     # MQTT 采集 → 协议解析 → InfluxDB
│   │   ├── predictor/     # LSTM+LightGBM 预测、训练、模型注册
│   │   ├── optimizer/     # CVXPY 求解、约束、策略
│   │   ├── controller/    # HA 控制、设备调度、水阀安全
│   │   ├── anomaly/       # 3σ 异常检测、告警推送
│   │   ├── reporter/      # 省电省水报告
│   │   └── common/        # InfluxDB/MQTT/日志
│   └── tests/             # （空，待补充）
├── frontend/              # 前端 v1：Vite + React + Tailwind + ECharts
├── frontend-v2/           # 前端 v2：科技大屏风
├── config/                # 全局配置 / 设备 / 策略 / 水阀安全（YAML）
├── data/
│   ├── models/            # 预训练模型（ONNX + pickle + scaler）
│   └── mock/              # 模拟数据
├── scripts/               # 数据生成、入库、模型训练
└── docs/                  # 技术文档（竞品分析等）
```

## 已知限制（V1.0）

- **云端平台（M5）未实现**：模型 OTA 下发、多店管理后台、云端训练流水线属于下一阶段（技术文档 Phase 2）
- **测试为空**：`backend/tests/` 尚无测试用例
- **部分模块未接线**：数据采集器 `DataCollector`、WebSocket 管理器、模型注册表 `ModelRegistry` 代码已实现，但尚未在应用启动时挂载/接入
- **报告与仪表盘**部分数据为内置模拟值（未查真实时序库）
- **告警推送**默认关闭（webhook 需在 `settings.yaml` 配置）
- **模拟数据**：`seed_influxdb.py` 依赖 1 分钟粒度 parquet，需先运行 `generate_mock_data.py` 生成

完整状态与验收对照见 `docs/completion_report_v1.0.md`。
