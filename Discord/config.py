import os
from dotenv import load_dotenv

# Load from .env file
load_dotenv()

DEV_MODE = False

# Load Discord token from .env file
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

# Set owner ID
OWNERS_IDS = [
    678203623708033024, 
    458666543924903936
]

# Set command prefix
PREFIX = "!"

# Load MongoDB connection token from .env file
MONGO_TOKEN = os.getenv("MONGO_TOKEN")

# Set name of database to use
_db_name = "coins"
if DEV_MODE:
    _db_name = "coins_dev"

DATABASE_NAME = _db_name

MAIN_COLOR = 0x2F3136

# emoji
emojis = {
    "money": "<:money:1076810494163292290>",
    "bank": "<:bank:1076810597259296858>",
    "profit": "<:profit:1076816401932759060>",
    "bet": "<:betting:1076819246832701510>",
    "delete":"<:delete:1076843752414527558>",
    "join":"<:checkmark:1076835878988681236>",
    "pustoi":"<:pustoi:1077233899085770824>",
    "user":"<:user:1078247598713995334>"
}

#bot commands
bot_commands = {
    "default": {
        "/premium info": "Информация о премиум подписке.",
        "/premium buy": "Купить премиум подписку.",
        "/balance": "Баланс пользователя.",
        "/timely": "Получить временную награду.",
        "/conflip": "Сыграть в 'монетку'.",
        "/casino": "Сыгрть в казино.",
        "/rob": "Ограбить пользователя",
        "/bank info": "Информация о функциях банка.",
        "/shop roles": "Посмотреть роли в магазине",
        "/shop buy": "Купить роль из магазина",
    },
    "premium": {
        "/premium status": "Статус премиум подписки",
        "/top": "Топ пользователей по балансу.",
        "/pay": "Первести валюту пользователю.",
        "/wheel": "Сыгрть в колесо удачи.",
        "/bank put":"Положить деньги на счет в банке.",
        "/bank take": "Снять деньги с счета в банке.",
        "/blackjack info": "Посмотреть правила и информацию о Blackjack",
        "/blackjack play": "Сыграть в Blackjack",
    },
    "admin":{
        "/award": "Выдать валюту.",
        "/take": "Забрать у пользователя валюту.",
        "/shop add": "Добавить роль в магазин",
        "/shop remove": "Удалить роль из магазина",
    },
    "owner":{
        "/prefix": "Настроить преффикс бота (/prefix <нужный вам префикс>).",
        "/channel": "Настроить канал казино (/channel <канал который вы хотите сделать основным для казино>).",
    }
}

#prizes in heads and tails
gifs = {
    "Орел": "https://cdn.discordapp.com/attachments/928217923456237581/932625984434344016/orel.gif",
    "Решка": "https://cdn.discordapp.com/attachments/928217923456237581/932625984811855882/reshka.gif"
}

#cads emojis in blackjack
aces = ["<:tuzbybn:1078226211299414026>", "<:tuzcherv:1078227702810693642>", "<:tuzpik:1078227169718829097>", "<:tuztref:1078226718520774686>"]
card_values = {
    aces[1]: 1,
    "<:2cherv:1078227438150103090>": 2,
    "<:3cherv:1078227441690099802>": 3,
    "<:4cherv:1078227443405561866>": 4,
    "<:5chrev:1078227446324809828>": 5,
    "<:6cherv:1078227447734095943>": 6,
    "<:7cherv:1078227450883997696>": 7,
    "<:8cherv:1078227452565925920>": 8,
    "<:9cherv:1078227455636152410>": 9,
    "<:10cherv:1078227457376796702>": 10,
    "<:valetcherv:1078227705595703356>": 10,
    "<:damacherv:1078227460124057630>": 10,
    "<:korolcherv:1078227462519005265>": 10,
    aces[0]: 1,
    "<:2bybn:1078226184371974145>": 2,
    "<:3bybn:1078226186951479338>": 3,
    "<:4bybn:1078226189623230516>": 4,
    "<:5bybn:1078226192416657418>": 5,
    "<:6bybn:1078226193645588502>": 6,
    "<:7bybn:1078226196619350118>": 7,
    "<:8bybn:1078226198171242577>": 8,
    "<:9bybn:1078226199676993566>": 9,
    "<:10bybn:1078226202264866817>": 10,
    "<:valetbybn:1078226204966006804>": 10,
    "<:damabybn:1078226206509498378>": 10,
    "<:korolbybn:1078226208023662592>": 10,
    aces[3]: 1,
    "<:2tref:1078226692771954719>": 2,
    "<:3tref:1078226695787659264>": 3,
    "<:4tref:1078226697616375919>": 4,
    "<:5tref:1078226700074242059>": 5,
    "<:6tref:1078226701819052113>": 6,
    "<:7tref:1078226704637636619>": 7,
    "<:8tref:1078226706135003166>": 8,
    "<:9tref:1078226709075197984>": 9,
    "<:10tref:1078226710920699964>": 10,
    "<:valettref:1078226720357892096>": 10,
    "<:damatref:1078226713902862396>": 10,
    "<:koroltref:1078226715689623552>": 10,
    aces[2]: 1,
    "<:2pik:1078227143819010229>": 2,
    "<:3pik:1078227146260099084>": 3,
    "<:4pik:1078227147895881779>": 4,
    "<:5pik:1078227151016448050>": 5,
    "<:6pik:1078227152824193025>": 6,
    "<:7pik:1078227155957338134>": 7,
    "<:8pik:1078227157731512341>": 8,
    "<:9pik:1078227160298442813>": 9,
    "<:10pik:1078227162206834698>": 10,
    "<:valetpik:1078227171702755358>": 10,
    "<:dampik:1078227165604233216>": 10,
    "<:korolpik:1078227167370031225>": 10,
}

dealer_card = "<:dealer_card:1078315916544192532>"

DONATIONALETS_URL = "https://www.donationalerts.com/r/nejok"
HELP_URL = "https://t.me/JOKUEBOK"

#fishing rods stats
fishingRod = {
    "Дервянная удочка": {
        "price": 500,
        "chance_drop_fish": 0.5,
        "chance_break_rod": 0.3,
        "description":"Аккуратнее, она может сломать в любой момент"
    },
    "Стекловолокный спининг": {
        "price": 5000,
        "chance": 0.01,
        "chance_drop_fish": 0.6,
        "chance_break_rod": 0.2,
        "description": "Самая бюджетная удрочка"
    },
    "Карбоновый спининг": {
        "price": 10000,
        "chance": 1.5,
        "chance_drop_fish": 0.7,
        "chance_break_rod": 0.2,
        "description": "Удочка среднего класса"
    },
    "Композиционный спининг": {
        "price": 30000,
        "chance": 2,
        "chance_drop_fish": 0.7,
        "chance_break_rod": 0.1,
        "description": "Элитная удочка"
    },
    "Везучая удочка": {
        "price": 100000,
        "chance": 20,
        "chance_drop_fish": 0.7,
        "chance_break_rod": 0.0,  
        "description": "Самая удачливая удочка в мире"
    }
}

#variables
max_bet = 100000 #О НЕТ Я ПИШУ НА ПАЙТОНЕ....................................................
bank_interest = 0.05
bank_limit = 500000
