from donationalerts import Alert
from config import DONATIONALERTS_TOKEN, premiums, guilds
import datetime

alert = Alert(DONATIONALERTS_TOKEN)


print('DonationAlerts ready')

@alert.event()
async def new_donation(event):
    amount = int(round(float(event.amount), 0))
    message = event.message
    currency = event.currency

    try:
        message = int(message)
    except:
        return print(f"[LOG] [ERROR] В сообщение пришло не число '{message}'")

    if currency != 'RUB':
        return print(f"[LOG] [ERROR] Донат пришел не в рублях {currency}")

    if await guilds.count_documents({"_id": message}) == 0:
        return print(f"[LOG] [ERROR] Гильдия с таким ID не найдена '{message}'")
         
    if amount in range(190, 210):
        delta = datetime.timedelta(days=30)
    elif amount in range(490, 510):
        delta = datetime.timedelta(days=90)
    elif amount in range(1990, 2010):
        delta = datetime.timedelta(days=365)
    elif amount in range(3990, 4010):
        delta = datetime.timedelta(weeks=10000)
    else:
        return print(f"[LOG] [ERROR] Гильдия '{message}' отправила неправильную сумму '{amount}'")

    expiration_date = datetime.datetime.now() + delta
    
    if await premiums.count_documents({"_id": message}) != 0:
        expiration_date = (await premiums.find_one({"_id": message}))["expiration_date"] + delta
        await premiums.delete_one({"_id": message})

    await premiums.insert_one({"_id": message, "expiration_date": expiration_date})
    
    return print(f"[LOG] Гильдия '{message}' отправила сумму '{amount}' и успешно получила свой Premium")