import discord
from discord.ext import commands

from utils import mongodb
from config import MAIN_COLOR, bot_commands


class Info(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    @commands.guild_only()
    @commands.hybrid_command(
        name="help",
        description="Информация о доступных командах бота",
        with_app_command=True,
    )
    async def help(self, ctx: commands.Context):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        embeds = []

        embed = discord.Embed(
            title=f"Команды бота:",
            color=MAIN_COLOR,
            description="\n ".join(
                map(lambda command: f"{command} - `{bot_commands['default'][command]}`", bot_commands["default"].keys())
            ),
            timestamp=ctx.message.created_at,
        )
        embed.set_thumbnail(
			url=ctx.author.display_avatar
		)
        embed.set_footer(
			icon_url=ctx.author.display_avatar,
			text=ctx.author.name
		)
        embeds.append(embed)
        if guild.premium:
            embed = discord.Embed(
                title=f"Premium команды:",
                color=MAIN_COLOR,
                description="\n ".join(
                    map(lambda command: f"{command} - `{bot_commands['premium'][command]}`", bot_commands["premium"].keys())
                ),
                timestamp=ctx.message.created_at,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            embed.set_footer(
                icon_url=ctx.author.display_avatar,
                text=ctx.author.name
            )
            embeds.append(embed)

        if ctx.author.guild_permissions.administrator:
            embed = discord.Embed(
                title=f"Админ команды:",
                color=MAIN_COLOR,
                description="\n ".join(
                    map(lambda command: f"{command} - `{bot_commands['admin'][command]}`", bot_commands["admin"].keys())
                ),
                timestamp=ctx.message.created_at,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            embed.set_footer(
                icon_url=ctx.author.display_avatar,
                text=ctx.author.name
            )
            embeds.append(embed)
        
        if ctx.author.id == ctx.guild.owner_id:
            embed = discord.Embed(
                title=f"Команды овнера:",
                color=MAIN_COLOR,
                description="\n ".join(
                    map(lambda command: f"{command} - `{bot_commands['owner'][command]}`", bot_commands["owner"].keys())
                ),
                timestamp=ctx.message.created_at,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            embed.set_footer(
                icon_url=ctx.author.display_avatar,
                text=ctx.author.name
            )
            embeds.append(embed)

        return await ctx.reply(embeds=embeds)

async def setup(bot):
    await bot.add_cog(Info(bot))
