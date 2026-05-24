"""
数据库连接模块
使用 SQLAlchemy 管理 SQLite 数据库连接
提供同步和异步的数据库会话
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from loguru import logger

from app.core.config import get_settings


class Base(DeclarativeBase):
    """SQLAlchemy 声明式基类，所有模型继承此类"""
    pass


def get_database_url() -> str:
    """获取数据库连接URL"""
    return get_settings().DATABASE_URL


# 创建同步数据库引擎
engine = create_engine(
    get_database_url(),
    echo=False,  # 不打印SQL语句，生产环境关闭
    connect_args={"check_same_thread": False},  # SQLite允许跨线程访问
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """初始化数据库，创建所有表"""
    logger.info("正在初始化数据库...")
    Base.metadata.create_all(bind=engine)
    logger.info("数据库初始化完成")


def get_db():
    """获取数据库会话的依赖注入函数"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
