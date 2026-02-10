from discord.ext import commands
from discord import app_commands
import discord

from utils import mongodb
from utils.errors import InvalidChannel, OnlyPremium
from utils.views import CoinflipStart
from config import emojis, MAIN_COLOR, max_bet

import random
from asyncio import sleep

wheel_now = False

class Games(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    @commands.guild_only()
    @commands.hybrid_command(name="casino", with_app_command=True, usage="<сумма>", description="Сыграть в казино")
    @app_commands.describe(bet="Ставка")
    async def casino(self, ctx: commands.Context, bet: int):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)

        if bet < 50:
            embed = discord.Embed(
                title=f"Казино | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, минимальная ставка `50` {guild.emoji}",
                color=MAIN_COLOR,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            embed.set_footer(
                text=ctx.guild.name,
                icon_url=ctx.guild.icon
            )
            return await ctx.reply(embed=embed, ephemeral=True)

        user = await self.db.get_or_create_user(ctx.guild.id, ctx.author.id)

        if user.cash < bet:
            embed = discord.Embed(
                title=f"Казино | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, у Вас нет `{bet}` {guild.emoji}",
                color=MAIN_COLOR,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            embed.set_footer(
                text=ctx.guild.name, 
                icon_url=ctx.guild.icon
            )
            return await ctx.reply(embed=embed, ephemeral=True)

        coefficients = {
            0: 50,
            0.25: 50,
            0.5: 40,
            1: 30,
            1.25: 20,
            2: 10,
            3: 0.8,
            10: 0.5,
            50: 0.5,
            100: 0.1,
        }

        ratio = random.choices(
            list(coefficients.keys()), weights=coefficients.values()
        )[0]

        win = int(-bet + round(bet * ratio, 0))
        user.cash = await self.db.inc_balance(ctx.guild.id, ctx.author.id, win)

        if bet < 0:
            text = "**проиграли**"
        else:
            text = "**выиграли**"

        embed = discord.Embed(
            title=f"Казино | {ctx.author.name}#{ctx.author.discriminator}",
            description=f"Вы сыграли в казино и {text} **{int(round(bet * ratio, 0))}**\n\nᅠ ᅠ (**{ratio}**x)\n\nСтавка: `{bet}` {guild.emoji}",
            color=MAIN_COLOR,
        )
        embed.set_thumbnail(
            url=ctx.author.display_avatar
        )
        embed.set_footer(
            text=f"Ваш баланс: {user.cash}",
            icon_url=ctx.guild.icon
        )
        return await ctx.reply(embed=embed)

    @commands.guild_only()
    @commands.hybrid_command(name="wheel", with_app_command=True, usage="<сумма>", description="Сыграть в колесо удачи")
    @app_commands.describe(bet="Ставка")
    async def wheel(self, ctx: commands.Context, bet: int):
        global wheel_now

        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)

        if not guild.premium:
            raise OnlyPremium(ctx.author.id)

        try:
            if bet < 50 or bet > max_bet:
                embed = discord.Embed(
                    title=f"Колесо | {ctx.author.name}#{ctx.author.discriminator}",
                    description=f"{ctx.author.mention}, играть в колесо можно только `от 50 до {max_bet}` {guild.emoji}",
                    color=MAIN_COLOR,
                )
                embed.set_thumbnail(
                    url=ctx.author.display_avatar
                )
                embed.set_footer(
                    text=ctx.guild.name, 
                    icon_url=ctx.guild.icon
                )
                return await ctx.reply(embed=embed, ephemeral=True)

            if wheel_now:
                embed = discord.Embed(
                    title=f"Колесо | {ctx.author.name}#{ctx.author.discriminator}",
                    description=f"{ctx.author.mention}, извините, но сейчас уже играют к колесо.",
                    color=MAIN_COLOR,
                )
                embed.set_thumbnail(
                    url=ctx.author.display_avatar
                )
                embed.set_footer(
                    text=ctx.guild.name, icon_url=ctx.guild.icon
                )
                return await ctx.reply(embed=embed, ephemeral=True)

            user = await self.db.get_or_create_user(ctx.guild.id, ctx.author.id)

            if user.cash < bet:
                embed = discord.Embed(
                    title=f"Колесо | {ctx.author.name}#{ctx.author.discriminator}",
                    description=f"{ctx.author.mention}, у Вас нет `{bet}` {guild.emoji}",
                    color=MAIN_COLOR,
                )
                embed.set_thumbnail(
                    url=ctx.author.display_avatar
                )
                embed.set_footer(
                    text=ctx.guild.name, 
                    icon_url=ctx.guild.icon
                )
                return await ctx.reply(embed=embed, ephemeral=True)

            wheel_now = True

            default_coefficients = [round(random.uniform(0, 1), 1) for _ in range(8)] + [round(random.uniform(1, 2), 1) for _ in range(8)] + [round(random.uniform(2, 3), 1) for _ in range(8)]

            weights = [0.3] * 8 + [0.2] * 8 + [0.05] * 8

            coefficients = random.choices(default_coefficients, weights, k=8)
            arrows_emojis = ["⬆️", "↗️", "➡️", "↘️", "⬇️", "↙️", "⬅️", "↖️"]

            def get_wheel(emoji):
                return f"```            {coefficients[0]}\n      {coefficients[1]}         {coefficients[2]}\n\n    {coefficients[3]}     {emoji}     {coefficients[4]}      \n\n      {coefficients[5]}         {coefficients[6]}\n            {coefficients[7]}```"

            spins = random.randint(1, 10)

            embed = discord.Embed(
                title=f"Колесо | {ctx.author.name}#{ctx.author.discriminator}",
                description=get_wheel(arrows_emojis[0]),
                color=MAIN_COLOR,
            )
            embed.set_footer(text=ctx.guild.name, icon_url=ctx.guild.icon)
            message = await ctx.reply(embed=embed)

            last = 0
            for i in range(1, spins + 1):
                while i > len(arrows_emojis) - 1:
                    i -= (len(arrows_emojis))

                last = i
                await sleep(0.5)

                embed = discord.Embed(
                    title=f"Колесо | {ctx.author.name}#{ctx.author.discriminator}",
                    description=get_wheel(arrows_emojis[i]),
                    color=MAIN_COLOR,
                )
                embed.set_footer(
                    text=ctx.guild.name,
                    icon_url=ctx.guild.icon
                )
                await message.edit(embed=embed)

            winnings_coefficient = {0: 0, 1: 2, 2: 4, 3: 6, 4: 7, 5: 5, 6: 3, 7: 1}

            ratio = coefficients[winnings_coefficient[last]]
            win = int(-bet + round(bet * ratio, 0))
            user.cash = await self.db.inc_balance(ctx.guild.id, ctx.author.id, win)

            embed.add_field(
                name=f"{emojis['bet']} Ставка", value=f"```{bet}```", inline=True
            )
            embed.add_field(
                name=f"{emojis['profit']} Вы выиграли",
                value=f"```{int(round(bet * ratio, 0))}```",
                inline=True,
            )
            embed.add_field(
                name=f"{guild.emoji} Баланс", value=f"```{user.cash}```", inline=False
            )
            await message.edit(embed=embed)
        except:
            import traceback
            print(f"[ERROR] Command wheel: {traceback.format_exc()}")

        wheel_now = False


    @commands.guild_only()
    @commands.hybrid_command(name="coinflip", with_app_command=True, usage="<сумма>", description='Играть в "монетку"')
    @app_commands.describe(bet="Ставка")
    async def coinflip(self, ctx: commands.Context, bet: int):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)

        if bet < 50 or bet > max_bet:
            embed = discord.Embed(
                title=f"Монетка | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, играть в монетку можно только `от 50 до {max_bet}` {guild.emoji}",
                color=MAIN_COLOR,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            embed.set_footer(
                text=ctx.guild.name, 
                icon_url=ctx.guild.icon
            )
            return await ctx.reply(embed=embed, ephemeral=True)

        user = await self.db.get_or_create_user(ctx.guild.id, ctx.author.id)

        if user.cash < bet:
            embed = discord.Embed(
                title=f"Монетка | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, у Вас нет `{bet}` {guild.emoji}",
                color=MAIN_COLOR,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            embed.set_footer(
                text=ctx.guild.name, 
                icon_url=ctx.guild.icon
            )
            return await ctx.reply(embed=embed, ephemeral=True)

        await self.db.inc_balance(ctx.guild.id, ctx.author.id, -bet)

        embed = discord.Embed(
            title=f"Бросить монетку | {ctx.author.name}#{ctx.author.discriminator}",
            description=f"{ctx.author.mention}, **выберите** сторону на которую **хотите** поставить ваши `{bet}` {guild.emoji}",
            color=MAIN_COLOR,
            timestamp=ctx.message.created_at
        )

        embed.set_thumbnail(
            url=ctx.author.display_avatar
        )
        embed.set_footer(
            text=ctx.guild.name, 
            icon_url=ctx.guild.icon
        )

        view = CoinflipStart(
            timeout=20.0, 
            embed=embed,
            user=ctx.author,
            bet=bet,
            emoji=guild.emoji
        )
        
        message = await ctx.reply(embed=embed, view=view)
        view.response = message

async def setup(bot):
    await bot.add_cog(Games(bot))
