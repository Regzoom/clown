import discord
from discord.ext import commands

from utils import mongodb
from utils.errors import InvalidChannel, PermissionsDenied, OnlyPremium
from config import MAIN_COLOR


class Listeners(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    def cog_load(self):
        tree = self.bot.tree
        self._old_tree_error = tree.on_error
        tree.on_error = self.on_app_command_error

    def cog_unload(self):
        tree = self.bot.tree
        tree.on_error = self._old_tree_error
    
    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        await self.db.get_or_create_guild(guild.id)
        
        await self.bot.change_presence(
			status=discord.Status.dnd,
			activity= discord.Activity(
				name=f'за {len(self.bot.guilds)} серверами', 
				type=discord.ActivityType.watching
			)
		)

    @commands.Cog.listener()
    async def on_guild_remove(self, guild):
        await self.db.remove_guild(guild.id)

        await self.bot.change_presence(
			status=discord.Status.dnd,
			activity= discord.Activity(
				name=f'за {len(self.bot.guilds)} серверами', 
				type=discord.ActivityType.watching
			)
		)

    async def on_app_command_error(self, interaction: discord.Interaction, error):
        print("ERROR", type(error), error)
        if isinstance(error.__cause__, OnlyPremium):
            embed = discord.Embed(
                title="Ошибка",
                description=f"{interaction.user.mention}, эта команда доступна с `Premium` (Напишите: `/premium buy`, чтобы купить).",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{interaction.user.name}#{interaction.user.discriminator}",
                icon_url=interaction.user.display_avatar,
            )
            embed.set_thumbnail(
                url=interaction.user.display_avatar
            )
            return await interaction.response.send_message(embed=embed, ephemeral=True)
        
        if isinstance(error.__cause__, InvalidChannel):
            if error.__cause__.channel_id is None:
                embed = discord.Embed(
                    title="Ошибка",
                    description=f"{interaction.user.mention}, тут нельзя использовать этого бота!\n\nОвнеру сервера нужно настроить канал командой `/channel #channel`",
                    color=MAIN_COLOR,
                )
                embed.set_footer(
                    text=f"{interaction.user.name}#{interaction.user.discriminator}",
                    icon_url=interaction.user.display_avatar,
                )
                embed.set_thumbnail(
                    url=interaction.user.display_avatar
                )
                return await interaction.response.send_message(embed=embed, ephemeral=True)

            embed = discord.Embed(
                title="Ошибка",
                description=f"{interaction.user.mention}, тут нельзя использовать этого бота!\n\nПопробуй в канале <#{error.__cause__.channel_id}>.",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{interaction.user.name}#{interaction.user.discriminator}",
                icon_url=interaction.user.display_avatar,
            )
            embed.set_thumbnail(
                url=interaction.user.display_avatar
            )
            return await interaction.response.send_message(embed=embed, ephemeral=True)
        
        if isinstance(error.__cause__, PermissionsDenied):
            embed = discord.Embed(
                title="Ошибка",
                description=f"{interaction.user.mention}, у Вас не хватает прав для использования этой команды!",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{interaction.user.name}#{interaction.user.discriminator}",
                icon_url=interaction.user.display_avatar,
            )
            embed.set_thumbnail(
                url=interaction.usert.display_avatar
            )
            return await interaction.response.send_message(embed=embed, ephemeral=True)

    @commands.Cog.listener()
    async def on_command_error(self, ctx: commands.Context, error):
        print("ERROR", type(error), error)
        if isinstance(error, commands.MissingRequiredArgument):
            embed = discord.Embed(
                title="Ошибка",
                description=f"Используйте команду правильно: `{ctx.prefix}{ctx.command.name} {ctx.command.usage}`",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{ctx.author.name}#{ctx.author.discriminator}",
                icon_url=ctx.author.display_avatar,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            return await ctx.reply(embed=embed)

        if isinstance(error, commands.ChannelNotFound):
            embed = discord.Embed(
                title="Ошибка", description=f"Канал не найден!", color=MAIN_COLOR
            )
            embed.set_footer(
                text=f"{ctx.author.name}#{ctx.author.discriminator}",
                icon_url=ctx.author.display_avatar,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            return await ctx.reply(embed=embed)

        if isinstance(error, commands.BadArgument):
            embed = discord.Embed(
                title="Ошибка",
                description=f"Используйте команду правильно: `{ctx.prefix}{ctx.command.name} {ctx.command.usage}`",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{ctx.author.name}#{ctx.author.discriminator}",
                icon_url=ctx.author.display_avatar,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            return await ctx.reply(embed=embed, ephemeral=True)

        if error.__cause__.__cause__:
            error.__cause__ = error.__cause__.__cause__

        if isinstance(error.__cause__, InvalidChannel):
            if error.__cause__.channel_id is None:
                embed = discord.Embed(
                    title="Ошибка",
                    description=f"<@{error.__cause__.user_id}>, тут нельзя использовать этого бота!\n\nОвнеру сервера нужно настроить канал командой `/channel #channel`",
                    color=MAIN_COLOR,
                )
                embed.set_footer(
                    text=f"{ctx.author.name}#{ctx.author.discriminator}",
                    icon_url=ctx.author.display_avatar,
                )
                embed.set_thumbnail(
                    url=ctx.author.display_avatar
                )
                return await ctx.reply(embed=embed, ephemeral=True)

            embed = discord.Embed(
                title="Ошибка",
                description=f"<@{error.__cause__.user_id}>, тут нельзя использовать этого бота!\n\nПопробуй в канале <#{error.__cause__.channel_id}>.",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{ctx.author.name}#{ctx.author.discriminator}",
                icon_url=ctx.author.display_avatar,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            return await ctx.reply(embed=embed, ephemeral=True)

        if isinstance(error.__cause__, PermissionsDenied):
            embed = discord.Embed(
                title="Ошибка",
                description=f"<@{error.__cause__.user_id}>, у Вас не хватает прав для использования этой команды!",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{ctx.author.name}#{ctx.author.discriminator}",
                icon_url=ctx.author.display_avatar,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            return await ctx.reply(embed=embed, ephemeral=True)
        
        if isinstance(error.__cause__, OnlyPremium):
            embed = discord.Embed(
                title="Ошибка",
                description=f"<@{error.__cause__.user_id}>, эта команда доступна с `Premium` (Напишите: `/premium buy`, чтобы купить).",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{ctx.author.name}#{ctx.author.discriminator}",
                icon_url=ctx.author.display_avatar,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            return await ctx.reply(embed=embed, ephemeral=True)

        if isinstance(error.__cause__, commands.MemberNotFound):
            embed = discord.Embed(
                title="Ошибка",
                description=f"<@{error.__cause__.user_id}>, пользователь не найден!",
                color=MAIN_COLOR,
            )
            embed.set_footer(
                text=f"{ctx.author.name}#{ctx.author.discriminator}",
                icon_url=ctx.author.display_avatar,
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            return await ctx.reply(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(Listeners(bot))
