class InvalidChannel(Exception):
    def __init__(self, channel_id: int, user_id: int):
        self.channel_id = channel_id
        self.user_id = user_id

class OnlyPremium(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id

class PermissionsDenied(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id