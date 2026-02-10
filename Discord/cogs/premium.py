from discord.ext import commands
from discord import app_commands
import discord

from utils import mongodb
from utils.errors import InvalidChannel
from config import MAIN_COLOR, DONATIONALETS_URL, HELP_URL

import datetime

@app_commands.guild_only()
class PremiumGroup(commands.GroupCog, group_name='premium'):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    @app_commands.command(name="info", description="Информация о премиум подписке")
    async def info(self, interaction: discord.Interaction):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)
    
        embed = discord.Embed(
            color= MAIN_COLOR,
            title=f"Premium INFO | {interaction.user.name}#{interaction.user.discriminator}",
            description="```Хочешь играть в казино на максимум? Купи премиум подписку! C ней ты сможешь ложить свои деньги в банк, выдавать и передавать валюту...``````Подписка покупается на сервер!```",
            timestamp=interaction.created_at
        )
        embed.add_field(
            name="> Месяц",
            value="`199₽`"
        )
        embed.add_field(
            name="> 3 месяца",
            value="`499₽`"
        )
        embed.add_field(
            name="> Год",
            value="`1999₽`",
        )
        embed.add_field(
            name="> Навсегда",
            value="`3999₽`",
        )
        embed.set_thumbnail(
            url=interaction.user.display_avatar
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="buy", description="Приобрести премиум подписку")
    async def buy(self, interaction: discord.Interaction):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)

        view = discord.ui.View()

        button = discord.ui.Button(url=DONATIONALETS_URL, label="Оплатить")
        view.add_item(button)

        button = discord.ui.Button(url=HELP_URL, label="Тех. поддержка")
        view.add_item(button)
    
        embed = discord.Embed(
            color = MAIN_COLOR,
            title=f"Premium BUY | {interaction.user.name}#{interaction.user.discriminator}",
            description=f"```Для покупки премиума перейдите по ссылке ниже и укажите в коментарии(при оплате указывайте точную сумму товара.```\n> В комментарий к оплате укажите цифры ниже",
            timestamp=interaction.created_at
        )
        embed.set_thumbnail(
            url=interaction.user.display_avatar
        )

        await interaction.response.send_message(embed=embed)
        await interaction.channel.send(view=view, content=str(interaction.guild.id))

    @app_commands.command(name="status", description="Статус премиум подписки")
    async def status(self, interaction: discord.Interaction):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)

        if not guild.premium:
            premiumDate = "Подписка отсутсвует"
            premStatus = 'Неактивна'
        else:
            expiration_date = await self.db.get_premium_expiration_date(interaction.guild.id)
            now = datetime.datetime.now()
            
            premStatus = 'Активна'
            if (expiration_date - now).days <= 0:
                premiumDate = "Меньше дня"
            elif (expiration_date - now).days >= 1000:
                premiumDate = "∞"
            else:
                premiumDate = self.db.get_time(expiration_date)

        emded = discord.Embed(
            color = MAIN_COLOR,
            title=f"Premium STATUS | {interaction.user.name}#{interaction.user.discriminator}",
            timestamp=interaction.created_at
        )
        emded.add_field(
            name="> STATUS",
            value=f"**`{premStatus}`**"
        )
        if guild.premium:
            emded.add_field(
                name="> До конца подписки осталось",
                value=f"{premiumDate}"
            )
            
        emded.set_thumbnail(
            url=interaction.user.display_avatar
        )
        emded.set_footer(
            icon_url=interaction.user.display_avatar,
            text=interaction.user.name
        )
        
        await interaction.response.send_message(embed=emded)    

async def setup(bot):
    await bot.add_cog(PremiumGroup(bot))