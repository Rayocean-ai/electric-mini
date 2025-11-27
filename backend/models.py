"""
电力设备管理系统 - 数据模型
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class DeviceStatus(str, Enum):
    """设备状态枚举"""
    NORMAL = "normal"  # 正常运行
    MAINTENANCE = "maintenance"  # 待维护
    FAULT = "fault"  # 故障
    DISABLED = "disabled"  # 停用


class SiteStatus(str, Enum):
    """网点状态枚举"""
    NORMAL = "normal"  # 正常运行
    WARNING = "warning"  # 需关注
    ERROR = "error"  # 有故障


class InspectionType(str, Enum):
    """巡检类型枚举"""
    DAILY = "daily"  # 日常巡检
    MAINTENANCE = "maintenance"  # 维护保养
    FAULT_REPAIR = "fault_repair"  # 故障处理


class InspectionStatus(str, Enum):
    """巡检状态枚举"""
    PENDING = "pending"  # 待处理
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"  # 已完成


# ==================== 用户相关模型 ====================
class UserLogin(BaseModel):
    """用户登录请求"""
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class UserInfo(BaseModel):
    """用户信息"""
    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    name: str = Field(..., description="姓名")
    role: str = Field(..., description="角色")
    avatar: Optional[str] = Field(None, description="头像URL")


class UserStats(BaseModel):
    """用户统计数据"""
    monthly_inspections: int = Field(..., description="本月巡检次数")
    completed_maintenance: int = Field(..., description="已完成维护数")
    pending_tasks: int = Field(..., description="待处理任务数")


# ==================== 网点相关模型 ====================
class Site(BaseModel):
    """网点信息"""
    id: int = Field(..., description="网点ID")
    code: str = Field(..., description="网点编号")
    name: str = Field(..., description="网点名称")
    area: str = Field(..., description="所属区域")
    address: str = Field(..., description="地址")
    status: SiteStatus = Field(..., description="网点状态")
    total_devices: int = Field(..., description="设备总数")
    normal_devices: int = Field(..., description="正常运行设备数")
    maintenance_devices: int = Field(..., description="待维护设备数")
    fault_devices: int = Field(0, description="故障设备数")
    manager: str = Field(..., description="负责人")
    established_date: str = Field(..., description="建成时间")
    image_url: Optional[str] = Field(None, description="网点图片URL")


class SiteDetail(Site):
    """网点详细信息"""
    description: Optional[str] = Field(None, description="网点描述")
    device_categories: List[dict] = Field(default_factory=list, description="设备分类统计")
    recent_inspections: List[dict] = Field(default_factory=list, description="最近巡检记录")


class SiteCreate(BaseModel):
    """创建网点请求"""
    code: str = Field(..., description="网点编号")
    name: str = Field(..., description="网点名称")
    area: str = Field(..., description="所属区域")
    address: str = Field(..., description="地址")
    manager: str = Field(..., description="负责人")
    established_date: str = Field(..., description="建成时间")


# ==================== 设备相关模型 ====================
class Device(BaseModel):
    """设备信息"""
    id: int = Field(..., description="设备ID")
    code: str = Field(..., description="设备编号")
    name: str = Field(..., description="设备名称")
    type: str = Field(..., description="设备类型")
    status: DeviceStatus = Field(..., description="设备状态")
    site_id: int = Field(..., description="所属网点ID")
    site_name: str = Field(..., description="所属网点名称")
    location: str = Field(..., description="安装位置")
    install_date: str = Field(..., description="安装日期")
    manufacturer: Optional[str] = Field(None, description="生产厂商")
    image_url: Optional[str] = Field(None, description="设备图片URL")


class DeviceDetail(Device):
    """设备详细信息"""
    model: Optional[str] = Field(None, description="型号")
    voltage: Optional[str] = Field(None, description="电压")
    frequency: Optional[str] = Field(None, description="频率")
    phase: Optional[str] = Field(None, description="相数")
    current_temp: Optional[float] = Field(None, description="当前温度")
    current_voltage: Optional[float] = Field(None, description="当前电压")
    current_current: Optional[float] = Field(None, description="当前电流")
    temp_trend: Optional[List[dict]] = Field(None, description="温度趋势数据")
    maintenance_records: List[dict] = Field(default_factory=list, description="维护记录")


class DeviceCreate(BaseModel):
    """创建设备请求"""
    code: str = Field(..., description="设备编号")
    name: str = Field(..., description="设备名称")
    type: str = Field(..., description="设备类型")
    site_id: int = Field(..., description="所属网点ID")
    location: str = Field(..., description="安装位置")
    install_date: str = Field(..., description="安装日期")
    manufacturer: Optional[str] = Field(None, description="生产厂商")
    model: Optional[str] = Field(None, description="型号")


# ==================== 巡检相关模型 ====================
class Inspection(BaseModel):
    """巡检记录"""
    id: int = Field(..., description="巡检记录ID")
    title: str = Field(..., description="巡检标题")
    site_id: int = Field(..., description="网点ID")
    site_name: str = Field(..., description="网点名称")
    device_id: Optional[int] = Field(None, description="设备ID")
    device_name: Optional[str] = Field(None, description="设备名称")
    inspector: str = Field(..., description="巡检人")
    type: InspectionType = Field(..., description="巡检类型")
    status: InspectionStatus = Field(..., description="巡检状态")
    device_status: DeviceStatus = Field(..., description="设备状态")
    content: str = Field(..., description="巡检内容及结果")
    images: Optional[List[str]] = Field(None, description="现场照片URL列表")
    start_time: datetime = Field(..., description="开始时间")
    complete_time: Optional[datetime] = Field(None, description="完成时间")


class InspectionCreate(BaseModel):
    """创建巡检记录请求"""
    title: str = Field(..., description="巡检标题")
    site_id: int = Field(..., description="网点ID")
    device_id: Optional[int] = Field(None, description="设备ID")
    type: InspectionType = Field(..., description="巡检类型")
    device_status: DeviceStatus = Field(..., description="设备状态")
    content: str = Field(..., description="巡检内容及结果")
    images: Optional[List[str]] = Field(None, description="现场照片URL列表")


# ==================== 统计相关模型 ====================
class DashboardStats(BaseModel):
    """仪表盘统计数据"""
    total_sites: int = Field(..., description="网点总数")
    total_devices: int = Field(..., description="设备总数")
    maintenance_devices: int = Field(..., description="待维护设备数")
    fault_devices: int = Field(..., description="故障设备数")
    site_trend: int = Field(..., description="网点增长趋势")
    device_trend: int = Field(..., description="设备增长趋势")
    maintenance_trend: int = Field(..., description="待维护增长趋势")
    fault_trend: int = Field(..., description="故障增长趋势")
    device_status_distribution: dict = Field(..., description="设备状态分布")
    recent_tasks: List[dict] = Field(default_factory=list, description="最近任务")


class DeviceStatistics(BaseModel):
    """设备统计数据"""
    status_distribution: dict = Field(..., description="设备状态分布")
    site_distribution: List[dict] = Field(default_factory=list, description="各网点设备数量分布")
    type_distribution: List[dict] = Field(default_factory=list, description="设备类型分布")


# ==================== 通用响应模型 ====================
class ResponseModel(BaseModel):
    """统一响应格式"""
    code: int = Field(200, description="响应代码")
    message: str = Field("success", description="响应消息")
    data: Optional[dict | list] = Field(None, description="响应数据")


class PaginationParams(BaseModel):
    """分页参数"""
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(10, ge=1, le=100, description="每页数量")


class PaginatedResponse(BaseModel):
    """分页响应"""
    total: int = Field(..., description="总数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    items: List[dict] = Field(default_factory=list, description="数据列表")
