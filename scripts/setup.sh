#!/bin/bash
# ============================================
# 短视频AI智能体 - 初始化脚本
# 首次部署时运行，检查依赖、配置环境、拉取镜像
# 用法: bash scripts/setup.sh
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

print_error() {
    echo -e "${RED}[错误]${NC} $1"
}

print_step() {
    echo -e "\n${CYAN}${BOLD}▶ $1${NC}"
}

# 检查命令是否存在，不存在则打印安装指引
check_command() {
    local cmd=$1
    local name=$2
    local install_guide=$3

    if command -v "$cmd" &> /dev/null; then
        local version
        version=$($cmd --version 2>/dev/null | head -1 || echo "已安装")
        print_success "$name 已安装: $version"
        return 0
    else
        print_error "$name 未安装"
        print_info "安装指南: $install_guide"
        return 1
    fi
}

# ==================== 横幅 ====================
echo -e "${BOLD}${CYAN}"
echo "╔══════════════════════════════════════════╗"
echo "║    短视频AI智能体 - 初始化配置          ║"
echo "║    首次部署请运行此脚本                  ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${NC}"

# 切换到项目根目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

# ==================== 步骤1: 检查系统依赖 ====================
print_step "步骤 1/4: 检查系统依赖"

MISSING_DEPS=0

# 检查 Docker
if ! check_command "docker" "Docker" "https://docs.docker.com/get-docker/"; then
    MISSING_DEPS=1
fi

# 检查 Docker 守护进程
if command -v docker &> /dev/null; then
    if ! docker info &> /dev/null; then
        print_warning "Docker 守护进程未运行，请先启动 Docker Desktop 或 Docker 服务"
        MISSING_DEPS=1
    fi
fi

# 检查 Docker Compose
if docker compose version &> /dev/null 2>&1; then
    COMPOSE_CMD="docker compose"
    print_success "Docker Compose (v2) 已安装"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
    print_success "Docker Compose (v1) 已安装"
else
    print_error "Docker Compose 未安装"
    print_info "安装指南: https://docs.docker.com/compose/install/"
    MISSING_DEPS=1
fi

# 如果缺少关键依赖，退出
if [ $MISSING_DEPS -ne 0 ]; then
    echo ""
    print_error "缺少必要依赖，请安装后重新运行此脚本"
    exit 1
fi

# ==================== 步骤2: 配置 API Key ====================
print_step "步骤 2/4: 配置环境变量和 API Key"

if [ -f .env ]; then
    print_warning ".env 文件已存在"
    read -p "是否要重新配置？（将覆盖现有 .env）[y/N]: " reconfigure
    if [[ ! "$reconfigure" =~ ^[Yy]$ ]]; then
        print_info "保留现有 .env 配置"
    else
        # 备份旧文件
        cp .env ".env.backup.$(date +%Y%m%d_%H%M%S)"
        print_info "已备份旧配置到 .env.backup.*"
        rm .env
    fi
fi

# 如果 .env 不存在（被删除或原本就没有），创建新的
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        cp .env.example .env
        print_info "已从 .env.example 创建 .env 文件"
    else
        # 如果连模板都没有，创建一个基础的
        cat > .env << 'ENVEOF'
# AI模型API Key
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
ELEVENLABS_API_KEY=
RUNWAY_API_KEY=
PEXELS_API_KEY=
DOUYIN_COOKIE=
XIAOHONGSHU_COOKIE=
BILIBILI_COOKIE=

# 本地模型
OLLAMA_BASE_URL=http://localhost:11434
RVC_API_URL=http://localhost:7865
WAV2LIP_API_URL=http://localhost:7866

# 模型模式: cloud | local
MODEL_MODE=cloud

# 数据库
DATABASE_URL=sqlite:///./data/koubo.db

# Redis
REDIS_URL=redis://localhost:6379/0
ENVEOF
        print_info "已创建基础 .env 文件"
    fi

    echo ""
    echo -e "${BOLD}请输入你的 API Key（直接回车跳过，稍后手动编辑 .env）:${NC}"
    echo ""

    # 交互式输入 API Key
    read -p "OpenAI API Key: " openai_key
    if [ -n "$openai_key" ]; then
        sed -i.bak "s|^OPENAI_API_KEY=.*|OPENAI_API_KEY=$openai_key|" .env && rm -f .env.bak
    fi

    read -p "Anthropic API Key: " anthropic_key
    if [ -n "$anthropic_key" ]; then
        sed -i.bak "s|^ANTHROPIC_API_KEY=.*|ANTHROPIC_API_KEY=$anthropic_key|" .env && rm -f .env.bak
    fi

    read -p "ElevenLabs API Key: " elevenlabs_key
    if [ -n "$elevenlabs_key" ]; then
        sed -i.bak "s|^ELEVENLABS_API_KEY=.*|ELEVENLABS_API_KEY=$elevenlabs_key|" .env && rm -f .env.bak
    fi

    read -p "Runway API Key: " runway_key
    if [ -n "$runway_key" ]; then
        sed -i.bak "s|^RUNWAY_API_KEY=.*|RUNWAY_API_KEY=$runway_key|" .env && rm -f .env.bak
    fi

    read -p "Pexels API Key: " pexels_key
    if [ -n "$pexels_key" ]; then
        sed -i.bak "s|^PEXELS_API_KEY=.*|PEXELS_API_KEY=$pexels_key|" .env && rm -f .env.bak
    fi

    # 选择模型模式
    echo ""
    echo -e "${BOLD}选择模型模式:${NC}"
    echo "  1) cloud  - 使用云端 API（需要 API Key）"
    echo "  2) local  - 使用本地模型（需要启动 Ollama 等服务）"
    read -p "请选择 [1/2，默认1]: " model_choice
    case "$model_choice" in
        2)
            sed -i.bak "s|^MODEL_MODE=.*|MODEL_MODE=local|" .env && rm -f .env.bak
            print_info "已设置为本地模式"
            ;;
        *)
            sed -i.bak "s|^MODEL_MODE=.*|MODEL_MODE=cloud|" .env && rm -f .env.bak
            print_info "已设置为云端模式"
            ;;
    esac

    print_success ".env 配置完成"
    print_info "你也可以随时手动编辑 .env 文件修改配置"
fi

# ==================== 步骤3: 拉取 Docker 镜像 ====================
print_step "步骤 3/4: 拉取 Docker 基础镜像"

print_info "拉取 Python 基础镜像..."
docker pull python:3.11-slim

print_info "拉取 Node 基础镜像..."
docker pull node:20-alpine

print_info "拉取 Nginx 镜像..."
docker pull nginx:alpine

print_info "拉取 Redis 镜像..."
docker pull redis:7-alpine

print_success "所有基础镜像拉取完成"

# ==================== 步骤4: 完成提示 ====================
print_step "步骤 4/4: 初始化完成"

echo ""
echo -e "${BOLD}${GREEN}╔══════════════════════════════════════════╗"
echo -e "║        🎉 初始化完成！                  ║"
echo -e "╠══════════════════════════════════════════╣"
echo -e "║                                          ║"
echo -e "║  ${CYAN}下一步:${NC}                                 "
echo -e "║  启动服务: bash scripts/start.sh         "
echo -e "║                                          ║"
echo -e "║  ${YELLOW}提示:${NC}                                   "
echo -e "║  - 编辑 .env 修改 API Key 配置           "
echo -e "║  - 首次构建需要几分钟，请耐心等待         "
echo -e "║  - 查看日志: docker compose logs -f      "
echo -e "║                                          ║"
echo -e "╚══════════════════════════════════════════╝${NC}"
echo ""
