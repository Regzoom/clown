import json
from datetime import datetime

import asyncio

import socketio

from .utils import Event

sio = socketio.AsyncClient()


class Alert:

	def __init__(self, token):
		self.token = token

	def event(self):
		def decorate(function):
			async def wrapper():

				@sio.on("connect")
				async def on_connect():
					await sio.emit("add-user", {"token": self.token, "type": "alert_widget"})

				@sio.on("donation")
				async def on_message(data):
					data = json.loads(data)

					await function(
						Event(
							data["id"],
							data["alert_type"],
							data["is_shown"],
							json.loads(data["additional_data"]),
							data["billing_system"],
							data["billing_system_type"],
							data["username"],
							data["amount"],
							data["amount_formatted"],
							data["amount_main"],
							data["currency"],
							data["message"],
							datetime.strptime(data["date_created"], "%Y-%m-%d %H:%M:%S"),
							data["emotes"],
							data["ap_id"],
							data["_is_test_alert"],
							data["message_type"],
							data["preset_id"],
							data
						)
					)

				await sio.connect("wss://socket.donationalerts.ru:443", transports="websocket")

			loop = asyncio.get_event_loop()
			loop.run_until_complete(wrapper())
			return loop.run_forever()

		return decorate