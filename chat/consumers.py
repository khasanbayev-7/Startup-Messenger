import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Room, Message

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if user.is_anonymous:
            await self.close()
            return
        self.room_id = self.scope["url_route"]["kwargs"]["room_id"]
        self.room_group_name = f"chat_{self.room_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data)
        text = data.get("text")
        user = self.scope["user"]
        # save message
        message = await database_sync_to_async(self.create_message)(user, self.room_id, text)
        payload = {
            "id": str(message.id),
            "room": self.room_id,
            "sender": user.username,
            "text": message.text,
            "created_at": message.created_at.isoformat(),
        }
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat.message",
                "message": payload
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event["message"]))

    def create_message(self, user, room_id, text):
        room = Room.objects.get(pk=room_id)
        return Message.objects.create(room=room, sender=user, text=text)
