FROM python:3.11-slim

WORKDIR /app

# 使用国内镜像源加速
RUN sed -i 's/deb.debian.org/mirrors.tencent.com/g' /etc/apt/sources.list.d/debian.sources 2>/dev/null; \
    apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ libglpk-dev coinor-cbc curl \
    && rm -rf /var/lib/apt/lists/*

# 使用国内 pip 镜像（清华，稳）+ 大文件传输超时重试
ENV PIP_DEFAULT_TIMEOUT=300 \
    PIP_RETRIES=10
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple && \
    pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn

# 复制依赖文件并安装。容器网络对大包偶发 BrokenPipe，用重试循环：已装包会跳过，直到全部完成
COPY backend/requirements.txt .
RUN for i in 1 2 3 4 5; do \
        echo "=== pip install 第 $i 次尝试 ==="; \
        pip install --no-cache-dir -r requirements.txt && break; \
        echo "第 $i 次失败，重试..."; \
    done && \
    pip check || echo "pip check 警告（非致命）"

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
