FROM python:3.11-slim

WORKDIR /app

# 使用国内镜像源加速
RUN sed -i 's/deb.debian.org/mirrors.tencent.com/g' /etc/apt/sources.list.d/debian.sources 2>/dev/null; \
    apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ libglpk-dev coinor-cbc curl \
    && rm -rf /var/lib/apt/lists/*

# 配置 pip 国内镜像
RUN pip config set global.index-url https://mirrors.tencent.com/pypi/simple

# 复制依赖文件并安装
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY backend/app/ ./app/

# 复制配置文件
COPY config/ ./config/

# 创建数据目录
RUN mkdir -p /app/data/models /app/data/mock /app/data/reports

# 复制预训练模型和模拟数据
COPY data/models/ ./data/models/
COPY data/mock/ ./data/mock/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
