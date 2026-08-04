FROM node:22-alpine

WORKDIR /app

# 复制依赖文件
COPY package.json ./

# 使用 npm 安装 (避免 pnpm 的 supply-chain 策略问题)；配置国内镜像源
RUN npm config set registry https://registry.npmmirror.com && \
    npm install

# 复制源码
COPY . .

# 构建
RUN npm run build

EXPOSE 3000

CMD ["npx", "vite", "preview", "--host", "0.0.0.0", "--port", "3000"]
