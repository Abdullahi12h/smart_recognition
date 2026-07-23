import json
from channels.generic.websocket import AsyncWebsocketConsumer


class AttendanceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = "attendance"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def attendance_update(self, event):
        await self.send(text_data=json.dumps({
            "type": "attendance_update",
            "student_id": event.get("student_id"),
            "student_name": event.get("student_name"),
            "student_code": event.get("student_code"),
            "status": event.get("status"),
            "confidence": event.get("confidence"),
            "timestamp": event.get("timestamp"),
        }))
