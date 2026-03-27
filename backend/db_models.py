"""
电力设备管理系统 - 数据库模型
SQLAlchemy ORM 模型定义
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, Enum
from sqlalchemy.sql import func
from database import Base
import enum


class DeviceStatus(str, enum.Enum):
    """设备状态枚举"""
    NORMAL = "normal"
    MAINTENANCE = "maintenance"
    FAULT = "fault"
    DISABLED = "disabled"


class SiteStatus(str, enum.Enum):
    """网点状态枚举"""
    NORMAL = "normal"
    WARNING = "warning"
    ERROR = "error"


class InspectionType(str, enum.Enum):
    """巡检类型枚举"""
    DAILY = "daily"
    MAINTENANCE = "maintenance"
    FAULT_REPAIR = "fault_repair"


class InspectionStatus(str, enum.Enum):
    """巡检状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class MaintenanceStatus(str, enum.Enum):
    """保养状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    OVERDUE = "overdue"


class MaintenancePriority(str, enum.Enum):
    """保养优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class NotificationType(str, enum.Enum):
    """通知类型"""
    INSPECTION = "inspection"
    MAINTENANCE = "maintenance"
    FAULT = "fault"
    SYSTEM = "system"
    TASK = "task"


class UserRole(str, enum.Enum):
    """用户角色"""
    ADMIN = "admin"
    ENGINEER = "engineer"
    TECHNICIAN = "technician"
    MANAGER = "manager"


class TaskStatus(str, enum.Enum):
    """任务状态"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskType(str, enum.Enum):
    """任务类型"""
    INSPECTION = "inspection"
    MAINTENANCE = "maintenance"
    REPAIR = "repair"


# ==================== 用户表 ====================
class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    name = Column(String(50), nullable=False)
    role = Column(String(20), default=UserRole.ENGINEER.value)
    avatar = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    department = Column(String(50), nullable=True)
    sub_department = Column(String(50), nullable=True)
    position = Column(String(50), nullable=True)
    status = Column(String(20), default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# ==================== 网点表 ====================
class Site(Base):
    """网点表"""
    __tablename__ = "sites"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    area = Column(String(50), nullable=False)
    address = Column(String(255), nullable=False)
    status = Column(String(20), default=SiteStatus.NORMAL.value)
    total_devices = Column(Integer, default=0)
    normal_devices = Column(Integer, default=0)
    maintenance_devices = Column(Integer, default=0)
    fault_devices = Column(Integer, default=0)
    manager = Column(String(50), nullable=False)
    established_date = Column(String(20), nullable=False)
    image_url = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# ==================== 设备表 ====================
class Device(Base):
    """设备表"""
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)
    status = Column(String(20), default=DeviceStatus.NORMAL.value)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    site_name = Column(String(100), nullable=False)
    location = Column(String(100), nullable=False)
    install_date = Column(String(20), nullable=False)
    manufacturer = Column(String(100), nullable=True)
    image_url = Column(String(255), nullable=True)
    model = Column(String(50), nullable=True)
    voltage = Column(String(20), nullable=True)
    frequency = Column(String(20), nullable=True)
    phase = Column(String(20), nullable=True)
    current_temp = Column(Float, nullable=True)
    current_voltage = Column(Float, nullable=True)
    current_current = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# ==================== 巡检记录表 ====================
class Inspection(Base):
    """巡检记录表"""
    __tablename__ = "inspections"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    site_name = Column(String(100), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    device_name = Column(String(100), nullable=True)
    inspector = Column(String(50), nullable=False)
    type = Column(String(20), default=InspectionType.DAILY.value)
    status = Column(String(20), default=InspectionStatus.PENDING.value)
    device_status = Column(String(20), default=DeviceStatus.NORMAL.value)
    content = Column(Text, nullable=False)
    images = Column(Text, nullable=True)  # JSON格式存储图片URL列表
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    complete_time = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# ==================== 保养计划表 ====================
class MaintenancePlan(Base):
    """保养计划表"""
    __tablename__ = "maintenance_plans"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    site_name = Column(String(100), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    device_name = Column(String(100), nullable=True)
    plan_type = Column(String(50), nullable=False)
    content = Column(Text, nullable=False)
    priority = Column(String(20), default=MaintenancePriority.MEDIUM.value)
    status = Column(String(20), default=MaintenanceStatus.PENDING.value)
    executor = Column(String(50), nullable=False)
    planned_date = Column(String(20), nullable=False)
    complete_date = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# ==================== 通知表 ====================
class Notification(Base):
    """通知表"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    type = Column(String(20), default=NotificationType.SYSTEM.value)
    is_read = Column(Boolean, default=False)
    related_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# ==================== 任务表 ====================
class Task(Base):
    """任务表"""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    type = Column(String(20), default=TaskType.INSPECTION.value)
    status = Column(String(20), default=TaskStatus.PENDING.value)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    site_name = Column(String(100), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    device_name = Column(String(100), nullable=True)
    executor = Column(String(50), nullable=False)
    creator = Column(String(50), nullable=False)
    deadline = Column(String(20), nullable=True)
    complete_date = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# ==================== 系统设置表 ====================
class SystemSettings(Base):
    """系统设置表"""
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, default=1)
    site_name = Column(String(100), default="信息系统数字化运维分析系统")
    company_name = Column(String(100), default="内蒙古锐洋智能科技有限公司")
    theme = Column(String(20), default="light")
    language = Column(String(20), default="zh-CN")
    timezone = Column(String(50), default="Asia/Shanghai")
    inspection_reminder_days = Column(Integer, default=7)
    maintenance_reminder_days = Column(Integer, default=14)
    max_login_attempts = Column(Integer, default=5)
    session_timeout = Column(Integer, default=30)
    updated_at = Column(DateTime(timezone=True),
                        server_default=func.now(), onupdate=func.now())


# ==================== 收藏表 ====================
class Favorite(Base):
    """用户收藏表"""
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    favorite_type = Column(String(20), nullable=False)  # site-网点, device-设备
    favorite_id = Column(Integer, nullable=False)  # 收藏的网点或设备ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())
