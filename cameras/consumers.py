import json
from channels.generic.websocket import AsyncWebsocketConsumer


class CameraConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.camera_id = self.scope["url_route"]["kwargs"]["camera_id"]
        self.group_name = f"camera_{self.camera_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def camera_frame(self, event):
        await self.send(text_data=json.dumps({
            "type": "camera_frame",
            "frame": event.get("frame"),
            "timestamp": event.get("timestamp"),
            "results": event.get("results", []),
        }))
