"""
电力设备管理系统 - 主应用程序
FastAPI 后端服务
"""
import os
from fastapi import FastAPI, HTTPException, Query, Depends, File, UploadFile, Body, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import Optional, List
from datetime import datetime, timedelta
import uvicorn
import copy
import json

from sqlalchemy.orm import Session
from database import engine, SessionLocal, init_db, get_db
from db_models import (
    Base, User as DBUser, Site as DBSite, Device as DBDevice,
    Inspection as DBInspection, MaintenancePlan as DBMaintenancePlan,
    Notification as DBNotification, Task as DBTask, SystemSettings as DBSystemSettings,
    Favorite as DBFavorite, DeviceStatus
)
from services.websocket_manager import manager
from services.push_service import get_push_service
from models import (
    UserLogin, UserInfo, UserStats, PhoneRegister,
    Site, SiteDetail, SiteCreate,
    Device, DeviceDetail, DeviceCreate,
    Inspection, InspectionCreate,
    DashboardStats, DeviceStatistics,
    ResponseModel, PaginatedResponse,
    DeviceStatus, SiteStatus, InspectionType, InspectionStatus,
    # 保养计划相关
    MaintenancePlan, MaintenancePlanCreate, MaintenanceRecord, MaintenanceStatus, MaintenancePriority,
    # 通知相关
    Notification, NotificationCreate, NotificationType,
    # 人员管理相关
    Personnel, PersonnelCreate, PersonnelUpdate, UserRole,
    # 任务管理相关
    Task, TaskCreate, TaskUpdate, TaskStatus, TaskType,
    # 系统设置相关
    SystemSettings, SystemSettingsUpdate,
    # 收藏相关
    Favorite, FavoriteCreate, FavoriteType,
    # 用户信息更新
    UserProfileUpdate, PasswordChange
)

app = FastAPI(
    title="电力设备管理系统API",
    description="信息系统数字化运维分析系统后端接口",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 配置静态文件服务
if not os.path.exists("uploads"):
    os.makedirs("uploads/avatars", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# 初始化数据库


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    init_db()
    init_db_data()


# ==================== 模拟数据存储 ====================
# 实际应用中应使用数据库
fake_db = {
    "users": [
        {"id": 1, "username": "admin", "password": "123456",
            "name": "王工程师", "role": "工程师", "avatar": None}
    ],
    "sites": [],
    "devices": [],
    "inspections": [],
    "maintenance_plans": [],
    "notifications": [],
    "personnel": [],
    "tasks": [],
    "system_settings": None
}

# 初始化模拟数据


def init_fake_data():
    """初始化模拟数据"""
    # 添加网点
    fake_db["sites"] = [
        {
            "id": 1, "code": "BDZ-2023-001", "name": "城南变电站", "area": "城南区",
            "address": "城南区电力路88号", "status": SiteStatus.NORMAL,
            "total_devices": 32, "normal_devices": 30, "maintenance_devices": 2, "fault_devices": 0,
            "manager": "张工程师", "established_date": "2018-06-15",
            "image_url": "https://picsum.photos/375/200?random=1"
        },
        {
            "id": 2, "code": "PDF-2023-015", "name": "城西配电房", "area": "城西区",
            "address": "城西区工业路12号", "status": SiteStatus.WARNING,
            "total_devices": 18, "normal_devices": 15, "maintenance_devices": 3, "fault_devices": 0,
            "manager": "李工程师", "established_date": "2019-03-20",
            "image_url": "https://picsum.photos/375/200?random=2"
        },
        {
            "id": 3, "code": "GDS-2023-008", "name": "城北供电所", "area": "城北区",
            "address": "城北区幸福路56号", "status": SiteStatus.ERROR,
            "total_devices": 24, "normal_devices": 21, "maintenance_devices": 0, "fault_devices": 3,
            "manager": "刘工程师", "established_date": "2017-09-10",
            "image_url": "https://picsum.photos/375/200?random=3"
        },
        {
            "id": 4, "code": "BDZ-2023-002", "name": "城东变电站", "area": "城东区",
            "address": "城东区东风路102号", "status": SiteStatus.NORMAL,
            "total_devices": 28, "normal_devices": 26, "maintenance_devices": 2, "fault_devices": 0,
            "manager": "赵工程师", "established_date": "2018-11-05",
            "image_url": "https://picsum.photos/375/200?random=4"
        }
    ]

    # 添加设备
    fake_db["devices"] = [
        {
            "id": 1, "code": "BYQ-2018-001", "name": "1号主变压器", "type": "变压器",
            "status": DeviceStatus.NORMAL, "site_id": 1, "site_name": "城南变电站",
            "location": "1号设备区", "install_date": "2018-07-10", "manufacturer": "华东电力设备厂",
            "image_url": "https://picsum.photos/100/100?random=10",
            "model": "S11-1000kVA", "voltage": "10kV", "frequency": "50Hz", "phase": "三相",
            "current_temp": 42.0, "current_voltage": 10.2, "current_current": 58.0
        },
        {
            "id": 2, "code": "KGG-2018-003", "name": "进线开关柜", "type": "开关柜",
            "status": DeviceStatus.MAINTENANCE, "site_id": 1, "site_name": "城南变电站",
            "location": "进线区", "install_date": "2018-07-12", "manufacturer": "华东电力设备厂",
            "image_url": "https://picsum.photos/100/100?random=11"
        },
        {
            "id": 3, "code": "HGG-2018-005", "name": "电流互感器", "type": "互感器",
            "status": DeviceStatus.NORMAL, "site_id": 1, "site_name": "城南变电站",
            "location": "测量区", "install_date": "2018-07-15", "manufacturer": "华东电力设备厂",
            "image_url": "https://picsum.photos/100/100?random=12"
        },
        {
            "id": 4, "code": "BYQ-2018-002", "name": "2号主变压器", "type": "变压器",
            "status": DeviceStatus.FAULT, "site_id": 1, "site_name": "城南变电站",
            "location": "2号设备区", "install_date": "2018-07-10", "manufacturer": "华东电力设备厂",
            "image_url": "https://picsum.photos/100/100?random=13"
        },
        {
            "id": 5, "code": "KGG-2018-004", "name": "出线开关柜", "type": "开关柜",
            "status": DeviceStatus.NORMAL, "site_id": 1, "site_name": "城南变电站",
            "location": "出线区", "install_date": "2018-07-12", "manufacturer": "华东电力设备厂",
            "image_url": "https://picsum.photos/100/100?random=14"
        }
    ]

    # 添加巡检记录
    fake_db["inspections"] = [
        {
            "id": 1, "title": "城南变电站日常巡检", "site_id": 1, "site_name": "城南变电站",
            "device_id": 1, "device_name": "1号主变压器", "inspector": "李工程师",
            "type": InspectionType.DAILY, "status": InspectionStatus.COMPLETED,
            "device_status": DeviceStatus.NORMAL,
            "content": "设备运行正常，各项参数在正常范围内",
            "start_time": datetime.now() - timedelta(hours=2),
            "complete_time": datetime.now() - timedelta(hours=1)
        },
        {
            "id": 2, "title": "城西配电房设备检查", "site_id": 2, "site_name": "城西配电房",
            "inspector": "王工程师", "type": InspectionType.DAILY,
            "status": InspectionStatus.COMPLETED, "device_status": DeviceStatus.NORMAL,
            "content": "完成日常设备检查，无异常",
            "start_time": datetime.now() - timedelta(days=1),
            "complete_time": datetime.now() - timedelta(hours=22)
        },
        {
            "id": 3, "title": "城北供电所故障处理", "site_id": 3, "site_name": "城北供电所",
            "inspector": "张工程师", "type": InspectionType.FAULT_REPAIR,
            "status": InspectionStatus.COMPLETED, "device_status": DeviceStatus.FAULT,
            "content": "处理开关柜故障，已更换损坏部件",
            "start_time": datetime.now() - timedelta(days=3),
            "complete_time": datetime.now() - timedelta(days=3, hours=-2)
        },
        {
            "id": 4, "title": "城东变电站设备维护", "site_id": 4, "site_name": "城东变电站",
            "inspector": "刘工程师", "type": InspectionType.MAINTENANCE,
            "status": InspectionStatus.IN_PROGRESS, "device_status": DeviceStatus.MAINTENANCE,
            "content": "正在进行设备定期维护",
            "start_time": datetime.now() - timedelta(hours=5),
            "complete_time": None
        }
    ]


init_fake_data()

# ==================== 初始化新增数据 ====================


def init_new_data():
    """初始化新增模拟数据"""
    # 保养计划
    fake_db["maintenance_plans"] = [
        {
            "id": 1, "title": "城南变电站1号主变压器定期保养", "site_id": 1, "site_name": "城南变电站",
            "device_id": 1, "device_name": "1号主变压器", "plan_type": "定期保养",
            "content": "清洁、紧固、油位检查、温度监测", "priority": MaintenancePriority.MEDIUM,
            "status": MaintenanceStatus.PENDING, "executor": "李工程师",
            "planned_date": "2023-06-20", "complete_date": None,
            "created_at": datetime.now() - timedelta(days=5)
        },
        {
            "id": 2, "title": "城西配电房开关柜保养", "site_id": 2, "site_name": "城西配电房",
            "device_id": 2, "device_name": "进线开关柜", "plan_type": "定期保养",
            "content": "触点检查、绝缘测试、清洁维护", "priority": MaintenancePriority.HIGH,
            "status": MaintenanceStatus.IN_PROGRESS, "executor": "王工程师",
            "planned_date": "2023-06-18", "complete_date": None,
            "created_at": datetime.now() - timedelta(days=3)
        },
        {
            "id": 3, "title": "城北供电所变压器油更换", "site_id": 3, "site_name": "城北供电所",
            "device_id": 4, "device_name": "2号主变压器", "plan_type": "油液更换",
            "content": "更换变压器油，油质检测", "priority": MaintenancePriority.URGENT,
            "status": MaintenanceStatus.COMPLETED, "executor": "张工程师",
            "planned_date": "2023-06-10", "complete_date": "2023-06-10",
            "created_at": datetime.now() - timedelta(days=10)
        }
    ]

    # 通知
    fake_db["notifications"] = [
        {
            "id": 1, "title": "巡检提醒", "content": "城南变电站日常巡检任务待执行，请及时处理",
            "type": NotificationType.INSPECTION, "is_read": False, "related_id": 1,
            "created_at": datetime.now() - timedelta(hours=2)
        },
        {
            "id": 2, "title": "保养到期提醒", "content": "城西配电房开关柜保养计划即将到期，请尽快完成",
            "type": NotificationType.MAINTENANCE, "is_read": False, "related_id": 2,
            "created_at": datetime.now() - timedelta(hours=5)
        },
        {
            "id": 3, "title": "故障通知", "content": "城北供电所3号设备出现故障，请及时处理",
            "type": NotificationType.FAULT, "is_read": True, "related_id": None,
            "created_at": datetime.now() - timedelta(days=1)
        },
        {
            "id": 4, "title": "系统通知", "content": "系统将于今晚22:00进行维护升级",
            "type": NotificationType.SYSTEM, "is_read": True, "related_id": None,
            "created_at": datetime.now() - timedelta(days=2)
        }
    ]

    # 人员
    fake_db["personnel"] = [
        {
            "id": 1, "username": "admin", "password": "123456", "name": "王工程师",
            "role": UserRole.ENGINEER, "phone": "13800138001", "email": "wang@company.com",
            "department": "运维部", "position": "高级工程师", "avatar": None,
            "status": "active", "created_at": datetime.now() - timedelta(days=365)
        },
        {
            "id": 2, "username": "zhang", "password": "123456", "name": "张工程师",
            "role": UserRole.ENGINEER, "phone": "13800138002", "email": "zhang@company.com",
            "department": "运维部", "position": "工程师", "avatar": None,
            "status": "active", "created_at": datetime.now() - timedelta(days=200)
        },
        {
            "id": 3, "username": "li", "password": "123456", "name": "李工程师",
            "role": UserRole.TECHNICIAN, "phone": "13800138003", "email": "li@company.com",
            "department": "运维部", "position": "技术员", "avatar": None,
            "status": "active", "created_at": datetime.now() - timedelta(days=100)
        },
        {
            "id": 4, "username": "liu", "password": "123456", "name": "刘工程师",
            "role": UserRole.MANAGER, "phone": "13800138004", "email": "liu@company.com",
            "department": "管理部", "position": "部门经理", "avatar": None,
            "status": "active", "created_at": datetime.now() - timedelta(days=500)
        }
    ]

    # 任务
    fake_db["tasks"] = [
        {
            "id": 1, "title": "城南变电站设备巡检", "description": "完成城南变电站所有设备的日常巡检",
            "type": TaskType.INSPECTION, "status": TaskStatus.PENDING,
            "site_id": 1, "site_name": "城南变电站", "device_id": None, "device_name": None,
            "executor": "李工程师", "creator": "王工程师",
            "deadline": "2023-06-15", "complete_date": None,
            "created_at": datetime.now() - timedelta(days=3)
        },
        {
            "id": 2, "title": "城西变压器维护", "description": "城西配电房变压器定期维护",
            "type": TaskType.MAINTENANCE, "status": TaskStatus.COMPLETED,
            "site_id": 2, "site_name": "城西配电房", "device_id": 1, "device_name": "1号主变压器",
            "executor": "王工程师", "creator": "张工程师",
            "deadline": "2023-06-10", "complete_date": "2023-06-10",
            "created_at": datetime.now() - timedelta(days=7)
        },
        {
            "id": 3, "title": "故障设备维修", "description": "城北供电所3号设备故障维修",
            "type": TaskType.REPAIR, "status": TaskStatus.IN_PROGRESS,
            "site_id": 3, "site_name": "城北供电所", "device_id": 4, "device_name": "2号主变压器",
            "executor": "张工程师", "creator": "王工程师",
            "deadline": "2023-06-12", "complete_date": None,
            "created_at": datetime.now() - timedelta(days=2)
        }
    ]

    # 系统设置
    fake_db["system_settings"] = {
        "id": 1,
        "site_name": "信息系统数字化运维分析系统",
        "company_name": "内蒙古锐洋智能科技有限公司",
        "theme": "light",
        "language": "zh-CN",
        "timezone": "Asia/Shanghai",
        "inspection_reminder_days": 7,
        "maintenance_reminder_days": 14,
        "max_login_attempts": 5,
        "session_timeout": 30,
        "updated_at": datetime.now()
    }


init_new_data()


# ==================== 数据库初始化数据 ====================
def init_db_data():
    """初始化数据库默认数据"""
    db = SessionLocal()
    try:
        # 检查是否已有用户数据
        if db.query(DBUser).first() is None:
            # 添加默认管理员用户
            admin_user = DBUser(
                username="admin",
                password="123456",
                name="王工程师",
                role="engineer",
                department="运维部",
                position="高级工程师"
            )
            db.add(admin_user)
            db.commit()

        # 检查是否已有网点数据
        if db.query(DBSite).first() is None:
            sites = [
                DBSite(
                    code="BDZ-2023-001",
                    name="城南变电站",
                    area="城南区",
                    address="城南区电力路88号",
                    status="normal",
                    total_devices=32,
                    normal_devices=30,
                    maintenance_devices=2,
                    fault_devices=0,
                    manager="张工程师",
                    established_date="2018-06-15",
                    image_url="https://picsum.photos/375/200?random=1"
                ),
                DBSite(
                    code="PDF-2023-015",
                    name="城西配电房",
                    area="城西区",
                    address="城西区工业路12号",
                    status="warning",
                    total_devices=18,
                    normal_devices=15,
                    maintenance_devices=3,
                    fault_devices=0,
                    manager="李工程师",
                    established_date="2019-03-20",
                    image_url="https://picsum.photos/375/200?random=2"
                ),
                DBSite(
                    code="GDS-2023-008",
                    name="城北供电所",
                    area="城北区",
                    address="城北区幸福路56号",
                    status="error",
                    total_devices=24,
                    normal_devices=21,
                    maintenance_devices=0,
                    fault_devices=3,
                    manager="刘工程师",
                    established_date="2017-09-10",
                    image_url="https://picsum.photos/375/200?random=3"
                ),
                DBSite(
                    code="BDZ-2023-002",
                    name="城东变电站",
                    area="城东区",
                    address="城东区东风路102号",
                    status="normal",
                    total_devices=28,
                    normal_devices=26,
                    maintenance_devices=2,
                    fault_devices=0,
                    manager="赵工程师",
                    established_date="2018-11-05",
                    image_url="https://picsum.photos/375/200?random=4"
                )
            ]
            for site in sites:
                db.add(site)
            db.commit()

        # 检查是否已有设备数据
        if db.query(DBDevice).first() is None:
            devices = [
                DBDevice(
                    code="BYQ-2018-001",
                    name="1号主变压器",
                    type="变压器",
                    status="normal",
                    site_id=1,
                    site_name="城南变电站",
                    location="1号设备区",
                    install_date="2018-07-10",
                    manufacturer="华东电力设备厂",
                    image_url="https://picsum.photos/100/100?random=10",
                    model="S11-1000kVA",
                    voltage="10kV",
                    frequency="50Hz",
                    phase="三相",
                    current_temp=42.0,
                    current_voltage=10.2,
                    current_current=58.0
                ),
                DBDevice(
                    code="KGG-2018-003",
                    name="进线开关柜",
                    type="开关柜",
                    status="maintenance",
                    site_id=1,
                    site_name="城南变电站",
                    location="进线区",
                    install_date="2018-07-12",
                    manufacturer="华东电力设备厂",
                    image_url="https://picsum.photos/100/100?random=11"
                ),
                DBDevice(
                    code="HGG-2018-005",
                    name="电流互感器",
                    type="互感器",
                    status="normal",
                    site_id=1,
                    site_name="城南变电站",
                    location="测量区",
                    install_date="2018-07-15",
                    manufacturer="华东电力设备厂",
                    image_url="https://picsum.photos/100/100?random=12"
                ),
                DBDevice(
                    code="BYQ-2018-002",
                    name="2号主变压器",
                    type="变压器",
                    status="fault",
                    site_id=1,
                    site_name="城南变电站",
                    location="2号设备区",
                    install_date="2018-07-10",
                    manufacturer="华东电力设备厂",
                    image_url="https://picsum.photos/100/100?random=13"
                ),
                DBDevice(
                    code="KGG-2018-004",
                    name="出线开关柜",
                    type="开关柜",
                    status="normal",
                    site_id=1,
                    site_name="城南变电站",
                    location="出线区",
                    install_date="2018-07-12",
                    manufacturer="华东电力设备厂",
                    image_url="https://picsum.photos/100/100?random=14"
                )
            ]
            for device in devices:
                db.add(device)
            db.commit()

        # 检查是否已有系统设置
        if db.query(DBSystemSettings).first() is None:
            settings = DBSystemSettings(
                id=1,
                site_name="信息系统数字化运维分析系统",
                company_name="内蒙古锐洋智能科技有限公司",
                theme="light",
                language="zh-CN",
                timezone="Asia/Shanghai",
                inspection_reminder_days=7,
                maintenance_reminder_days=14,
                max_login_attempts=5,
                session_timeout=30
            )
            db.add(settings)
            db.commit()

        # 检查是否已有通知数据
        if db.query(DBNotification).first() is None:
            notifications = [
                DBNotification(
                    title="巡检提醒",
                    content="城南变电站日常巡检任务待执行，请及时处理",
                    type="inspection",
                    is_read=False,
                    related_id=1
                ),
                DBNotification(
                    title="保养到期提醒",
                    content="城西配电房开关柜保养计划即将到期，请尽快完成",
                    type="maintenance",
                    is_read=False,
                    related_id=2
                ),
                DBNotification(
                    title="故障通知",
                    content="城北供电所3号设备出现故障，请及时处理",
                    type="fault",
                    is_read=True,
                    related_id=None
                ),
                DBNotification(
                    title="系统通知",
                    content="系统将于今晚22:00进行维护升级",
                    type="system",
                    is_read=True,
                    related_id=None
                )
            ]
            for notification in notifications:
                db.add(notification)
            db.commit()

    finally:
        db.close()


# ==================== 辅助函数 ====================
def get_current_user():
    """获取当前用户（模拟）"""
    return fake_db["users"][0]


# ==================== 用户认证接口 ====================
@app.post("/api/auth/login", response_model=ResponseModel, tags=["用户认证"])
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录

    - **username**: 用户名
    - **password**: 密码
    """
    # 从数据库查询用户
    user = db.query(DBUser).filter(
        DBUser.username == user_data.username).first()

    if not user or user.password != user_data.password:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    return ResponseModel(
        code=200,
        message="登录成功",
        data={
            "token": f"fake_token_{user.id}",
            "user": {
                "id": user.id,
                "username": user.username,
                "name": user.name,
                "role": user.role,
                "avatar": user.avatar,
                "phone": user.phone
            }
        }
    )


@app.post("/api/auth/logout", response_model=ResponseModel, tags=["用户认证"])
async def logout():
    """用户登出"""
    return ResponseModel(code=200, message="登出成功")


@app.post("/api/auth/register-phone", response_model=ResponseModel, tags=["用户认证"])
async def register_phone(register_data: PhoneRegister, db: Session = Depends(get_db)):
    """
    手机号一键注册

    - **phone**: 手机号（11位数字，1开头）

    注册成功后自动返回登录凭证
    """
    phone = register_data.phone

    # 检查手机号是否已注册
    existing_user = db.query(DBUser).filter(DBUser.username == phone).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="该手机号已注册，请直接登录")

    # 检查手机号是否已被其他用户绑定
    existing_phone = db.query(DBUser).filter(DBUser.phone == phone).first()
    if existing_phone:
        raise HTTPException(status_code=400, detail="该手机号已被使用")

    # 生成默认密码（手机号后6位）
    default_password = phone[-6:]

    # 创建新用户
    new_user = DBUser(
        username=phone,
        password=default_password,
        name=f"用户{phone}",
        role="engineer",
        phone=phone,
        avatar=None,
        status="active"
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"注册失败：{str(e)}")

    return ResponseModel(
        code=200,
        message="注册成功",
        data={
            "token": f"fake_token_{new_user.id}",
            "user": {
                "id": new_user.id,
                "username": new_user.username,
                "name": new_user.name,
                "role": new_user.role,
                "avatar": new_user.avatar,
                "phone": new_user.phone
            },
            "default_password": default_password
        }
    )


@app.get("/api/auth/user-info", response_model=ResponseModel, tags=["用户认证"])
async def get_user_info():
    """获取当前用户信息"""
    user = get_current_user()
    return ResponseModel(
        code=200,
        message="success",
        data={
            "id": user["id"],
            "username": user["username"],
            "name": user["name"],
            "role": user["role"],
            "avatar": user["avatar"]
        }
    )


@app.get("/api/auth/user-stats", response_model=ResponseModel, tags=["用户认证"])
async def get_user_stats():
    """获取用户统计数据"""
    completed_inspections = len(
        [i for i in fake_db["inspections"] if i["status"] == InspectionStatus.COMPLETED])
    pending_tasks = len([i for i in fake_db["inspections"]
                        if i["status"] != InspectionStatus.COMPLETED])

    return ResponseModel(
        code=200,
        message="success",
        data={
            "monthly_inspections": 48,
            "completed_maintenance": completed_inspections,
            "pending_tasks": pending_tasks
        }
    )


@app.post("/api/auth/upload-avatar", response_model=ResponseModel, tags=["用户认证"])
async def upload_avatar(
    user_id: int = Query(..., description="用户ID"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """上传用户头像"""
    import os
    import shutil
    from pathlib import Path

    # 验证用户是否存在
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 创建上传目录
    upload_dir = Path("uploads/avatars")
    upload_dir.mkdir(parents=True, exist_ok=True)

    # 验证文件类型
    allowed_types = ["image/jpeg", "image/png", "image/jpg", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="仅支持 JPG, PNG, WEBP 格式的图片")

    # 生成文件名
    file_ext = file.filename.split(".")[-1]
    filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{os.urandom(4).hex()}.{file_ext}"
    file_path = upload_dir / filename

    # 保存文件
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件上传失败: {str(e)}")

    # 更新数据库
    avatar_url = f"/uploads/avatars/{filename}"
    user.avatar = avatar_url
    db.commit()
    db.refresh(user)

    return ResponseModel(
        code=200,
        message="头像上传成功",
        data={
            "avatar": avatar_url,
            "user": {
                "id": user.id,
                "username": user.username,
                "name": user.name,
                "role": user.role,
                "avatar": user.avatar
            }
        }
    )


# ==================== 仪表盘接口 ====================
@app.get("/api/dashboard/stats", response_model=ResponseModel, tags=["仪表盘"])
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """获取仪表盘统计数据"""
    # 从数据库查询网点统计
    total_sites = db.query(DBSite).count()

    # 从数据库查询设备统计
    total_devices = db.query(DBDevice).count()
    normal_devices = db.query(DBDevice).filter(
        DBDevice.status == DeviceStatus.NORMAL.value).count()
    maintenance_devices = db.query(DBDevice).filter(
        DBDevice.status == DeviceStatus.MAINTENANCE.value).count()
    fault_devices = db.query(DBDevice).filter(
        DBDevice.status == DeviceStatus.FAULT.value).count()
    disabled_devices = db.query(DBDevice).filter(
        DBDevice.status == DeviceStatus.DISABLED.value).count()

    # 查询今日新增（简化处理：查询所有网点和设备的趋势，实际可根据 created_at 字段计算）
    # 这里暂时返回 0，因为没有 created_at 数据
    site_trend = 0
    device_trend = 0
    maintenance_trend = 0
    fault_trend = 0

    # 查询最近任务（从保养计划中获取）
    recent_plans = db.query(DBMaintenancePlan).order_by(
        DBMaintenancePlan.created_at.desc()).limit(2).all()
    recent_tasks = []
    for plan in recent_plans:
        recent_tasks.append({
            "id": plan.id,
            "title": plan.title,
            "status": plan.status.value if hasattr(plan.status, 'value') else plan.status,
            "manager": plan.executor,
            "deadline": plan.planned_date,
            "complete_date": plan.complete_date
        })

    return ResponseModel(
        code=200,
        message="success",
        data={
            "total_sites": total_sites,
            "total_devices": total_devices,
            "maintenance_devices": maintenance_devices,
            "fault_devices": fault_devices,
            "site_trend": site_trend,
            "device_trend": device_trend,
            "maintenance_trend": maintenance_trend,
            "fault_trend": fault_trend,
            "device_status_distribution": {
                "normal": normal_devices,
                "maintenance": maintenance_devices,
                "fault": fault_devices,
                "disabled": disabled_devices
            },
            "recent_tasks": recent_tasks
        }
    )


# ==================== 网点管理接口 ====================
@app.get("/api/sites", response_model=ResponseModel, tags=["网点管理"])
async def get_sites(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    area: Optional[str] = Query(None, description="区域筛选"),
    status: Optional[SiteStatus] = Query(None, description="状态筛选"),
    db: Session = Depends(get_db)
):
    """
    获取网点列表

    - **page**: 页码
    - **page_size**: 每页数量
    - **keyword**: 搜索关键词（网点名称或编号）
    - **area**: 区域筛选
    - **status**: 状态筛选
    """
    query = db.query(DBSite)

    # 筛选
    if keyword:
        query = query.filter(
            (DBSite.name.contains(keyword)) | (DBSite.code.contains(keyword))
        )
    if area:
        query = query.filter(DBSite.area == area)
    if status:
        query = query.filter(DBSite.status == status.value)

    # 获取总数
    total = query.count()

    # 分页
    sites = query.offset((page - 1) * page_size).limit(page_size).all()

    # 转换为响应格式
    items = []
    for site in sites:
        items.append({
            "id": site.id,
            "code": site.code,
            "name": site.name,
            "area": site.area,
            "address": site.address,
            "status": site.status,
            "total_devices": site.total_devices,
            "normal_devices": site.normal_devices,
            "maintenance_devices": site.maintenance_devices,
            "fault_devices": site.fault_devices,
            "manager": site.manager,
            "established_date": site.established_date,
            "image_url": site.image_url
        })

    return ResponseModel(
        code=200,
        message="success",
        data={
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": items
        }
    )


@app.get("/api/sites/{site_id}", response_model=ResponseModel, tags=["网点管理"])
async def get_site_detail(site_id: int, db: Session = Depends(get_db)):
    """获取网点详情"""
    site = db.query(DBSite).filter(DBSite.id == site_id).first()

    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")

    # 获取该网点下的设备统计
    devices = db.query(DBDevice).filter(DBDevice.site_id == site_id).all()
    device_count_by_type = {}
    for device in devices:
        device_type = device.type
        device_count_by_type[device_type] = device_count_by_type.get(
            device_type, 0) + 1

    device_categories = [
        {"name": dtype, "count": count, "icon": "bolt"}
        for dtype, count in device_count_by_type.items()
    ]

    # 获取最近的巡检记录
    inspections = db.query(DBInspection).filter(
        DBInspection.site_id == site_id
    ).order_by(DBInspection.start_time.desc()).limit(5).all()

    recent_inspections = []
    for insp in inspections:
        recent_inspections.append({
            "title": insp.title,
            "inspector": insp.inspector,
            "status": insp.status,
            "date": insp.start_time.strftime("%Y-%m-%d") if insp.start_time else ""
        })

    site_detail = {
        "id": site.id,
        "code": site.code,
        "name": site.name,
        "area": site.area,
        "address": site.address,
        "status": site.status,
        "total_devices": site.total_devices,
        "normal_devices": site.normal_devices,
        "maintenance_devices": site.maintenance_devices,
        "fault_devices": site.fault_devices,
        "manager": site.manager,
        "established_date": site.established_date,
        "image_url": site.image_url,
        "description": site.description,
        "device_categories": device_categories,
        "recent_inspections": recent_inspections
    }

    return ResponseModel(code=200, message="success", data=site_detail)


@app.post("/api/sites", response_model=ResponseModel, tags=["网点管理"])
async def create_site(site: SiteCreate, db: Session = Depends(get_db)):
    """创建网点"""
    # 检查网点编号是否已存在
    existing_site = db.query(DBSite).filter(DBSite.code == site.code).first()
    if existing_site:
        raise HTTPException(status_code=400, detail="网点编号已存在")

    # 创建新网点
    new_site = DBSite(
        code=site.code,
        name=site.name,
        area=site.area,
        address=site.address,
        manager=site.manager,
        established_date=site.established_date,
        status="normal",
        total_devices=0,
        normal_devices=0,
        maintenance_devices=0,
        fault_devices=0,
        image_url=None
    )
    db.add(new_site)
    db.commit()
    db.refresh(new_site)

    return ResponseModel(code=200, message="创建成功", data={
        "id": new_site.id,
        "code": new_site.code,
        "name": new_site.name,
        "area": new_site.area,
        "address": new_site.address,
        "status": new_site.status,
        "total_devices": new_site.total_devices,
        "normal_devices": new_site.normal_devices,
        "maintenance_devices": new_site.maintenance_devices,
        "fault_devices": new_site.fault_devices,
        "manager": new_site.manager,
        "established_date": new_site.established_date,
        "image_url": new_site.image_url
    })


@app.put("/api/sites/{site_id}", response_model=ResponseModel, tags=["网点管理"])
async def update_site(site_id: int, site: SiteCreate, db: Session = Depends(get_db)):
    """更新网点信息"""
    existing_site = db.query(DBSite).filter(DBSite.id == site_id).first()

    if not existing_site:
        raise HTTPException(status_code=404, detail="网点不存在")

    # 检查网点编号是否与其他网点重复
    if site.code != existing_site.code:
        duplicate = db.query(DBSite).filter(
            DBSite.code == site.code,
            DBSite.id != site_id
        ).first()
        if duplicate:
            raise HTTPException(status_code=400, detail="网点编号已存在")

    # 更新网点信息
    existing_site.code = site.code
    existing_site.name = site.name
    existing_site.area = site.area
    existing_site.address = site.address
    existing_site.manager = site.manager
    existing_site.established_date = site.established_date

    db.commit()
    db.refresh(existing_site)

    return ResponseModel(code=200, message="更新成功", data={
        "id": existing_site.id,
        "code": existing_site.code,
        "name": existing_site.name,
        "area": existing_site.area,
        "address": existing_site.address,
        "status": existing_site.status,
        "total_devices": existing_site.total_devices,
        "normal_devices": existing_site.normal_devices,
        "maintenance_devices": existing_site.maintenance_devices,
        "fault_devices": existing_site.fault_devices,
        "manager": existing_site.manager,
        "established_date": existing_site.established_date,
        "image_url": existing_site.image_url
    })


@app.delete("/api/sites/{site_id}", response_model=ResponseModel, tags=["网点管理"])
async def delete_site(site_id: int, db: Session = Depends(get_db)):
    """删除网点"""
    site = db.query(DBSite).filter(DBSite.id == site_id).first()

    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")

    # 检查是否有关联设备
    devices = db.query(DBDevice).filter(DBDevice.site_id == site_id).count()
    if devices > 0:
        raise HTTPException(status_code=400, detail="该网点下存在设备，无法删除")

    db.delete(site)
    db.commit()

    return ResponseModel(code=200, message="删除成功")


# ==================== 设备管理接口 ====================
@app.get("/api/devices", response_model=ResponseModel, tags=["设备管理"])
async def get_devices(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    site_id: Optional[int] = Query(None, description="网点ID筛选"),
    status: Optional[DeviceStatus] = Query(None, description="状态筛选"),
    device_type: Optional[str] = Query(None, description="设备类型筛选"),
    db: Session = Depends(get_db)
):
    """
    获取设备列表

    - **page**: 页码
    - **page_size**: 每页数量
    - **keyword**: 搜索关键词（设备名称或编号）
    - **site_id**: 网点ID筛选
    - **status**: 状态筛选
    - **device_type**: 设备类型筛选
    """
    query = db.query(DBDevice)

    # 筛选
    if keyword:
        query = query.filter(
            (DBDevice.name.contains(keyword)) | (
                DBDevice.code.contains(keyword))
        )
    if site_id:
        query = query.filter(DBDevice.site_id == site_id)
    if status:
        query = query.filter(DBDevice.status == status.value)
    if device_type:
        query = query.filter(DBDevice.type == device_type)

    # 获取总数
    total = query.count()

    # 分页
    devices = query.offset((page - 1) * page_size).limit(page_size).all()

    # 转换为响应格式
    items = []
    for device in devices:
        items.append({
            "id": device.id,
            "code": device.code,
            "name": device.name,
            "type": device.type,
            "status": device.status,
            "site_id": device.site_id,
            "site_name": device.site_name,
            "location": device.location,
            "install_date": device.install_date,
            "manufacturer": device.manufacturer,
            "image_url": device.image_url,
            "model": device.model,
            "voltage": device.voltage,
            "frequency": device.frequency,
            "phase": device.phase,
            "current_temp": device.current_temp,
            "current_voltage": device.current_voltage,
            "current_current": device.current_current
        })

    return ResponseModel(
        code=200,
        message="success",
        data={
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": items
        }
    )


@app.get("/api/devices/{device_id}", response_model=ResponseModel, tags=["设备管理"])
async def get_device_detail(device_id: int, db: Session = Depends(get_db)):
    """获取设备详情"""
    device = db.query(DBDevice).filter(DBDevice.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")

    # 构建设备详情数据
    device_detail = {
        "id": device.id,
        "code": device.code,
        "name": device.name,
        "type": device.type,
        "status": device.status,
        "site_id": device.site_id,
        "site_name": device.site_name,
        "location": device.location,
        "install_date": device.install_date,
        "manufacturer": device.manufacturer,
        "image_url": device.image_url,
        "model": device.model,
        "voltage": device.voltage,
        "frequency": device.frequency,
        "phase": device.phase,
        "current_temp": device.current_temp,
        "current_voltage": device.current_voltage,
        "current_current": device.current_current,
        # 模拟温度趋势数据
        "temp_trend": [
            {"date": "6/1", "value": 40},
            {"date": "6/2", "value": 41},
            {"date": "6/3", "value": 39},
            {"date": "6/4", "value": 43},
            {"date": "6/5", "value": 44},
            {"date": "6/6", "value": 42},
            {"date": "今天", "value": device.current_temp or 42}
        ]
    }

    # 获取保养记录（从保养计划表获取）
    maintenance_plans = db.query(DBMaintenancePlan).filter(
        DBMaintenancePlan.device_id == device_id,
        DBMaintenancePlan.status == "completed"
    ).order_by(DBMaintenancePlan.complete_date.desc()).limit(5).all()

    maintenance_records = []
    for plan in maintenance_plans:
        maintenance_records.append({
            "title": plan.title,
            "content": plan.content,
            "inspector": plan.executor,
            "status": "completed",
            "date": plan.complete_date
        })

    device_detail["maintenance_records"] = maintenance_records

    return ResponseModel(code=200, message="success", data=device_detail)


@app.post("/api/devices", response_model=ResponseModel, tags=["设备管理"])
async def create_device(device: DeviceCreate, db: Session = Depends(get_db)):
    """创建设备"""
    # 验证网点是否存在
    site = db.query(DBSite).filter(DBSite.id == device.site_id).first()
    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")

    # 检查设备编号是否已存在
    existing_device = db.query(DBDevice).filter(
        DBDevice.code == device.code).first()
    if existing_device:
        raise HTTPException(status_code=400, detail="设备编号已存在")

    # 创建新设备
    new_device = DBDevice(
        code=device.code,
        name=device.name,
        type=device.type,
        site_id=device.site_id,
        site_name=site.name,
        location=device.location,
        install_date=device.install_date,
        manufacturer=device.manufacturer,
        model=device.model,
        status="normal",
        image_url=None
    )
    db.add(new_device)

    # 更新网点设备数量
    site.total_devices += 1
    site.normal_devices += 1

    db.commit()
    db.refresh(new_device)

    return ResponseModel(code=200, message="创建成功", data={
        "id": new_device.id,
        "code": new_device.code,
        "name": new_device.name,
        "type": new_device.type,
        "status": new_device.status,
        "site_id": new_device.site_id,
        "site_name": new_device.site_name,
        "location": new_device.location,
        "install_date": new_device.install_date,
        "manufacturer": new_device.manufacturer,
        "model": new_device.model,
        "image_url": new_device.image_url
    })


@app.put("/api/devices/{device_id}", response_model=ResponseModel, tags=["设备管理"])
async def update_device(device_id: int, device: DeviceCreate, db: Session = Depends(get_db)):
    """更新设备信息"""
    existing_device = db.query(DBDevice).filter(
        DBDevice.id == device_id).first()

    if not existing_device:
        raise HTTPException(status_code=404, detail="设备不存在")

    # 检查设备编号是否与其他设备重复
    if device.code != existing_device.code:
        duplicate = db.query(DBDevice).filter(
            DBDevice.code == device.code,
            DBDevice.id != device_id
        ).first()
        if duplicate:
            raise HTTPException(status_code=400, detail="设备编号已存在")

    # 如果网点改变，验证新网点是否存在
    if device.site_id != existing_device.site_id:
        new_site = db.query(DBSite).filter(DBSite.id == device.site_id).first()
        if not new_site:
            raise HTTPException(status_code=404, detail="网点不存在")
        existing_device.site_name = new_site.name

    # 保存旧状态用于推送
    old_status = existing_device.status

    # 更新设备信息
    existing_device.code = device.code
    existing_device.name = device.name
    existing_device.type = device.type
    existing_device.site_id = device.site_id
    existing_device.location = device.location
    existing_device.install_date = device.install_date
    existing_device.manufacturer = device.manufacturer
    existing_device.model = device.model

    # 支持更新状态
    if hasattr(device, 'status') and device.status:
        existing_device.status = device.status

    db.commit()
    db.refresh(existing_device)

    # 如果状态发生变化，推送通知
    if old_status != existing_device.status:
        push_service = get_push_service(db)
        await push_service.push_device_status_change(device_id, old_status, existing_device.status)

    return ResponseModel(code=200, message="更新成功", data={
        "id": existing_device.id,
        "code": existing_device.code,
        "name": existing_device.name,
        "type": existing_device.type,
        "status": existing_device.status,
        "site_id": existing_device.site_id,
        "site_name": existing_device.site_name,
        "location": existing_device.location,
        "install_date": existing_device.install_date,
        "manufacturer": existing_device.manufacturer,
        "model": existing_device.model,
        "image_url": existing_device.image_url
    })


@app.patch("/api/devices/{device_id}/status", response_model=ResponseModel, tags=["设备管理"])
async def update_device_status(device_id: int, status: str = Body(..., embed=True), db: Session = Depends(get_db)):
    """更新设备状态（会触发推送通知）"""
    valid_statuses = ["normal", "maintenance", "fault", "disabled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail="无效的设备状态")

    device = db.query(DBDevice).filter(DBDevice.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")

    old_status = device.status
    device.status = status
    db.commit()
    db.refresh(device)

    # 推送状态变更通知
    push_service = get_push_service(db)
    await push_service.push_device_status_change(device_id, old_status, status)

    # 如果是故障状态，额外推送故障告警
    if status == "fault":
        await push_service.push_fault_alert(device_id)

    return ResponseModel(code=200, message="更新成功", data={
        "id": device.id,
        "status": device.status
    })


@app.delete("/api/devices/{device_id}", response_model=ResponseModel, tags=["设备管理"])
async def delete_device(device_id: int, db: Session = Depends(get_db)):
    """删除设备"""
    device = db.query(DBDevice).filter(DBDevice.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")

    # 获取关联的网点
    site = db.query(DBSite).filter(DBSite.id == device.site_id).first()

    # 删除设备
    db.delete(device)

    # 更新网点设备数量
    if site:
        site.total_devices -= 1
        # 根据设备状态更新对应的计数
        if device.status == "normal":
            site.normal_devices = max(0, site.normal_devices - 1)
        elif device.status == "maintenance":
            site.maintenance_devices = max(0, site.maintenance_devices - 1)
        elif device.status == "fault":
            site.fault_devices = max(0, site.fault_devices - 1)

    db.commit()

    return ResponseModel(code=200, message="删除成功")


# ==================== 巡检记录接口 ====================
@app.get("/api/inspections", response_model=ResponseModel, tags=["巡检记录"])
async def get_inspections(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    site_id: Optional[int] = Query(None, description="网点ID筛选"),
    status: Optional[InspectionStatus] = Query(None, description="状态筛选"),
    inspection_type: Optional[InspectionType] = Query(
        None, description="巡检类型筛选"),
    time_range: Optional[str] = Query(
        None, description="时间范围筛选: today, week, month")
):
    """
    获取巡检记录列表

    - **page**: 页码
    - **page_size**: 每页数量
    - **site_id**: 网点ID筛选
    - **status**: 状态筛选
    - **inspection_type**: 巡检类型筛选
    - **time_range**: 时间范围（today-今日, week-本周, month-本月）
    """
    inspections = fake_db["inspections"].copy()

    # 筛选
    if site_id:
        inspections = [i for i in inspections if i["site_id"] == site_id]
    if status:
        inspections = [i for i in inspections if i["status"] == status]
    if inspection_type:
        inspections = [i for i in inspections if i["type"] == inspection_type]

    # 时间范围筛选
    if time_range:
        now = datetime.now()
        if time_range == "today":
            inspections = [
                i for i in inspections if i["start_time"].date() == now.date()]
        elif time_range == "week":
            week_ago = now - timedelta(days=7)
            inspections = [
                i for i in inspections if i["start_time"] >= week_ago]
        elif time_range == "month":
            month_ago = now - timedelta(days=30)
            inspections = [
                i for i in inspections if i["start_time"] >= month_ago]

    # 转换datetime为字符串 (使用深拷贝避免修改原始数据)
    inspections_copy = copy.deepcopy(inspections)
    for inspection in inspections_copy:
        if isinstance(inspection["start_time"], datetime):
            inspection["start_time"] = inspection["start_time"].strftime(
                "%Y-%m-%d %H:%M")
        if inspection.get("complete_time") and isinstance(inspection["complete_time"], datetime):
            inspection["complete_time"] = inspection["complete_time"].strftime(
                "%Y-%m-%d %H:%M")

    # 分页
    total = len(inspections_copy)
    start = (page - 1) * page_size
    end = start + page_size
    items = inspections_copy[start:end]

    return ResponseModel(
        code=200,
        message="success",
        data={
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": items
        }
    )


@app.get("/api/inspections/{inspection_id}", response_model=ResponseModel, tags=["巡检记录"])
async def get_inspection_detail(inspection_id: int):
    """获取巡检记录详情"""
    inspection = next(
        (i for i in fake_db["inspections"] if i["id"] == inspection_id), None)

    if not inspection:
        raise HTTPException(status_code=404, detail="巡检记录不存在")

    # 转换datetime
    inspection_copy = inspection.copy()
    if isinstance(inspection["start_time"], datetime):
        inspection_copy["start_time"] = inspection["start_time"].strftime(
            "%Y-%m-%d %H:%M")
    if inspection.get("complete_time") and isinstance(inspection["complete_time"], datetime):
        inspection_copy["complete_time"] = inspection["complete_time"].strftime(
            "%Y-%m-%d %H:%M")

    return ResponseModel(code=200, message="success", data=inspection_copy)


@app.post("/api/inspections", response_model=ResponseModel, tags=["巡检记录"])
async def create_inspection(inspection: InspectionCreate):
    """创建巡检记录"""
    # 验证网点是否存在
    site = next((s for s in fake_db["sites"]
                if s["id"] == inspection.site_id), None)
    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")

    # 如果指定了设备ID，验证设备是否存在
    device_name = None
    if inspection.device_id:
        device = next(
            (d for d in fake_db["devices"] if d["id"] == inspection.device_id), None)
        if not device:
            raise HTTPException(status_code=404, detail="设备不存在")
        device_name = device["name"]

    new_id = max([i["id"] for i in fake_db["inspections"]], default=0) + 1
    user = get_current_user()

    new_inspection = {
        "id": new_id,
        **inspection.dict(),
        "site_name": site["name"],
        "device_name": device_name,
        "inspector": user["name"],
        "status": InspectionStatus.PENDING,
        "start_time": datetime.now(),
        "complete_time": None
    }
    fake_db["inspections"].append(new_inspection)

    # 转换datetime
    result = new_inspection.copy()
    result["start_time"] = result["start_time"].strftime("%Y-%m-%d %H:%M")

    return ResponseModel(code=200, message="创建成功", data=result)


@app.put("/api/inspections/{inspection_id}/complete", response_model=ResponseModel, tags=["巡检记录"])
async def complete_inspection(inspection_id: int):
    """完成巡检"""
    inspection = next(
        (i for i in fake_db["inspections"] if i["id"] == inspection_id), None)

    if not inspection:
        raise HTTPException(status_code=404, detail="巡检记录不存在")

    inspection["status"] = InspectionStatus.COMPLETED
    inspection["complete_time"] = datetime.now()

    # 转换datetime
    result = inspection.copy()
    if isinstance(result["start_time"], datetime):
        result["start_time"] = result["start_time"].strftime("%Y-%m-%d %H:%M")
    if result.get("complete_time") and isinstance(result["complete_time"], datetime):
        result["complete_time"] = result["complete_time"].strftime(
            "%Y-%m-%d %H:%M")

    return ResponseModel(code=200, message="巡检已完成", data=result)


# ==================== 统计分析接口 ====================
@app.get("/api/statistics/devices", response_model=ResponseModel, tags=["统计分析"])
async def get_device_statistics():
    """获取设备统计数据"""
    total_devices = len(fake_db["devices"])
    normal_count = len([d for d in fake_db["devices"]
                       if d["status"] == DeviceStatus.NORMAL])
    maintenance_count = len(
        [d for d in fake_db["devices"] if d["status"] == DeviceStatus.MAINTENANCE])
    fault_count = len([d for d in fake_db["devices"]
                      if d["status"] == DeviceStatus.FAULT])

    # 按网点统计设备数量
    site_distribution = []
    for site in fake_db["sites"]:
        site_devices = [d for d in fake_db["devices"]
                        if d["site_id"] == site["id"]]
        site_distribution.append({
            "site_name": site["name"],
            "count": len(site_devices)
        })

    # 按类型统计设备数量
    type_distribution = {}
    for device in fake_db["devices"]:
        device_type = device["type"]
        type_distribution[device_type] = type_distribution.get(
            device_type, 0) + 1

    type_dist_list = [{"type": k, "count": v}
                      for k, v in type_distribution.items()]

    return ResponseModel(
        code=200,
        message="success",
        data={
            "status_distribution": {
                "normal": normal_count,
                "maintenance": maintenance_count,
                "fault": fault_count,
                "disabled": 7,
                "total": total_devices
            },
            "site_distribution": site_distribution,
            "type_distribution": type_dist_list
        }
    )


@app.get("/api/statistics/inspections", response_model=ResponseModel, tags=["统计分析"])
async def get_inspection_statistics():
    """获取巡检统计数据"""
    total = len(fake_db["inspections"])
    completed = len([i for i in fake_db["inspections"]
                    if i["status"] == InspectionStatus.COMPLETED])
    in_progress = len([i for i in fake_db["inspections"]
                      if i["status"] == InspectionStatus.IN_PROGRESS])
    pending = len([i for i in fake_db["inspections"]
                  if i["status"] == InspectionStatus.PENDING])

    return ResponseModel(
        code=200,
        message="success",
        data={
            "total": total,
            "completed": completed,
            "in_progress": in_progress,
            "pending": pending,
            "completion_rate": round(completed / total * 100, 2) if total > 0 else 0
        }
    )


# ==================== 健康检查接口 ====================
@app.get("/health", tags=["系统"])
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# ==================== 保养计划接口 ====================
@app.get("/api/maintenance", response_model=ResponseModel, tags=["保养计划"])
async def get_maintenance_plans(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    site_id: Optional[int] = Query(None, description="网点ID筛选"),
    status: Optional[MaintenanceStatus] = Query(None, description="状态筛选"),
    priority: Optional[MaintenancePriority] = Query(None, description="优先级筛选")
):
    """获取保养计划列表"""
    plans = fake_db["maintenance_plans"].copy()

    # 筛选
    if site_id:
        plans = [p for p in plans if p["site_id"] == site_id]
    if status:
        plans = [p for p in plans if p["status"] == status]
    if priority:
        plans = [p for p in plans if p["priority"] == priority]

    # 转换datetime
    plans_copy = copy.deepcopy(plans)
    for plan in plans_copy:
        if isinstance(plan["created_at"], datetime):
            plan["created_at"] = plan["created_at"].strftime("%Y-%m-%d %H:%M")

    # 分页
    total = len(plans_copy)
    start = (page - 1) * page_size
    end = start + page_size
    items = plans_copy[start:end]

    return ResponseModel(code=200, message="success", data={"total": total, "page": page, "page_size": page_size, "items": items})


@app.get("/api/maintenance/{plan_id}", response_model=ResponseModel, tags=["保养计划"])
async def get_maintenance_detail(plan_id: int):
    """获取保养计划详情"""
    plan = next(
        (p for p in fake_db["maintenance_plans"] if p["id"] == plan_id), None)
    if not plan:
        raise HTTPException(status_code=404, detail="保养计划不存在")

    plan_copy = copy.deepcopy(plan)
    if isinstance(plan_copy["created_at"], datetime):
        plan_copy["created_at"] = plan_copy["created_at"].strftime(
            "%Y-%m-%d %H:%M")

    return ResponseModel(code=200, message="success", data=plan_copy)


@app.post("/api/maintenance", response_model=ResponseModel, tags=["保养计划"])
async def create_maintenance_plan(plan: MaintenancePlanCreate):
    """创建保养计划"""
    site = next((s for s in fake_db["sites"] if s["id"] == plan.site_id), None)
    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")

    device_name = None
    if plan.device_id:
        device = next(
            (d for d in fake_db["devices"] if d["id"] == plan.device_id), None)
        if not device:
            raise HTTPException(status_code=404, detail="设备不存在")
        device_name = device["name"]

    new_id = max([p["id"]
                 for p in fake_db["maintenance_plans"]], default=0) + 1
    new_plan = {
        "id": new_id,
        **plan.dict(),
        "site_name": site["name"],
        "device_name": device_name,
        "status": MaintenanceStatus.PENDING,
        "complete_date": None,
        "created_at": datetime.now()
    }
    fake_db["maintenance_plans"].append(new_plan)

    return ResponseModel(code=200, message="创建成功", data=new_plan)


@app.put("/api/maintenance/{plan_id}/complete", response_model=ResponseModel, tags=["保养计划"])
async def complete_maintenance_plan(plan_id: int):
    """完成保养计划"""
    plan = next(
        (p for p in fake_db["maintenance_plans"] if p["id"] == plan_id), None)
    if not plan:
        raise HTTPException(status_code=404, detail="保养计划不存在")

    plan["status"] = MaintenanceStatus.COMPLETED
    plan["complete_date"] = datetime.now().strftime("%Y-%m-%d")

    return ResponseModel(code=200, message="保养已完成", data=plan)


@app.delete("/api/maintenance/{plan_id}", response_model=ResponseModel, tags=["保养计划"])
async def delete_maintenance_plan(plan_id: int):
    """删除保养计划"""
    plan = next(
        (p for p in fake_db["maintenance_plans"] if p["id"] == plan_id), None)
    if not plan:
        raise HTTPException(status_code=404, detail="保养计划不存在")

    fake_db["maintenance_plans"].remove(plan)
    return ResponseModel(code=200, message="删除成功")


# ==================== 通知接口 ====================
@app.get("/api/notifications", response_model=ResponseModel, tags=["通知"])
async def get_notifications(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    type: Optional[NotificationType] = Query(None, description="类型筛选"),
    is_read: Optional[bool] = Query(None, description="是否已读筛选"),
    db: Session = Depends(get_db)
):
    """获取通知列表"""
    # 构建查询
    query = db.query(DBNotification)

    # 筛选
    if type:
        query = query.filter(DBNotification.type == type.value)
    if is_read is not None:
        query = query.filter(DBNotification.is_read == is_read)

    # 按时间倒序
    query = query.order_by(DBNotification.created_at.desc())

    # 分页
    total = query.count()
    notifications = query.offset((page - 1) * page_size).limit(page_size).all()

    # 转换数据
    items = []
    for n in notifications:
        items.append({
            "id": n.id,
            "title": n.title,
            "content": n.content,
            "type": n.type,
            "is_read": n.is_read,
            "related_id": n.related_id,
            "created_at": n.created_at.strftime("%Y-%m-%d %H:%M") if n.created_at else ""
        })

    return ResponseModel(code=200, message="success", data={"total": total, "page": page, "page_size": page_size, "items": items})


@app.get("/api/notifications/unread-count", response_model=ResponseModel, tags=["通知"])
async def get_unread_count(db: Session = Depends(get_db)):
    """获取未读通知数量"""
    count = db.query(DBNotification).filter(
        DBNotification.is_read == False).count()
    return ResponseModel(code=200, message="success", data={"count": count})


@app.put("/api/notifications/{notification_id}/read", response_model=ResponseModel, tags=["通知"])
async def mark_notification_read(notification_id: int, db: Session = Depends(get_db)):
    """标记通知已读"""
    notification = db.query(DBNotification).filter(
        DBNotification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="通知不存在")

    notification.is_read = True
    db.commit()
    return ResponseModel(code=200, message="标记成功")


@app.put("/api/notifications/read-all", response_model=ResponseModel, tags=["通知"])
async def mark_all_read(db: Session = Depends(get_db)):
    """标记所有通知已读"""
    db.query(DBNotification).update({DBNotification.is_read: True})
    db.commit()
    return ResponseModel(code=200, message="全部标记成功")


@app.delete("/api/notifications/{notification_id}", response_model=ResponseModel, tags=["通知"])
async def delete_notification(notification_id: int, db: Session = Depends(get_db)):
    """删除单条通知"""
    notification = db.query(DBNotification).filter(
        DBNotification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="通知不存在")

    db.delete(notification)
    db.commit()
    return ResponseModel(code=200, message="删除成功")


@app.delete("/api/notifications", response_model=ResponseModel, tags=["通知"])
async def clear_all_notifications(db: Session = Depends(get_db)):
    """清空所有通知"""
    db.query(DBNotification).delete()
    db.commit()
    return ResponseModel(code=200, message="清空成功")


# ==================== 人员管理接口 ====================
@app.get("/api/personnel", response_model=ResponseModel, tags=["人员管理"])
async def get_personnel(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    role: Optional[UserRole] = Query(None, description="角色筛选"),
    department: Optional[str] = Query(None, description="部门筛选"),
    status: Optional[str] = Query(None, description="状态筛选"),
    db: Session = Depends(get_db)
):
    """获取人员列表"""
    query = db.query(DBUser)

    # 筛选
    if keyword:
        query = query.filter(
            (DBUser.name.contains(keyword)) | (
                DBUser.username.contains(keyword))
        )
    if role:
        query = query.filter(DBUser.role == role.value)
    if department:
        query = query.filter(DBUser.department == department)
    if status:
        query = query.filter(DBUser.status == status)

    # 获取总数
    total = query.count()

    # 分页
    users = query.offset((page - 1) * page_size).limit(page_size).all()

    # 转换为响应格式（移除密码）
    items = []
    for user in users:
        items.append({
            "id": user.id,
            "username": user.username,
            "name": user.name,
            "role": user.role,
            "phone": user.phone,
            "email": user.email,
            "department": user.department,
            "sub_department": user.sub_department,
            "position": user.position,
            "avatar": user.avatar,
            "status": user.status,
            "created_at": user.created_at.strftime("%Y-%m-%d %H:%M") if user.created_at else None
        })

    return ResponseModel(code=200, message="success", data={"total": total, "page": page, "page_size": page_size, "items": items})


@app.get("/api/personnel/{person_id}", response_model=ResponseModel, tags=["人员管理"])
async def get_personnel_detail(person_id: int, db: Session = Depends(get_db)):
    """获取人员详情"""
    user = db.query(DBUser).filter(DBUser.id == person_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="人员不存在")

    return ResponseModel(code=200, message="success", data={
        "id": user.id,
        "username": user.username,
        "name": user.name,
        "role": user.role,
        "phone": user.phone,
        "email": user.email,
        "department": user.department,
        "sub_department": user.sub_department,
        "position": user.position,
        "avatar": user.avatar,
        "status": user.status,
        "created_at": user.created_at.strftime("%Y-%m-%d %H:%M") if user.created_at else None
    })


@app.post("/api/personnel", response_model=ResponseModel, tags=["人员管理"])
async def create_personnel(person: PersonnelCreate, db: Session = Depends(get_db)):
    """创建人员"""
    # 检查用户名是否已存在
    existing_user = db.query(DBUser).filter(
        DBUser.username == person.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")

    # 创建新用户
    new_user = DBUser(
        username=person.username,
        password=person.password,
        name=person.name,
        role=person.role.value,
        phone=person.phone,
        email=person.email,
        department=person.department,
        sub_department=person.sub_department,
        position=person.position,
        avatar=None,
        status="active"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return ResponseModel(code=200, message="创建成功", data={
        "id": new_user.id,
        "username": new_user.username,
        "name": new_user.name,
        "role": new_user.role,
        "phone": new_user.phone,
        "email": new_user.email,
        "department": new_user.department,
        "sub_department": new_user.sub_department,
        "position": new_user.position,
        "avatar": new_user.avatar,
        "status": new_user.status,
        "created_at": new_user.created_at.strftime("%Y-%m-%d %H:%M") if new_user.created_at else None
    })


@app.put("/api/personnel/{person_id}", response_model=ResponseModel, tags=["人员管理"])
async def update_personnel(person_id: int, person: PersonnelUpdate, db: Session = Depends(get_db)):
    """更新人员信息"""
    existing_user = db.query(DBUser).filter(DBUser.id == person_id).first()
    if not existing_user:
        raise HTTPException(status_code=404, detail="人员不存在")

    # 更新字段
    update_data = person.dict(exclude_unset=True)
    if "role" in update_data and update_data["role"]:
        update_data["role"] = update_data["role"].value

    for key, value in update_data.items():
        setattr(existing_user, key, value)

    db.commit()
    db.refresh(existing_user)

    return ResponseModel(code=200, message="更新成功", data={
        "id": existing_user.id,
        "username": existing_user.username,
        "name": existing_user.name,
        "role": existing_user.role,
        "phone": existing_user.phone,
        "email": existing_user.email,
        "department": existing_user.department,
        "sub_department": existing_user.sub_department,
        "position": existing_user.position,
        "avatar": existing_user.avatar,
        "status": existing_user.status,
        "created_at": existing_user.created_at.strftime("%Y-%m-%d %H:%M") if existing_user.created_at else None
    })


@app.delete("/api/personnel/{person_id}", response_model=ResponseModel, tags=["人员管理"])
async def delete_personnel(person_id: int, db: Session = Depends(get_db)):
    """删除人员"""
    user = db.query(DBUser).filter(DBUser.id == person_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="人员不存在")

    db.delete(user)
    db.commit()
    return ResponseModel(code=200, message="删除成功")


# ==================== 任务管理接口 ====================
@app.get("/api/tasks", response_model=ResponseModel, tags=["任务管理"])
async def get_tasks(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    site_id: Optional[int] = Query(None, description="网点ID筛选"),
    status: Optional[TaskStatus] = Query(None, description="状态筛选"),
    type: Optional[TaskType] = Query(None, description="类型筛选"),
    executor: Optional[str] = Query(None, description="执行人筛选")
):
    """获取任务列表"""
    tasks = fake_db["tasks"].copy()

    # 筛选
    if site_id:
        tasks = [t for t in tasks if t["site_id"] == site_id]
    if status:
        tasks = [t for t in tasks if t["status"] == status]
    if type:
        tasks = [t for t in tasks if t["type"] == type]
    if executor:
        tasks = [t for t in tasks if t["executor"] == executor]

    # 转换datetime
    tasks_copy = copy.deepcopy(tasks)
    for t in tasks_copy:
        if isinstance(t["created_at"], datetime):
            t["created_at"] = t["created_at"].strftime("%Y-%m-%d %H:%M")

    # 分页
    total = len(tasks_copy)
    start = (page - 1) * page_size
    end = start + page_size
    items = tasks_copy[start:end]

    return ResponseModel(code=200, message="success", data={"total": total, "page": page, "page_size": page_size, "items": items})


@app.get("/api/tasks/my-tasks", response_model=ResponseModel, tags=["任务管理"])
async def get_my_tasks(
    executor: str = Query(..., description="执行人姓名")
):
    """获取我的任务"""
    user = get_current_user()
    tasks = [t for t in fake_db["tasks"] if t["executor"] == user["name"]]

    tasks_copy = copy.deepcopy(tasks)
    for t in tasks_copy:
        if isinstance(t["created_at"], datetime):
            t["created_at"] = t["created_at"].strftime("%Y-%m-%d %H:%M")

    return ResponseModel(code=200, message="success", data=tasks_copy)


@app.get("/api/tasks/{task_id}", response_model=ResponseModel, tags=["任务管理"])
async def get_task_detail(task_id: int):
    """获取任务详情"""
    task = next((t for t in fake_db["tasks"] if t["id"] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    task_copy = copy.deepcopy(task)
    if isinstance(task_copy["created_at"], datetime):
        task_copy["created_at"] = task_copy["created_at"].strftime(
            "%Y-%m-%d %H:%M")

    return ResponseModel(code=200, message="success", data=task_copy)


@app.post("/api/tasks", response_model=ResponseModel, tags=["任务管理"])
async def create_task(task: TaskCreate):
    """创建任务"""
    site = next((s for s in fake_db["sites"] if s["id"] == task.site_id), None)
    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")

    device_name = None
    if task.device_id:
        device = next(
            (d for d in fake_db["devices"] if d["id"] == task.device_id), None)
        if not device:
            raise HTTPException(status_code=404, detail="设备不存在")
        device_name = device["name"]

    user = get_current_user()
    new_id = max([t["id"] for t in fake_db["tasks"]], default=0) + 1
    new_task = {
        "id": new_id,
        **task.dict(),
        "site_name": site["name"],
        "device_name": device_name,
        "status": TaskStatus.PENDING,
        "creator": user["name"],
        "complete_date": None,
        "created_at": datetime.now()
    }
    fake_db["tasks"].append(new_task)

    return ResponseModel(code=200, message="创建成功", data=new_task)


@app.put("/api/tasks/{task_id}", response_model=ResponseModel, tags=["任务管理"])
async def update_task(task_id: int, task: TaskUpdate):
    """更新任务"""
    existing_task = next(
        (t for t in fake_db["tasks"] if t["id"] == task_id), None)
    if not existing_task:
        raise HTTPException(status_code=404, detail="任务不存在")

    update_data = task.dict(exclude_unset=True)
    existing_task.update(update_data)

    # 如果状态更新为已完成，添加完成日期
    if task.status == TaskStatus.COMPLETED:
        existing_task["complete_date"] = datetime.now().strftime("%Y-%m-%d")

    return ResponseModel(code=200, message="更新成功", data=existing_task)


@app.put("/api/tasks/{task_id}/complete", response_model=ResponseModel, tags=["任务管理"])
async def complete_task(task_id: int):
    """完成任务"""
    task = next((t for t in fake_db["tasks"] if t["id"] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    task["status"] = TaskStatus.COMPLETED
    task["complete_date"] = datetime.now().strftime("%Y-%m-%d")

    return ResponseModel(code=200, message="任务已完成", data=task)


@app.delete("/api/tasks/{task_id}", response_model=ResponseModel, tags=["任务管理"])
async def delete_task(task_id: int):
    """删除任务"""
    task = next((t for t in fake_db["tasks"] if t["id"] == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    fake_db["tasks"].remove(task)
    return ResponseModel(code=200, message="删除成功")


# ==================== 系统设置接口 ====================
@app.get("/api/settings", response_model=ResponseModel, tags=["系统设置"])
async def get_settings():
    """获取系统设置"""
    settings = fake_db["system_settings"]
    if not settings:
        raise HTTPException(status_code=404, detail="系统设置不存在")

    settings_copy = copy.deepcopy(settings)
    if isinstance(settings_copy["updated_at"], datetime):
        settings_copy["updated_at"] = settings_copy["updated_at"].isoformat()

    return ResponseModel(code=200, message="success", data=settings_copy)


@app.put("/api/settings", response_model=ResponseModel, tags=["系统设置"])
async def update_settings(settings: SystemSettingsUpdate):
    """更新系统设置"""
    if not fake_db["system_settings"]:
        raise HTTPException(status_code=404, detail="系统设置不存在")

    update_data = settings.dict(exclude_unset=True)
    fake_db["system_settings"].update(update_data)
    fake_db["system_settings"]["updated_at"] = datetime.now()

    settings_copy = copy.deepcopy(fake_db["system_settings"])
    if isinstance(settings_copy["updated_at"], datetime):
        settings_copy["updated_at"] = settings_copy["updated_at"].isoformat()

    return ResponseModel(code=200, message="更新成功", data=settings_copy)


# ==================== 收藏管理接口 ====================
@app.get("/api/favorites", response_model=ResponseModel, tags=["收藏管理"])
async def get_favorites(
    user_id: int = Query(..., description="用户ID"),
    favorite_type: Optional[FavoriteType] = Query(None, description="收藏类型筛选"),
    db: Session = Depends(get_db)
):
    """获取用户收藏列表"""
    query = db.query(DBFavorite).filter(DBFavorite.user_id == user_id)

    if favorite_type:
        query = query.filter(DBFavorite.favorite_type == favorite_type.value)

    favorites = query.order_by(DBFavorite.created_at.desc()).all()

    # 获取收藏的网点或设备详情
    favorite_sites = []
    favorite_devices = []

    for fav in favorites:
        if fav.favorite_type == "site":
            site = db.query(DBSite).filter(
                DBSite.id == fav.favorite_id).first()
            if site:
                favorite_sites.append({
                    "id": site.id,
                    "name": site.name,
                    "code": site.code,
                    "address": site.address,
                    "status": site.status
                })
        elif fav.favorite_type == "device":
            device = db.query(DBDevice).filter(
                DBDevice.id == fav.favorite_id).first()
            if device:
                favorite_devices.append({
                    "id": device.id,
                    "name": device.name,
                    "code": device.code,
                    "site_name": device.site_name,
                    "status": device.status
                })

    return ResponseModel(code=200, message="success", data={
        "sites": favorite_sites,
        "devices": favorite_devices
    })


@app.get("/api/favorites/count", response_model=ResponseModel, tags=["收藏管理"])
async def get_favorites_count(
    user_id: int = Query(..., description="用户ID"),
    db: Session = Depends(get_db)
):
    """获取用户收藏数量"""
    count = db.query(DBFavorite).filter(DBFavorite.user_id == user_id).count()
    return ResponseModel(code=200, message="success", data={"count": count})


@app.post("/api/favorites", response_model=ResponseModel, tags=["收藏管理"])
async def add_favorite(
    favorite: FavoriteCreate,
    user_id: int = Query(..., description="用户ID"),
    db: Session = Depends(get_db)
):
    """添加收藏"""
    # 检查是否已收藏
    existing = db.query(DBFavorite).filter(
        DBFavorite.user_id == user_id,
        DBFavorite.favorite_type == favorite.favorite_type.value,
        DBFavorite.favorite_id == favorite.favorite_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="已经收藏过该对象")

    # 验证收藏对象是否存在
    if favorite.favorite_type == FavoriteType.SITE:
        obj = db.query(DBSite).filter(
            DBSite.id == favorite.favorite_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="网点不存在")
    else:
        obj = db.query(DBDevice).filter(
            DBDevice.id == favorite.favorite_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="设备不存在")

    # 创建收藏
    new_favorite = DBFavorite(
        user_id=user_id,
        favorite_type=favorite.favorite_type.value,
        favorite_id=favorite.favorite_id
    )
    db.add(new_favorite)
    db.commit()
    db.refresh(new_favorite)

    return ResponseModel(code=200, message="收藏成功", data={"id": new_favorite.id})


@app.delete("/api/favorites", response_model=ResponseModel, tags=["收藏管理"])
async def remove_favorite(
    user_id: int = Query(..., description="用户ID"),
    favorite_type: FavoriteType = Query(..., description="收藏类型"),
    favorite_id: int = Query(..., description="收藏对象ID"),
    db: Session = Depends(get_db)
):
    """取消收藏"""
    favorite = db.query(DBFavorite).filter(
        DBFavorite.user_id == user_id,
        DBFavorite.favorite_type == favorite_type.value,
        DBFavorite.favorite_id == favorite_id
    ).first()

    if not favorite:
        raise HTTPException(status_code=404, detail="收藏不存在")

    db.delete(favorite)
    db.commit()

    return ResponseModel(code=200, message="取消收藏成功", data=None)


# ==================== 用户信息管理接口 ====================
@app.get("/api/user/profile", response_model=ResponseModel, tags=["用户信息"])
async def get_user_profile(
    user_id: int = Query(..., description="用户ID"),
    db: Session = Depends(get_db)
):
    """获取用户详细信息"""
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    return ResponseModel(code=200, message="success", data={
        "id": user.id,
        "username": user.username,
        "name": user.name,
        "role": user.role,
        "avatar": user.avatar,
        "phone": user.phone,
        "email": user.email,
        "department": user.department,
        "position": user.position,
        "status": user.status
    })


@app.put("/api/user/profile", response_model=ResponseModel, tags=["用户信息"])
async def update_user_profile(
    user_id: int,
    profile: UserProfileUpdate,
    db: Session = Depends(get_db)
):
    """更新用户信息"""
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 更新字段
    update_data = profile.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    return ResponseModel(code=200, message="更新成功", data={
        "id": user.id,
        "username": user.username,
        "name": user.name,
        "role": user.role,
        "avatar": user.avatar,
        "phone": user.phone,
        "email": user.email,
        "department": user.department,
        "position": user.position
    })


@app.put("/api/user/password", response_model=ResponseModel, tags=["用户信息"])
async def change_password(
    user_id: int,
    password_data: PasswordChange,
    db: Session = Depends(get_db)
):
    """修改密码"""
    user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 验证旧密码
    if user.password != password_data.old_password:
        raise HTTPException(status_code=400, detail="旧密码错误")

    # 更新密码
    user.password = password_data.new_password
    db.commit()

    return ResponseModel(code=200, message="密码修改成功")


# ==================== WebSocket 推送 ====================

@app.websocket("/ws/push")
async def websocket_push(websocket: WebSocket, db: Session = Depends(get_db)):
    """
    WebSocket 推送连接端点
    连接方式：ws://host:port/ws/push?token=xxx
    用户连接后会自动订阅个人频道 user:{user_id} 和二级部门频道 sub_dept:{dept}
    也可以订阅其他频道：device:{id}, site:{id}, admin
    """
    # 获取 token 并验证用户
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return

    # 简单验证：token 格式为 "user:{user_id}" 或直接是 user_id
    user_id = token.replace("user:", "")

    # 查询用户二级部门信息
    sub_department = None
    try:
        user = db.query(DBUser).filter(DBUser.id == int(user_id)).first()
        if user:
            sub_department = user.sub_department
    except Exception as e:
        print(f"[WebSocket] 查询用户信息失败：{e}")

    # 建立连接，传入二级部门信息
    connected = await manager.connect(websocket, user_id, sub_department)
    if not connected:
        await websocket.close(code=4002, reason="Connection failed")
        return

    try:
        # 发送欢迎消息
        welcome_message = {
            "type": "connected",
            "user_id": user_id,
            "message": "推送服务已连接",
            "timestamp": datetime.now().isoformat()
        }
        if sub_department:
            welcome_message["sub_department"] = sub_department
            welcome_message["subscribed_channels"] = [
                f"user:{user_id}", f"sub_dept:{sub_department}"]
        else:
            welcome_message["subscribed_channels"] = [f"user:{user_id}"]

        await websocket.send_json(welcome_message)

        # 保持连接并处理订阅请求
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                action = message.get("action")

                if action == "subscribe":
                    channel = message.get("channel")
                    if channel:
                        await manager.subscribe(websocket, channel)
                        await websocket.send_json({
                            "type": "subscribed",
                            "channel": channel,
                            "timestamp": datetime.now().isoformat()
                        })

                elif action == "unsubscribe":
                    channel = message.get("channel")
                    if channel:
                        await manager.unsubscribe(websocket, channel)
                        await websocket.send_json({
                            "type": "unsubscribed",
                            "channel": channel,
                            "timestamp": datetime.now().isoformat()
                        })

                elif action == "ping":
                    await websocket.send_json({
                        "type": "pong",
                        "timestamp": datetime.now().isoformat()
                    })

            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON"
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"[WebSocket] 异常：{e}")
        manager.disconnect(websocket)


@app.get("/api/push/stats", response_model=ResponseModel, tags=["推送"])
async def get_push_stats():
    """获取推送服务统计信息"""
    stats = manager.get_stats()
    return ResponseModel(code=200, message="获取成功", data=stats)


@app.post("/api/push/test", response_model=ResponseModel, tags=["推送"])
async def test_push(
    user_id: int = Body(..., embed=True),
    message: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    """测试推送功能"""
    push_service = get_push_service(db)

    await manager.send_personal(user_id=str(user_id), message={
        "type": "test_message",
        "message": message,
        "timestamp": datetime.now().isoformat()
    })

    return ResponseModel(code=200, message=f"测试消息已推送给用户 {user_id}")


@app.post("/api/push/broadcast", response_model=ResponseModel, tags=["推送"])
async def broadcast_message(
    title: str = Body(..., embed=True),
    content: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    """广播系统消息"""
    push_service = get_push_service(db)
    await push_service.broadcast_system_message(title, content)
    return ResponseModel(code=200, message="广播成功")


@app.post("/api/push/sub-department", response_model=ResponseModel, tags=["推送"])
async def push_to_sub_department(
    sub_department: str = Body(..., embed=True),
    title: str = Body(..., embed=True),
    content: str = Body(..., embed=True),
    level: str = Body("info", embed=True),
    db: Session = Depends(get_db)
):
    """向指定二级部门推送消息"""
    push_service = get_push_service(db)

    await push_service.push_to_sub_department(
        sub_department=sub_department,
        title=title,
        content=content,
        level=level,
        extra_data={"sender": "system"}
    )

    return ResponseModel(
        code=200,
        message=f"消息已推送到二级部门 '{sub_department}'",
        data={"sub_department": sub_department, "title": title}
    )


@app.post("/api/devices/{device_id}/status", response_model=ResponseModel, tags=["推送"])
async def update_device_status_with_push(
    device_id: int,
    status: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    """更新设备状态并推送通知"""
    device = db.query(DBDevice).filter(DBDevice.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")

    old_status = device.status
    device.status = status
    db.commit()

    # 推送状态变更通知
    push_service = get_push_service(db)
    await push_service.push_device_status_change(device_id, old_status, status)

    return ResponseModel(code=200, message="状态已更新并推送")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8889)
