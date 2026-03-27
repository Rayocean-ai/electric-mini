"""
WebSocket 连接管理器
管理所有客户端的 WebSocket 连接，支持按频道推送
"""
from fastapi import WebSocket
from typing import Dict, List, Set
import json
from datetime import datetime


class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        # 存储所有活跃连接：{websocket: user_id}
        self.active_connections: Dict[WebSocket, str] = {}
        # 用户到连接的映射：{user_id: [websocket1, websocket2, ...]}
        self.user_connections: Dict[str, List[WebSocket]] = {}
        # 频道订阅：{channel: [websocket1, websocket2, ...]}
        self.channel_subscriptions: Dict[str, List[WebSocket]] = {}
        # 用户二级部门映射：{user_id: sub_department}
        self.user_sub_departments: Dict[str, str] = {}

    async def connect(self, websocket: WebSocket, user_id: str, sub_department: str = None) -> bool:
        """接受 WebSocket 连接并注册"""
        try:
            await websocket.accept()
            self.active_connections[websocket] = user_id

            # 添加到用户连接列表
            if user_id not in self.user_connections:
                self.user_connections[user_id] = []
            self.user_connections[user_id].append(websocket)

            # 记录用户二级部门
            if sub_department:
                self.user_sub_departments[user_id] = sub_department
                # 自动订阅二级部门频道
                await self.subscribe(websocket, f"sub_dept:{sub_department}")

            # 自动订阅用户个人频道
            await self.subscribe(websocket, f"user:{user_id}")

            print(
                f"[WebSocket] 用户 {user_id} 已连接，当前活跃连接数：{len(self.active_connections)}")
            return True
        except Exception as e:
            print(f"[WebSocket] 连接失败：{e}")
            return False

    def disconnect(self, websocket: WebSocket):
        """断开 WebSocket 连接并清理"""
        if websocket not in self.active_connections:
            return

        user_id = self.active_connections[websocket]

        # 从活跃连接中移除
        del self.active_connections[websocket]

        # 从用户连接列表中移除
        if user_id in self.user_connections:
            self.user_connections[user_id].remove(websocket)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
                # 当用户的所有连接都断开时，清理二级部门映射
                if user_id in self.user_sub_departments:
                    del self.user_sub_departments[user_id]

        # 从所有频道订阅中移除
        for channel in list(self.channel_subscriptions.keys()):
            if websocket in self.channel_subscriptions[channel]:
                self.channel_subscriptions[channel].remove(websocket)
                if not self.channel_subscriptions[channel]:
                    del self.channel_subscriptions[channel]

        print(
            f"[WebSocket] 用户 {user_id} 已断开，当前活跃连接数：{len(self.active_connections)}")

    async def subscribe(self, websocket: WebSocket, channel: str):
        """订阅频道"""
        if channel not in self.channel_subscriptions:
            self.channel_subscriptions[channel] = []

        if websocket not in self.channel_subscriptions[channel]:
            self.channel_subscriptions[channel].append(websocket)
            print(
                f"[WebSocket] 用户 {self.active_connections.get(websocket)} 订阅频道：{channel}")

    async def unsubscribe(self, websocket: WebSocket, channel: str):
        """取消订阅频道"""
        if channel in self.channel_subscriptions:
            if websocket in self.channel_subscriptions[channel]:
                self.channel_subscriptions[channel].remove(websocket)
                if not self.channel_subscriptions[channel]:
                    del self.channel_subscriptions[channel]

    async def send_personal(self, user_id: str, message: dict):
        """向指定用户推送消息（通过用户个人频道）"""
        await self.send_to_channel(f"user:{user_id}", message)

    async def send_to_channel(self, channel: str, message: dict):
        """向指定频道的所有订阅者推送消息"""
        if channel not in self.channel_subscriptions:
            return

        message_json = json.dumps(message, ensure_ascii=False, default=str)
        disconnected = []

        for websocket in self.channel_subscriptions[channel]:
            try:
                await websocket.send_text(message_json)
            except Exception as e:
                print(f"[WebSocket] 推送失败到 {channel}: {e}")
                disconnected.append(websocket)

        # 清理断开的连接
        for ws in disconnected:
            self.disconnect(ws)

    async def broadcast(self, message: dict):
        """向所有连接广播消息"""
        message_json = json.dumps(message, ensure_ascii=False, default=str)
        disconnected = []

        for websocket in list(self.active_connections.keys()):
            try:
                await websocket.send_text(message_json)
            except Exception as e:
                print(f"[WebSocket] 广播失败：{e}")
                disconnected.append(websocket)

        # 清理断开的连接
        for ws in disconnected:
            self.disconnect(ws)

    async def send_device_update(self, device_id: int, update_data: dict):
        """推送设备状态更新"""
        message = {
            "type": "device_update",
            "device_id": device_id,
            "data": update_data,
            "timestamp": datetime.now().isoformat()
        }
        # 推送到设备频道
        await self.send_to_channel(f"device:{device_id}", message)
        # 同时广播给所有管理员
        await self.send_to_channel("admin", message)

    async def send_fault_alert(self, device_id: int, device_name: str, site_name: str):
        """推送设备故障告警"""
        message = {
            "type": "fault_alert",
            "level": "critical",
            "device_id": device_id,
            "device_name": device_name,
            "site_name": site_name,
            "message": f"【严重告警】{site_name} - {device_name} 发生故障",
            "timestamp": datetime.now().isoformat()
        }
        # 推送给所有管理员
        await self.send_to_channel("admin", message)
        # 推送给设备相关频道
        await self.send_to_channel(f"device:{device_id}", message)

    async def send_maintenance_reminder(self, device_id: int, device_name: str, days_left: int):
        """推送保养提醒"""
        message = {
            "type": "maintenance_reminder",
            "level": "warning" if days_left <= 3 else "info",
            "device_id": device_id,
            "device_name": device_name,
            "days_left": days_left,
            "message": f"【保养提醒】{device_name} 的保养计划还有 {days_left} 天到期",
            "timestamp": datetime.now().isoformat()
        }
        await self.send_to_channel("admin", message)
        await self.send_to_channel(f"device:{device_id}", message)

    async def send_inspection_reminder(self, site_id: int, site_name: str, days_left: int):
        """推送巡检提醒"""
        message = {
            "type": "inspection_reminder",
            "level": "warning" if days_left <= 3 else "info",
            "site_id": site_id,
            "site_name": site_name,
            "days_left": days_left,
            "message": f"【巡检提醒】{site_name} 的巡检计划还有 {days_left} 天到期",
            "timestamp": datetime.now().isoformat()
        }
        await self.send_to_channel("admin", message)
        await self.send_to_channel(f"site:{site_id}", message)

    async def send_to_sub_department(self, sub_department: str, message: dict):
        """向指定二级部门的所有在线用户推送消息"""
        channel = f"sub_dept:{sub_department}"
        await self.send_to_channel(channel, message)

    def get_stats(self) -> dict:
        """获取连接统计信息"""
        return {
            "total_connections": len(self.active_connections),
            "unique_users": len(self.user_connections),
            "total_channels": len(self.channel_subscriptions),
            "channels": {ch: len(subs) for ch, subs in self.channel_subscriptions.items()},
            "user_sub_departments": self.user_sub_departments
        }


# 全局单例
manager = ConnectionManager()
