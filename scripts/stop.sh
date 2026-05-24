#!/bin/bash
# ============================================
# 短视频AI智能体 - 停止脚本
# 用法: bash scripts/stop.sh
# ============================================

set -e

# ==================== 颜色定义 ====================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

# ==================== 工具函数 ====================
print_info() {
    echo -e "${BLUE}[信息]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[成功]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[警告]${NC} $1"
}

# ==================== 执行停止 ====================
echo -e "${BOLD}${CYAN}"
echo "╔══════════════════════════════════════════╗"
echo "║    短视频AI智能体 - 停止服务            ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${NC}"

# 切换到项目根目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

# 检测 Docker Compose 命令
if docker compose version &> /dev/null 2>&1; then
    COMPOSE_CMD="docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
else
    echo -e "${RED}[错误]${NC} 未检测到 Docker Compose"
    exit 1
fi

# 检查是否有运行中的容器
if ! $COMPOSE_CMD ps -q 2>/dev/null | grep -q .; then
    print_warning "没有检测到运行中的服务容器"
    exit 0
fi

# 显示当前运行状态
print_info "当前运行的服务："
$COMPOSE_CMD ps
echo ""

# 停止并移除容器
print_info "正在停止所有服务..."
$COMPOSE_CMD down

echo ""
print_success "所有服务已停止"

echo -e "${YELLOW}提示:${NC}"
echo "  - 数据卷已保留，下次启动数据不会丢失"
echo "  - 如需清除数据卷: $COMPOSE_CMD down -v"
echo "  - 如需重新启动: bash scripts/start.sh"
