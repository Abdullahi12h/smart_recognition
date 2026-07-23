import json
from channels.generic.websocket import AsyncWebsocketConsumer


class RecognitionConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = "recognition"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def recognition_result(self, event):
        await self.send(text_data=json.dumps({
            "type": "recognition_result",
            "is_known": event.get("is_known"),
            "student_name": event.get("student_name"),
            "confidence": event.get("confidence"),
            "bbox": event.get("bbox"),
            "camera_id": event.get("camera_id"),
            "timestamp": event.get("timestamp"),
        }))
