import discord
from discord.ext import commands
from discord import app_commands

from utils import mongodb
from utils.errors import PermissionsDenied
from config import MAIN_COLOR

class Owners(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    @commands.guild_only()
    @commands.hybrid_command(name="channel", usage="[#channel]", description="Изменить канал казино бота")
    @app_commands.describe(channel="Укажите канал, если его нужно изменить")
    async def channel(self, ctx: commands.Context, channel: discord.TextChannel = None):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if channel:
            if ctx.author.id != ctx.guild.owner_id or channel.guild != ctx.guild:
                raise PermissionsDenied(ctx.author.id)

            channel = await self.db.get_or_set_channel(ctx.guild.id, channel.id)
        else:
            if guild.channel_id is None:
                 channel = f"Absent"
            else:
                channel = f"<#{guild.channel_id}>"

        embed = discord.Embed(
            title=f"Канал для казино | {ctx.guild.name}",
            description=f"> {channel}",
            color=MAIN_COLOR,
        )
        embed.set_thumbnail(
			url=ctx.author.display_avatar
		)
        embed.set_footer(
            text=f"{ctx.author.name}#{ctx.author.discriminator}",
            icon_url=ctx.author.display_avatar,
        )
        await ctx.reply(embed=embed)

    @commands.guild_only()
    @commands.hybrid_command(name="prefix", description="Изменить префикс бота", usage="[prefix]")
    @app_commands.describe(prefix="Укажите префикс, если его нужно изменить")
    async def prefix(self, ctx: commands.Context, prefix: str = None):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if prefix:
            if ctx.author.id != ctx.guild.owner_id:
                raise PermissionsDenied(ctx.author.id)

            prefix = await self.db.get_or_set_prefix(ctx.guild.id, prefix)
        else:
            prefix = guild.prefix

        embed = discord.Embed(
            title=f"Префикс | {ctx.guild.name}",
            description=f"> ```{prefix}```",
            color=MAIN_COLOR,
        )
        embed.set_thumbnail(
			url=ctx.author.display_avatar
		)
        embed.set_footer(
            text=f"{ctx.author.name}#{ctx.author.discriminator}",
            icon_url=ctx.author.display_avatar,
        )
        await ctx.reply(embed=embed)

    @commands.guild_only()
    @commands.hybrid_command(
        name="emoji", description="Изменить эмодзи валюты", usage="[emoji]"
    )
    @app_commands.describe(emoji="Укажите emoji, если его нужно изменить")
    async def emoji(self, ctx: commands.Context, emoji: str = None):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if emoji:
            if ctx.author.id != ctx.guild.owner_id:
                raise PermissionsDenied(ctx.author.id)

            emoji = await self.db.get_or_set_emoji(ctx.guild.id, emoji)
        else:
            emoji = guild.emoji

        embed = discord.Embed(
            title=f"Эмодзи | {ctx.guild.name}",
            description=f"> {emoji}",
            color=MAIN_COLOR,
        )
        embed.set_thumbnail(
			url=ctx.author.display_avatar
		)
        embed.set_footer(
            text=f"{ctx.author.name}#{ctx.author.discriminator}",
            icon_url=ctx.author.display_avatar,
        )
        await ctx.reply(embed=embed)


async def setup(bot):
    await bot.add_cog(Owners(bot))
