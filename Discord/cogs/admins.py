from discord.ext import commands
from discord import app_commands
import discord

from utils.errors import InvalidChannel, PermissionsDenied, OnlyPremium
from utils import mongodb
from config import MAIN_COLOR


class Admins(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    @commands.guild_only()
    @commands.hybrid_command(
        name="award", with_app_command=True, usage="<@пользователь> <сумма>", description="Выдать валюту пользователю"
    )
    @app_commands.describe(member="Пользователь", amount="Сумма")
    async def award(self, ctx: commands.Context, member: discord.Member, amount: int):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)

        if not ctx.author.guild_permissions.administrator:
            raise PermissionsDenied(ctx.author.id)

        if not guild.premium:
            raise OnlyPremium(ctx.author.id)

        if amount <= 0:
            embed = discord.Embed(
                title=f"Выдача валюты | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, выдать можно только положительное количество {guild.emoji}",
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

        await self.db.inc_balance(ctx.guild.id, member.id, amount)

        embed = discord.Embed(
            title=f"Выдача валюты | {ctx.author.name}#{ctx.author.discriminator}",
            description=f"{ctx.author.mention} **выдал** пользователю {member.mention} `{amount}` {guild.emoji}",
            color=MAIN_COLOR,
        )
        embed.set_thumbnail(
			url=member.display_avatar
		)
        embed.set_footer(
			text=ctx.guild.name,
			icon_url=ctx.guild.icon
		)
        return await ctx.reply(embed=embed)

    @commands.guild_only()
    @commands.hybrid_command(
        name="take", with_app_command=True, usage="<@пользователь> <сумма>", description="Забрать у пользователя валюту"
    )
    @app_commands.describe(member="Пользователь", amount="Сумма")
    async def take(self, ctx: commands.Context, member: discord.Member, amount: int):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)

        if not ctx.author.guild_permissions.administrator:
            raise PermissionsDenied(ctx.author.id)

        if not guild.premium:
            raise OnlyPremium(ctx.author.id)
            
        if amount <= 0:
            embed = discord.Embed(
                title=f"Изъятие валюты | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, изьять можно только положительное количество {guild.emoji}",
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

        await self.db.inc_balance(ctx.guild.id, member.id, -amount)

        embed = discord.Embed(
            title=f"Изъятие валюты | {ctx.author.name}#{ctx.author.discriminator}",
            description=f"{ctx.author.mention} **изъял** у пользователя {member.mention} `{amount}` {guild.emoji}",
            color=MAIN_COLOR,
        )
        embed.set_thumbnail(
			url=member.display_avatar
		)
        embed.set_footer(
			text=ctx.guild.name,
			icon_url=ctx.guild.icon
		)
        return await ctx.reply(embed=embed)


async def setup(bot):
    await bot.add_cog(Admins(bot))
