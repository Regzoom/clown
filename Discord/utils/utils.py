from dataclasses import dataclass
from typing import Any

@dataclass
class Guild:
    _id: int
    channel_id: int
    prefix: str
    emoji: str
    in_server: bool
    premium: bool
    date_connected: Any
    roles: dict

@dataclass
class User:
    _id: Any
    guild_id: int
    user_id: int
    cash: int
    bank: int
    timely: Any

@dataclass
class Premium:
    _id: int
    expiration_date: Any

@dataclass
class BlackJack:
    _id: int
    deck: list
    player_hand: list
    dealer_hand: list
    bet: list

@dataclass
class Robbery:
    _id: Any
    guild_id: int
    robber_id: int
    victim_id: int
    amount: int
    date: Any