# ============================================
# 短视频AI智能体 - 前端 Dockerfile
# 两阶段构建：先编译 Vue 项目，再用 Nginx 托管静态文件
# ============================================

# ==================== 第一阶段：构建 ====================
FROM node:20-alpine AS builder

# 设置工作目录
WORKDIR /app

# 先复制依赖描述文件，利用缓存层加速构建
COPY package.json package-lock.json* ./

# 安装依赖（npm ci 优于 npm install，确保一致性）
RUN npm install

# 复制源代码和配置文件
COPY . .

# 执行生产构建，输出到 dist/ 目录
RUN npm run build

# ==================== 第二阶段：运行 ====================
FROM nginx:alpine AS production

# 删除 Nginx 默认配置
RUN rm /etc/nginx/conf.d/default.conf

# 从构建阶段复制打包产物到 Nginx 静态资源目录
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制自定义 Nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 暴露 HTTP 端口
EXPOSE 80

# Nginx 前台运行（Docker 要求前台进程）
CMD ["nginx", "-g", "daemon off;"]
