from motor.motor_asyncio import AsyncIOMotorClient

from config import MONGO_TOKEN, DATABASE_NAME, PREFIX, emojis, card_values, aces, dealer_card, bank_limit, bank_interest

from .utils import Guild, User, BlackJack, Robbery

from pytils import numeral
import datetime

import random

class MongoDB:
    def __init__(self):
        # Connect to the database
        self.client = AsyncIOMotorClient(MONGO_TOKEN)

        self.db = self.client[DATABASE_NAME]
        self.guilds = self.db["guilds"]
        self.users = self.db["users"]
        self.banks = self.db["banks"]
        self.premiums = self.db["premiums"]
        self.blackjacks = self.db["blackjacks"]
        self.robberies = self.db["robberies"]

    async def get_or_create_guild(self, _id: int):
        if await self.guilds.count_documents({"_id": _id}) != 0:
            await self.guilds.update_one({"_id": _id}, {"$set": {"in_server": True}})
        else:
            now = datetime.datetime.now()

            await self.premiums.insert_one(
                {
                    "_id": _id,
                    "expiration_date": now + datetime.timedelta(days=7)
                }
            )
            await self.guilds.insert_one(
                {
                    "_id": _id,
                    "channel_id": None,
                    "prefix": PREFIX,
                    "emoji": emojis["money"],
                    "in_server": True,
                    "date_connected": now,
                    "roles": dict()
                }
            )

        guild_entry = await self.guilds.find_one({"_id": _id})
        premium = await self.premiums.find_one({"_id": _id})
        if premium:
            guild_entry["premium"] = premium["expiration_date"]
        else:
            guild_entry["premium"] = False
        return Guild(**guild_entry)

    async def remove_guild(self, _id: int):
        await self.guilds.update_one({"_id": _id}, {"$set": {"in_server": False}})

    async def get_or_set_prefix(self, _id: int, prefix: str = None):
        guild = await self.get_or_create_guild(_id)

        if guild.prefix != prefix and prefix is not None:
            if len(prefix) > 5:
                guild.prefix = "Этот префикс слишком длинный, максимальная длина - 5"
            else:
                await self.guilds.update_one({"_id": _id}, {"$set": {"prefix": prefix}})
                guild.prefix = f"Новый префикс: {prefix}"

        return guild.prefix

    async def get_or_set_emoji(self, _id: int, emoji: str = None):
        guild = await self.get_or_create_guild(_id)

        if guild.emoji != emoji and emoji is not None:
            if len(emoji) > 50:
                guild.emoji = "Этот эмодзи слишком длинный, максимальная длина - 50"
            else:
                await self.guilds.update_one({"_id": _id}, {"$set": {"emoji": emoji}})
                guild.emoji = f"Новый эмодзи: {emoji}"

        return guild.emoji

    async def get_or_set_channel(self, _id: int, channel_id: str = None):
        guild = await self.get_or_create_guild(_id)

        if guild.channel_id != channel_id and channel_id is not None:
            await self.guilds.update_one(
                {"_id": _id}, {"$set": {"channel_id": channel_id}}
            )
            guild.channel_id = f"Новый канал для казино: <#{channel_id}>"

        return guild.channel_id

    def get_time(self, time):
        remaining_time = (time - datetime.datetime.now()).total_seconds()

        m, _ = divmod(remaining_time, 60)
        h, m = divmod(m, 60)
        d, h = divmod(h, 24)

        result = ""
        if d > 0:
            result += "**%s** %s" % (numeral.get_plural(d, "день, дня, дней"), " ")
        if h > 0:
            result += "**%s** %s" % (numeral.get_plural(h, "час, часа, часов"), " ")
        if m > 0:
            result += "**%s**" % (numeral.get_plural(m, "минута, минуты, минут"))

        if result == "":
            return str(remaining_time)

        return result

    async def take_timely(self, guild_id: int, user_id: int):
        user = await self.get_or_create_user(guild_id, user_id)

        if (datetime.datetime.now() - user.timely).total_seconds() < 21600:
            return False, self.get_time(user.timely + datetime.timedelta(seconds=21600))
        
        amount = random.randint(150, 400)

        await self.users.update_one(
            {"guild_id": guild_id, "user_id": user_id},
            {"$set": {"timely": datetime.datetime.now()}, "$inc": {"cash": amount}},
        )

        return True, amount

    async def _create_bank(self, guild_id: int, user_id: int):
        await self.banks.insert_one(
            {
                "guild_id": guild_id,
                "user_id": user_id,
                "cash": 0,
                "avg": 0,
                "last_take": datetime.datetime.now(),
                "limit": bank_limit
            }
        )

    async def get_bank(self, guild_id: int, user_id: int):
        query = {"guild_id": guild_id, "user_id": user_id}

        if await self.banks.count_documents(query) == 0:
            await self._create_bank(**query)
    
        cash = (await self.banks.find_one(query))["cash"]
        return cash

    async def get_bank_avg(self, guild_id: int, user_id: int):
        query = {"guild_id": guild_id, "user_id": user_id}

        if await self.banks.count_documents(query) == 0:
            await self._create_bank(**query)
    
        avg = (await self.banks.find_one(query))["avg"]
        return avg

    async def get_or_create_user(self, guild_id: int, user_id: int):
        query = {"guild_id": guild_id, "user_id": user_id}

        if await self.users.count_documents(query) == 0:
            await self.users.insert_one(
                {
                    "guild_id": guild_id,
                    "user_id": user_id,
                    "cash": 0,
                    "timely": datetime.datetime.now() - datetime.timedelta(days=7),
                }
            )

        user_entry = await self.users.find_one(query)
        user_entry["bank"] = await self.get_bank(guild_id, user_id)
        return User(**user_entry)

    async def inc_balance(self, guild_id: int, user_id: int, amount: int):
        user = await self.get_or_create_user(guild_id, user_id)

        if amount < 0:
            if user.cash < abs(amount):
                amount = -user.cash

        await self.users.update_one(
            {"guild_id": guild_id, "user_id": user_id}, {"$inc": {"cash": amount}}
        )

        user.cash += amount

        return user.cash
    
    async def inc_bank(self, guild_id: int, user_id: int, amount: int):
        user = await self.get_or_create_user(guild_id, user_id)

        if amount < 0:
            avg = user.bank
        else:
            avg = user.bank + amount

        user.bank += amount

        await self.banks.update_one(
            {"guild_id": guild_id, "user_id": user_id}, {"$inc": {"cash": amount}, "$set": {"avg": avg}}
        )
        return user.bank

    async def get_bank_limit(self, guild_id: int, user_id: int):
        await self.get_or_create_user(guild_id, user_id)
        bank = await self.banks.find_one({"guild_id": guild_id, "user_id": user_id})

        return bank['limit']

    async def up_bank_limit(self, guild_id: int, user_id: int, amount: int):
        user = await self.get_or_create_user(guild_id, user_id)
    
        user.cash -= amount

        await self.users.update_one(
            {"guild_id": guild_id, "user_id": user_id}, {"$inc": {"cash": -amount}}
        )
        await self.banks.update_one(
            {"guild_id": guild_id, "user_id": user_id}, {"$inc": {"limit": amount * 2}}
        )

        limit = await self.get_bank_limit(
            guild_id=guild_id,
            user_id=user_id
        )

        return user.cash, limit

    async def remove_premiums(self):
        async for premium in self.premiums.find():
            if (premium["expiration_date"] - datetime.datetime.now()).total_seconds() < 0:
                await self.premiums.delete_one({"_id": premium["_id"]})

                async for bank in self.banks.find({"guild_id": premium["_id"]}):
                    if bank["cash"] > 0:
                        await self.users.update_one({"user_id": bank['user_id']}, {"$inc": {"cash": bank["cash"]}})
                        
                    if bank["cash"] > 0 or bank["avg"] > 0:
                        await self.banks.update_one({'_id': bank['_id']}, {"$set": {"cash": 0, "avg": 0}})
    
    async def get_premium_expiration_date(self, guild_id: int):
        guild = await self.get_or_create_guild(guild_id)

        if not guild.premium:
            return None
        
        expiration_date = (await self.premiums.find_one({"_id": guild_id}))["expiration_date"]
        
        return expiration_date

    def percentage(self, percent: int, whole: int):
        return int(round((percent * whole) / 100.0, 0))

    async def check_banks(self):
        now = datetime.datetime.now()
        async for bank in self.banks.find():
            if bank["last_take"].day != now.day:
                if bank["avg"] > 0:
                    await self.banks.update_one({"_id": bank["_id"]}, {"$set": {"avg": bank["cash"] -(self.percentage(bank_interest * 100, bank["avg"])), "last_take": now}, "$inc": {"cash": -(self.percentage(bank_interest * 100, bank["avg"]))}})
    
    async def get_top(self, guild_id: int, db):
        return [user async for user in db.find({"guild_id": guild_id}).sort("cash", -1).limit(10)]
 
    async def add_role(self, guild_id: int, role, price: int):
        guild = await self.get_or_create_guild(guild_id)

        if guild.roles.get(str(role.id)):
            return f"В магазине уже **есть** роль {role.mention}"
        
        guild.roles[str(role.id)] = price

        await self.guilds.update_one({"_id": guild_id}, {"$set": {"roles": guild.roles}})

        return f"Роль {role.mention} успешно **добавлена** в магазин за `{price}` {guild.emoji}"
    
    async def remove_role(self, guild_id: int, role_id: int):
        guild = await self.get_or_create_guild(guild_id)

        if not guild.roles.get(str(role_id)):
            return f"В магазине **нету** роли <@&{role_id}>"
        
        del guild.roles[str(role_id)]

        await self.guilds.update_one({"_id": guild_id}, {"$set": {"roles": guild.roles}})

        return f"Роль <@&{role_id}> успешно **удалена** из магазина"
    
    async def get_shop(self, guild_id: int):

        guild = await self.get_or_create_guild(guild_id)

        if len(guild.roles) == 0:
            return None

        return sorted(guild.roles.items(), key=lambda t: -t[1])
    
    async def create_blackjack(self, _id: int, bet: int):
        if await self.blackjacks.count_documents({"_id": _id}) != 0:
            return None

        deck = list(card_values.keys())
        random.shuffle(deck)
        player_hand = [deck.pop(), deck.pop()]
        dealer_hand = [deck.pop(), deck.pop()]

        await self.blackjacks.insert_one({"_id": _id, "deck": deck, "player_hand": player_hand, "dealer_hand": dealer_hand, "bet": bet})
        
        blackjack = BlackJack(_id, deck, player_hand, dealer_hand, bet)
        return blackjack
    
    async def remove_blackjack(self, _id: int):
        await self.blackjacks.delete_one({"_id": _id})
    
    async def edit_blackjack(self, blackjack: BlackJack):
        await self.blackjacks.update_one({"_id": blackjack._id}, {"$set": {"deck": blackjack.deck, "player_hand": blackjack.player_hand, "dealer_hand": blackjack.dealer_hand}})
    
    def get_blackjack_cards(self, blackjack: BlackJack, embed, user, show: bool = False):
        player_total = self.get_total_cards_value(blackjack.player_hand)
        dealer_total = self.get_total_cards_value(blackjack.dealer_hand)

        embed.clear_fields()

        embed.add_field(
            name=f"> {emojis['user']} {user.name}",
            value=f"{' '.join(blackjack.player_hand)}\nTotal: `{player_total}`"
        )

        if show:
            str_dealer_hand = ' '.join(blackjack.dealer_hand) + f"\nTotal: `{dealer_total}`"
        else:
            if blackjack.dealer_hand[1] in aces:
                if blackjack.dealer_hand[0] in aces:
                    last_card_value = 1
                else:
                    last_card_value = 11
            else:
                last_card_value = card_values[blackjack.dealer_hand[1]]
            str_dealer_hand = f"{blackjack.dealer_hand[0]} {dealer_card}\nTotal: `{dealer_total - last_card_value}`"
 
        embed.add_field(
            name=f"> {emojis['user']} Дилер",
            value=str_dealer_hand
        )
        return embed, player_total, dealer_total
    
    def get_total_cards_value(self, cards):
        total = 0
        player_aces_count = 0

        for card in cards:
            if card in aces:
                player_aces_count += 1
            else:
                total += card_values[card]
        
        for _ in range(player_aces_count):
            if total + 11 > 21:
                total += 1
            else:
                total += 11

        return total
        
    async def fatality(self, guild_id, robber_id, victim_id, date, amount: int): #я типо фанат курседа фаталити 
        await self.robberies.insert_one({"guild_id": guild_id, "robber_id": robber_id, "victim_id": victim_id, "amount": amount, "date": date})

    async def rob_user(self, guild_id: int, robber_id: int, victim_id: int):
        await self.get_or_create_user(guild_id, robber_id)
        victim = await self.get_or_create_user(guild_id, victim_id)
        guild = await self.get_or_create_guild(guild_id)

        if victim.cash <= 50:
            return f"<@{robber_id}>, Вы **не можете** ограбить <@{victim_id}>, так как у него **мало** {guild.emoji}."
        
        now = datetime.datetime.now()

        amount = 0

        async for robbery in self.robberies.find({"victim_id": victim_id, "guild_id": guild_id}):
            robbery = Robbery(**robbery)

            if robbery.date.date() == now.date():
                return f"<@{robber_id}>, Вы **не можете** ограбить <@{victim_id}>, так как его сегодня **грабили**.\nСейчас у него в доме идет обыск."
        
        async for robbery in self.robberies.find({"robber_id": robber_id, "guild_id": guild_id}):
            robbery = Robbery(**robbery)

            if robbery.date.date() == now.date():
                return f"<@{robber_id}>, Вы **не можете** ограбить <@{victim_id}>, вы **сегодня уже** кого-то **грабили**.\nВы под подозрениями."

        amount = random.randint(10, victim.cash // 2)

        if random.randint(1, 2) == 1:
            await self.fatality(guild_id, robber_id, victim_id, now, -amount)
            await self.inc_balance(guild_id, robber_id, -amount)
            return f"<@{robber_id}>, Вы **не смогли** ограбить <@{victim_id}> незаметно.\nВас поймали и попросили вернуть `{amount}` {guild.emoji}"

        await self.inc_balance(guild_id, robber_id, amount)
        await self.inc_balance(guild_id, victim_id, -amount)
        await self.fatality(guild_id, robber_id, victim_id, now, amount)

        return f"<@{robber_id}> незаметно **ограбил** <@{victim_id}> на `{amount}` {guild.emoji}"