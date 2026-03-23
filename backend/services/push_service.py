"""
推送服务
负责生成推送消息、筛选接收人、调用推送渠道
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from db_models import (
    Device, DeviceStatus, MaintenancePlan, MaintenanceStatus,
    Inspection, InspectionStatus, Notification, NotificationType,
    User, Site
)
from datetime import datetime, timedelta
from services.websocket_manager import manager
import logging

logger = logging.getLogger(__name__)


class PushService:
    """推送服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def push_device_status_change(self, device_id: int, old_status: str, new_status: str):
        """推送设备状态变更"""
        device = self.db.query(Device).filter(Device.id == device_id).first()
        if not device:
            return
        
        # 状态变更映射
        status_map = {
            DeviceStatus.NORMAL.value: "正常",
            DeviceStatus.MAINTENANCE.value: "维护中",
            DeviceStatus.FAULT.value: "故障",
            DeviceStatus.DISABLED.value: "已禁用"
        }
        
        message = {
            "type": "device_status_change",
            "device_id": device_id,
            "device_name": device.name,
            "site_name": device.site_name,
            "old_status": status_map.get(old_status, old_status),
            "new_status": status_map.get(new_status, new_status),
            "message": f"【状态变更】{device.site_name} - {device.name} 状态变为 {status_map.get(new_status, new_status)}",
            "timestamp": datetime.now().isoformat()
        }
        
        # 推送给设备相关频道和管理员
        await manager.send_to_channel(f"device:{device_id}", message)
        await manager.send_to_channel("admin", message)
        
        # 所有状态变更都创建站内通知
        notification_title = f"设备状态变更：{status_map.get(new_status, new_status)}"
        notification_content = f"{device.site_name} - {device.name} 状态已变更为 {status_map.get(new_status, new_status)}"
        
        # 根据状态类型设置通知类型
        if new_status == DeviceStatus.FAULT.value:
            notify_type = NotificationType.FAULT
            notification_title = "设备故障告警"
            notification_content = f"{device.site_name} 的 {device.name} 发生故障，请立即处理！"
        elif new_status == DeviceStatus.MAINTENANCE.value:
            notify_type = NotificationType.MAINTENANCE
        elif new_status == DeviceStatus.DISABLED.value:
            notify_type = NotificationType.SYSTEM
        else:
            notify_type = NotificationType.SYSTEM
        
        await self._create_notification(
            title=notification_title,
            content=notification_content,
            notify_type=notify_type,
            related_id=device_id
        )
    
    async def push_fault_alert(self, device_id: int):
        """推送设备故障告警"""
        device = self.db.query(Device).filter(Device.id == device_id).first()
        if not device:
            return
        
        await manager.send_fault_alert(
            device_id=device_id,
            device_name=device.name,
            site_name=device.site_name
        )
        
        # 创建站内通知
        await self._create_notification(
            title="设备故障告警",
            content=f"{device.site_name} 的 {device.name} 发生故障，请立即处理！",
            notify_type=NotificationType.FAULT,
            related_id=device_id
        )
    
    async def check_and_push_maintenance_reminders(self):
        """检查并推送保养到期提醒"""
        today = datetime.now().date()
        
        # 查询即将到期的保养计划（14 天内）
        plans = self.db.query(MaintenancePlan).filter(
            and_(
                MaintenancePlan.status == MaintenanceStatus.PENDING.value,
                MaintenancePlan.planned_date >= today.isoformat(),
                MaintenancePlan.planned_date <= (today + timedelta(days=14)).isoformat()
            )
        ).all()
        
        for plan in plans:
            planned_date = datetime.strptime(plan.planned_date, "%Y-%m-%d").date()
            days_left = (planned_date - today).days
            
            # 只在特定天数提醒（14 天、7 天、3 天、当天）
            if days_left in [14, 7, 3, 0]:
                await manager.send_maintenance_reminder(
                    device_id=plan.device_id or 0,
                    device_name=plan.device_name or plan.title,
                    days_left=days_left
                )
    
    async def check_and_push_inspection_reminders(self):
        """检查并推送巡检到期提醒"""
        today = datetime.now().date()
        
        # 查询进行中的巡检任务
        # 这里简化处理，实际应该有巡检计划表
        # 暂时通过系统设置中的提醒天数来推送
        pass
    
    async def push_threshold_alert(self, device_id: int, metric: str, value: float, threshold: float, is_exceeded: bool):
        """推送阈值告警（电压、电流、温度等）"""
        device = self.db.query(Device).filter(Device.id == device_id).first()
        if not device:
            return
        
        metric_map = {
            "temp": "温度",
            "voltage": "电压",
            "current": "电流"
        }
        
        unit_map = {
            "temp": "°C",
            "voltage": "kV",
            "current": "A"
        }
        
        level = "warning" if is_exceeded else "info"
        message = {
            "type": "threshold_alert",
            "level": level,
            "device_id": device_id,
            "device_name": device.name,
            "site_name": device.site_name,
            "metric": metric_map.get(metric, metric),
            "value": value,
            "threshold": threshold,
            "unit": unit_map.get(metric, ""),
            "message": f"【{level.upper()}】{device.site_name} - {device.name} {metric_map.get(metric, metric)}异常：{value}{unit_map.get(metric, '')} (阈值：{threshold}{unit_map.get(metric, '')})",
            "timestamp": datetime.now().isoformat()
        }
        
        await manager.send_to_channel(f"device:{device_id}", message)
        await manager.send_to_channel("admin", message)
        
        if is_exceeded:
            await self._create_notification(
                title=f"设备{metric_map.get(metric, metric)}异常",
                content=message["message"],
                notify_type=NotificationType.FAULT,
                related_id=device_id
            )
    
    async def _create_notification(self, title: str, content: str, notify_type: NotificationType, related_id: int = None):
        """创建站内通知"""
        notification = Notification(
            title=title,
            content=content,
            type=notify_type.value,
            is_read=False,
            related_id=related_id
        )
        self.db.add(notification)
        self.db.commit()
        logger.info(f"[推送服务] 创建站内通知：{title}")
    
    async def broadcast_system_message(self, title: str, content: str):
        """广播系统消息"""
        message = {
            "type": "system_message",
            "title": title,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        await manager.broadcast(message)
        
        await self._create_notification(
            title=title,
            content=content,
            notify_type=NotificationType.SYSTEM
        )


def get_push_service(db: Session) -> PushService:
    """获取推送服务实例"""
    return PushService(db)
