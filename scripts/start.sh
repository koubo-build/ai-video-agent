#!/bin/bash
# ============================================
# 短视频AI智能体 - 一键启动脚本
# 用法: bash scripts/start.sh
# ============================================

set -e

# ==================== 颜色定义 ====================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # 恢复默认颜色

# ==================== 工具函数 ====================

# 打印带颜色的信息
print_info() {
    echo -e "${BLUE}[信息]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[成功]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[警告]${NC} $1"
}

print_error() {
    echo -e "${RED}[错误]${NC} $1"
}

print_step() {
    echo -e "\n${CYAN}${BOLD}▶ $1${NC}"
}

# ==================== 横幅 ====================
echo -e "${BOLD}${CYAN}"
echo "╔══════════════════════════════════════════╗"
echo "║    短视频AI智能体 - 一键启动脚本        ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${NC}"

# ==================== 步骤1: 检查 Docker ====================
print_step "检查 Docker 环境..."

if ! command -v docker &> /dev/null; then
    print_error "未检测到 Docker，请先安装 Docker"
    print_info "安装指南: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! docker info &> /dev/null; then
    print_error "Docker 守护进程未运行，请启动 Docker"
    exit 1
fi

# 检查 Docker Compose（兼容 v1 和 v2）
if docker compose version &> /dev/null 2>&1; then
    COMPOSE_CMD="docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
else
    print_error "未检测到 Docker Compose，请先安装"
    print_info "安装指南: https://docs.docker.com/compose/install/"
    exit 1
fi

print_success "Docker 环境检查通过 (${COMPOSE_CMD})"

# ==================== 步骤2: 检查 .env 文件 ====================
print_step "检查环境配置文件..."

# 切换到项目根目录（docker-compose.yml 所在目录）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

if [ ! -f .env ]; then
    print_warning ".env 文件不存在"
    if [ -f .env.example ]; then
        print_info "从 .env.example 复制创建 .env 文件..."
        cp .env.example .env
        print_warning "请编辑 .env 文件，填入必要的 API Key 后重新运行"
        print_info "命令: nano .env 或 vim .env"
        echo ""
        read -p "是否现在继续启动？（未配置 Key 部分功能将不可用）[y/N]: " confirm
        if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
            print_info "已退出。请配置 .env 后重新运行。"
            exit 0
        fi
    else
        print_error ".env.example 文件也不存在，请检查项目完整性"
        exit 1
    fi
else
    print_success ".env 文件已存在"
fi

# ==================== 步骤3: 构建并启动服务 ====================
print_step "构建并启动 Docker 服务..."

# 先拉取依赖的公共镜像
print_info "拉取基础镜像..."
$COMPOSE_CMD pull redis:7-alpine 2>/dev/null || true

# 构建并启动所有服务（后台运行）
print_info "构建镜像并启动容器（首次可能需要几分钟）..."
$COMPOSE_CMD up -d --build

# ==================== 步骤4: 等待服务就绪 ====================
print_step "等待服务启动..."

# 等待后端服务健康检查通过
MAX_WAIT=60
WAITED=0
print_info "等待后端服务就绪..."

while [ $WAITED -lt $MAX_WAIT ]; do
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs 2>/dev/null | grep -q "200"; then
        break
    fi
    sleep 2
    WAITED=$((WAITED + 2))
    echo -ne "\r${YELLOW}等待中... ${WAITED}/${MAX_WAIT}s${NC}"
done

echo ""

if [ $WAITED -ge $MAX_WAIT ]; then
    print_warning "后端服务启动超时，请手动检查日志"
    print_info "查看日志: $COMPOSE_CMD logs backend"
else
    print_success "后端服务已就绪"
fi

# 等待前端服务
WAITED=0
print_info "等待前端服务就绪..."

while [ $WAITED -lt $MAX_WAIT ]; do
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:80 2>/dev/null | grep -q "200"; then
        break
    fi
    sleep 2
    WAITED=$((WAITED + 2))
    echo -ne "\r${YELLOW}等待中... ${WAITED}/${MAX_WAIT}s${NC}"
done

echo ""

if [ $WAITED -ge $MAX_WAIT ]; then
    print_warning "前端服务启动超时，请手动检查日志"
else
    print_success "前端服务已就绪"
fi

# ==================== 步骤5: 打印访问信息 ====================
echo ""
echo -e "${BOLD}${GREEN}╔══════════════════════════════════════════╗"
echo -e "║          🎉 启动成功！                  ║"
echo -e "╠══════════════════════════════════════════╣"
echo -e "║                                          ║"
echo -e "║  ${CYAN}前端界面:${NC} http://localhost:80          "
echo -e "║  ${CYAN}后端API:${NC}  http://localhost:8000/docs   "
echo -e "║  ${CYAN}Redis:${NC}     localhost:6379              "
echo -e "║                                          ║"
echo -e "╠══════════════════════════════════════════╣"
echo -e "║  ${YELLOW}常用命令:${NC}                               "
echo -e "║  查看日志: $COMPOSE_CMD logs -f          "
echo -e "║  停止服务: bash scripts/stop.sh          "
echo -e "║  重启服务: $COMPOSE_CMD restart          "
echo -e "╚══════════════════════════════════════════╝${NC}"
echo ""
