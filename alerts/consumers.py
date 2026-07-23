import json
from channels.generic.websocket import AsyncWebsocketConsumer


class AlertConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = "alerts"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def new_alert(self, event):
        await self.send(text_data=json.dumps({
            "type": "new_alert",
            "alert_id": event.get("alert_id"),
            "title": event.get("title"),
            "message": event.get("message"),
            "alert_type": event.get("alert_type"),
            "timestamp": event.get("timestamp"),
        }))

    async def alarm_trigger(self, event):
        await self.send(text_data=json.dumps({
            "type": "alarm_trigger",
            "alarm_type": event.get("alarm_type"),
            "message": event.get("message"),
        }))

    async def alarm_stop(self, event):
        await self.send(text_data=json.dumps({
            "type": "alarm_stop",
            "message": event.get("message"),
        }))

    async def new_notification(self, event):
        await self.send(text_data=json.dumps({
            "type": "new_notification",
            "notification_id": event.get("notification_id"),
            "title": event.get("title"),
            "message": event.get("message"),
            "timestamp": event.get("timestamp"),
        }))
