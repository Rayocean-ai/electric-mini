"""
电力设备管理系统 - 数据库配置
SQLAlchemy 数据库连接配置
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 加载 .env 文件
load_dotenv()

# 数据库配置
# 优先使用环境变量，否则使用SQLite本地数据库
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "sqlite:///./electric_mini.db"
)

# 创建数据库引擎
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False
    )
else:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,  # 自动检测连接是否有效
        pool_recycle=3600,   # 连接回收时间
        echo=False           # 是否打印SQL语句（调试用）
    )

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 声明基类
Base = declarative_base()


def get_db():
    """获取数据库会话（依赖注入用）"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库（创建所有表）"""
    Base.metadata.create_all(bind=engine)
