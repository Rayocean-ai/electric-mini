"""
电力设备管理系统 - 主应用程序
FastAPI 后端服务
"""
from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
from datetime import datetime, timedelta
import uvicorn

from models import (
    UserLogin, UserInfo, UserStats,
    Site, SiteDetail, SiteCreate,
    Device, DeviceDetail, DeviceCreate,
    Inspection, InspectionCreate,
    DashboardStats, DeviceStatistics,
    ResponseModel, PaginatedResponse,
    DeviceStatus, SiteStatus, InspectionType, InspectionStatus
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


# ==================== 模拟数据存储 ====================
# 实际应用中应使用数据库
fake_db = {
    "users": [
        {"id": 1, "username": "admin", "password": "123456", "name": "王工程师", "role": "工程师", "avatar": None}
    ],
    "sites": [],
    "devices": [],
    "inspections": [],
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


# ==================== 辅助函数 ====================
def get_current_user():
    """获取当前用户（模拟）"""
    return fake_db["users"][0]


# ==================== 用户认证接口 ====================
@app.post("/api/auth/login", response_model=ResponseModel, tags=["用户认证"])
async def login(user_data: UserLogin):
    """
    用户登录
    
    - **username**: 用户名
    - **password**: 密码
    """
    user = next((u for u in fake_db["users"] if u["username"] == user_data.username), None)
    
    if not user or user["password"] != user_data.password:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    return ResponseModel(
        code=200,
        message="登录成功",
        data={
            "token": f"fake_token_{user['id']}",
            "user": {
                "id": user["id"],
                "username": user["username"],
                "name": user["name"],
                "role": user["role"],
                "avatar": user["avatar"]
            }
        }
    )


@app.post("/api/auth/logout", response_model=ResponseModel, tags=["用户认证"])
async def logout():
    """用户登出"""
    return ResponseModel(code=200, message="登出成功")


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
    completed_inspections = len([i for i in fake_db["inspections"] if i["status"] == InspectionStatus.COMPLETED])
    pending_tasks = len([i for i in fake_db["inspections"] if i["status"] != InspectionStatus.COMPLETED])
    
    return ResponseModel(
        code=200,
        message="success",
        data={
            "monthly_inspections": 48,
            "completed_maintenance": completed_inspections,
            "pending_tasks": pending_tasks
        }
    )


# ==================== 仪表盘接口 ====================
@app.get("/api/dashboard/stats", response_model=ResponseModel, tags=["仪表盘"])
async def get_dashboard_stats():
    """获取仪表盘统计数据"""
    total_sites = len(fake_db["sites"])
    total_devices = sum(site["total_devices"] for site in fake_db["sites"])
    maintenance_devices = sum(site["maintenance_devices"] for site in fake_db["sites"])
    fault_devices = sum(site["fault_devices"] for site in fake_db["sites"])
    normal_devices = total_devices - maintenance_devices - fault_devices
    
    return ResponseModel(
        code=200,
        message="success",
        data={
            "total_sites": total_sites,
            "total_devices": total_devices,
            "maintenance_devices": maintenance_devices,
            "fault_devices": fault_devices,
            "site_trend": 2,
            "device_trend": 8,
            "maintenance_trend": 3,
            "fault_trend": -2,
            "device_status_distribution": {
                "normal": normal_devices,
                "maintenance": maintenance_devices,
                "fault": fault_devices,
                "disabled": 7
            },
            "recent_tasks": [
                {
                    "id": 1,
                    "title": "城南变电站设备巡检",
                    "status": "pending",
                    "manager": "李工程师",
                    "deadline": "2023-06-15"
                },
                {
                    "id": 2,
                    "title": "城西变压器维护",
                    "status": "completed",
                    "manager": "王工程师",
                    "complete_date": "2023-06-10"
                }
            ]
        }
    )


# ==================== 网点管理接口 ====================
@app.get("/api/sites", response_model=ResponseModel, tags=["网点管理"])
async def get_sites(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    area: Optional[str] = Query(None, description="区域筛选"),
    status: Optional[SiteStatus] = Query(None, description="状态筛选")
):
    """
    获取网点列表
    
    - **page**: 页码
    - **page_size**: 每页数量
    - **keyword**: 搜索关键词（网点名称或编号）
    - **area**: 区域筛选
    - **status**: 状态筛选
    """
    sites = fake_db["sites"].copy()
    
    # 筛选
    if keyword:
        sites = [s for s in sites if keyword in s["name"] or keyword in s["code"]]
    if area:
        sites = [s for s in sites if s["area"] == area]
    if status:
        sites = [s for s in sites if s["status"] == status]
    
    # 分页
    total = len(sites)
    start = (page - 1) * page_size
    end = start + page_size
    items = sites[start:end]
    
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
async def get_site_detail(site_id: int):
    """获取网点详情"""
    site = next((s for s in fake_db["sites"] if s["id"] == site_id), None)
    
    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")
    
    # 添加额外的详情信息
    site_detail = site.copy()
    site_detail["device_categories"] = [
        {"name": "变压器", "count": 8, "icon": "bolt"},
        {"name": "开关柜", "count": 12, "icon": "plug"},
        {"name": "互感器", "count": 6, "icon": "signal"}
    ]
    site_detail["recent_inspections"] = [
        {
            "title": "日常设备巡检",
            "inspector": "李工程师",
            "status": "completed",
            "date": "2023-06-08"
        },
        {
            "title": "变压器维护",
            "inspector": "王工程师",
            "status": "completed",
            "date": "2023-06-01"
        }
    ]
    
    return ResponseModel(code=200, message="success", data=site_detail)


@app.post("/api/sites", response_model=ResponseModel, tags=["网点管理"])
async def create_site(site: SiteCreate):
    """创建网点"""
    new_id = max([s["id"] for s in fake_db["sites"]], default=0) + 1
    new_site = {
        "id": new_id,
        **site.dict(),
        "status": SiteStatus.NORMAL,
        "total_devices": 0,
        "normal_devices": 0,
        "maintenance_devices": 0,
        "fault_devices": 0,
        "image_url": None
    }
    fake_db["sites"].append(new_site)
    
    return ResponseModel(code=200, message="创建成功", data=new_site)


@app.put("/api/sites/{site_id}", response_model=ResponseModel, tags=["网点管理"])
async def update_site(site_id: int, site: SiteCreate):
    """更新网点信息"""
    existing_site = next((s for s in fake_db["sites"] if s["id"] == site_id), None)
    
    if not existing_site:
        raise HTTPException(status_code=404, detail="网点不存在")
    
    existing_site.update(site.dict())
    
    return ResponseModel(code=200, message="更新成功", data=existing_site)


@app.delete("/api/sites/{site_id}", response_model=ResponseModel, tags=["网点管理"])
async def delete_site(site_id: int):
    """删除网点"""
    site = next((s for s in fake_db["sites"] if s["id"] == site_id), None)
    
    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")
    
    fake_db["sites"].remove(site)
    
    return ResponseModel(code=200, message="删除成功")


# ==================== 设备管理接口 ====================
@app.get("/api/devices", response_model=ResponseModel, tags=["设备管理"])
async def get_devices(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    site_id: Optional[int] = Query(None, description="网点ID筛选"),
    status: Optional[DeviceStatus] = Query(None, description="状态筛选"),
    device_type: Optional[str] = Query(None, description="设备类型筛选")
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
    devices = fake_db["devices"].copy()
    
    # 筛选
    if keyword:
        devices = [d for d in devices if keyword in d["name"] or keyword in d["code"]]
    if site_id:
        devices = [d for d in devices if d["site_id"] == site_id]
    if status:
        devices = [d for d in devices if d["status"] == status]
    if device_type:
        devices = [d for d in devices if d["type"] == device_type]
    
    # 分页
    total = len(devices)
    start = (page - 1) * page_size
    end = start + page_size
    items = devices[start:end]
    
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
async def get_device_detail(device_id: int):
    """获取设备详情"""
    device = next((d for d in fake_db["devices"] if d["id"] == device_id), None)
    
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    # 添加额外的详情信息
    device_detail = device.copy()
    device_detail["temp_trend"] = [
        {"date": "6/1", "value": 40},
        {"date": "6/2", "value": 41},
        {"date": "6/3", "value": 39},
        {"date": "6/4", "value": 43},
        {"date": "6/5", "value": 44},
        {"date": "6/6", "value": 42},
        {"date": "今天", "value": 42}
    ]
    device_detail["maintenance_records"] = [
        {
            "title": "例行维护检查",
            "content": "检查内容: 清洁、紧固、油位检查、温度监测",
            "inspector": "李工程师",
            "status": "completed",
            "date": "2023-05-15"
        },
        {
            "title": "变压器油更换",
            "content": "检查内容: 更换变压器油，油质检测",
            "inspector": "王工程师",
            "status": "completed",
            "date": "2023-02-20"
        }
    ]
    
    return ResponseModel(code=200, message="success", data=device_detail)


@app.post("/api/devices", response_model=ResponseModel, tags=["设备管理"])
async def create_device(device: DeviceCreate):
    """创建设备"""
    # 验证网点是否存在
    site = next((s for s in fake_db["sites"] if s["id"] == device.site_id), None)
    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")
    
    new_id = max([d["id"] for d in fake_db["devices"]], default=0) + 1
    new_device = {
        "id": new_id,
        **device.dict(),
        "site_name": site["name"],
        "status": DeviceStatus.NORMAL,
        "image_url": None
    }
    fake_db["devices"].append(new_device)
    
    # 更新网点设备数量
    site["total_devices"] += 1
    site["normal_devices"] += 1
    
    return ResponseModel(code=200, message="创建成功", data=new_device)


@app.put("/api/devices/{device_id}", response_model=ResponseModel, tags=["设备管理"])
async def update_device(device_id: int, device: DeviceCreate):
    """更新设备信息"""
    existing_device = next((d for d in fake_db["devices"] if d["id"] == device_id), None)
    
    if not existing_device:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    existing_device.update(device.dict())
    
    return ResponseModel(code=200, message="更新成功", data=existing_device)


@app.delete("/api/devices/{device_id}", response_model=ResponseModel, tags=["设备管理"])
async def delete_device(device_id: int):
    """删除设备"""
    device = next((d for d in fake_db["devices"] if d["id"] == device_id), None)
    
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    fake_db["devices"].remove(device)
    
    # 更新网点设备数量
    site = next((s for s in fake_db["sites"] if s["id"] == device["site_id"]), None)
    if site:
        site["total_devices"] -= 1
    
    return ResponseModel(code=200, message="删除成功")


# ==================== 巡检记录接口 ====================
@app.get("/api/inspections", response_model=ResponseModel, tags=["巡检记录"])
async def get_inspections(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    site_id: Optional[int] = Query(None, description="网点ID筛选"),
    status: Optional[InspectionStatus] = Query(None, description="状态筛选"),
    inspection_type: Optional[InspectionType] = Query(None, description="巡检类型筛选"),
    time_range: Optional[str] = Query(None, description="时间范围筛选: today, week, month")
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
            inspections = [i for i in inspections if i["start_time"].date() == now.date()]
        elif time_range == "week":
            week_ago = now - timedelta(days=7)
            inspections = [i for i in inspections if i["start_time"] >= week_ago]
        elif time_range == "month":
            month_ago = now - timedelta(days=30)
            inspections = [i for i in inspections if i["start_time"] >= month_ago]
    
    # 转换datetime为字符串
    for inspection in inspections:
        inspection["start_time"] = inspection["start_time"].strftime("%Y-%m-%d %H:%M")
        if inspection["complete_time"]:
            inspection["complete_time"] = inspection["complete_time"].strftime("%Y-%m-%d %H:%M")
    
    # 分页
    total = len(inspections)
    start = (page - 1) * page_size
    end = start + page_size
    items = inspections[start:end]
    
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
    inspection = next((i for i in fake_db["inspections"] if i["id"] == inspection_id), None)
    
    if not inspection:
        raise HTTPException(status_code=404, detail="巡检记录不存在")
    
    # 转换datetime
    inspection_copy = inspection.copy()
    inspection_copy["start_time"] = inspection["start_time"].strftime("%Y-%m-%d %H:%M")
    if inspection["complete_time"]:
        inspection_copy["complete_time"] = inspection["complete_time"].strftime("%Y-%m-%d %H:%M")
    
    return ResponseModel(code=200, message="success", data=inspection_copy)


@app.post("/api/inspections", response_model=ResponseModel, tags=["巡检记录"])
async def create_inspection(inspection: InspectionCreate):
    """创建巡检记录"""
    # 验证网点是否存在
    site = next((s for s in fake_db["sites"] if s["id"] == inspection.site_id), None)
    if not site:
        raise HTTPException(status_code=404, detail="网点不存在")
    
    # 如果指定了设备ID，验证设备是否存在
    device_name = None
    if inspection.device_id:
        device = next((d for d in fake_db["devices"] if d["id"] == inspection.device_id), None)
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
    inspection = next((i for i in fake_db["inspections"] if i["id"] == inspection_id), None)
    
    if not inspection:
        raise HTTPException(status_code=404, detail="巡检记录不存在")
    
    inspection["status"] = InspectionStatus.COMPLETED
    inspection["complete_time"] = datetime.now()
    
    # 转换datetime
    result = inspection.copy()
    result["start_time"] = result["start_time"].strftime("%Y-%m-%d %H:%M")
    result["complete_time"] = result["complete_time"].strftime("%Y-%m-%d %H:%M")
    
    return ResponseModel(code=200, message="巡检已完成", data=result)


# ==================== 统计分析接口 ====================
@app.get("/api/statistics/devices", response_model=ResponseModel, tags=["统计分析"])
async def get_device_statistics():
    """获取设备统计数据"""
    total_devices = len(fake_db["devices"])
    normal_count = len([d for d in fake_db["devices"] if d["status"] == DeviceStatus.NORMAL])
    maintenance_count = len([d for d in fake_db["devices"] if d["status"] == DeviceStatus.MAINTENANCE])
    fault_count = len([d for d in fake_db["devices"] if d["status"] == DeviceStatus.FAULT])
    
    # 按网点统计设备数量
    site_distribution = []
    for site in fake_db["sites"]:
        site_devices = [d for d in fake_db["devices"] if d["site_id"] == site["id"]]
        site_distribution.append({
            "site_name": site["name"],
            "count": len(site_devices)
        })
    
    # 按类型统计设备数量
    type_distribution = {}
    for device in fake_db["devices"]:
        device_type = device["type"]
        type_distribution[device_type] = type_distribution.get(device_type, 0) + 1
    
    type_dist_list = [{"type": k, "count": v} for k, v in type_distribution.items()]
    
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
    completed = len([i for i in fake_db["inspections"] if i["status"] == InspectionStatus.COMPLETED])
    in_progress = len([i for i in fake_db["inspections"] if i["status"] == InspectionStatus.IN_PROGRESS])
    pending = len([i for i in fake_db["inspections"] if i["status"] == InspectionStatus.PENDING])
    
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


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
