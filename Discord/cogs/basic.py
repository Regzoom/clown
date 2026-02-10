from discord.ext import commands
from discord import app_commands
import discord

from utils import mongodb
from utils.errors import InvalidChannel, OnlyPremium
from config import emojis, MAIN_COLOR

class Basic(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    @commands.guild_only()
    @commands.hybrid_command(name="balance", with_app_command=True, description="Узнать баланс пользователя")
    @app_commands.describe(member="Пользователь")
    async def balance(self, ctx: commands.Context, member: discord.Member = None):
        if not member:
            member = ctx.author

        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)

        user = await self.db.get_or_create_user(ctx.guild.id, member.id)

        embed = discord.Embed(
            title=f"Баланс | {member.name}#{member.discriminator}", 
            color=MAIN_COLOR
        )
        embed.add_field(name=f"> {guild.emoji} Наличные", value=f"```{user.cash}```")
        embed.add_field(name=f"> {emojis['bank']} Банк", value=f"```{user.bank}```")
        embed.set_thumbnail(
            url=member.display_avatar
        )
        embed.set_footer(
            text=ctx.guild.name,
            icon_url=ctx.guild.icon,
        )
        await ctx.reply(embed=embed)

    @commands.guild_only()
    @commands.hybrid_command(name="timely", with_app_command=True, description="Получить временную награду")
    async def timely(self, ctx: commands.Context):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)

        taked, amount = await self.db.take_timely(ctx.guild.id, ctx.author.id)

        if not taked:
            embed = discord.Embed(
                title=f"Временные награда | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, Вы **уже** забрали **временную** награду!\nВы можете получить следующую через {amount}.",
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

        embed = discord.Embed(
            title=f"Временная награда | {ctx.author.name}#{ctx.author.discriminator}",
            color=MAIN_COLOR,
        )
        embed.add_field(
            name="> Вы забрали:",
            value=f"`{amount}` {guild.emoji}"
        )
        embed.set_thumbnail(
            url=ctx.author.display_avatar
        )
        embed.set_footer(
            text="Возвращайтесь через 6 часов"
        )
        await ctx.reply(embed=embed)

    @commands.guild_only()
    @commands.hybrid_command(name="pay", with_app_command=True, usage="<@пользователь> <сумма>", description="Передать пользователю валюту")
    @app_commands.describe(member="Пользователь", amount="Сумма")
    async def pay(self, ctx: commands.Context, member: discord.Member, amount: int):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)

        if not guild.premium:
            raise OnlyPremium(ctx.author.id)

        if amount < 50 or amount > 100000:
            embed = discord.Embed(
                title=f"Передача валюты | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, передать можно только `от 50 до 100.000` {guild.emoji}",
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

        if member == ctx.author:
            embed = discord.Embed(
                title=f"Передача валюты | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, вы не можете передать {guild.emoji} себе!",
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

        if user.cash < amount:
            embed = discord.Embed(
                title=f"Передача валюты | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, у Вас нет `{amount}` {guild.emoji}",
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

        new_balance = await self.db.inc_balance(ctx.guild.id, ctx.author.id, -amount)
        await self.db.inc_balance(ctx.guild.id, member.id, amount)

        embed = discord.Embed(
            title=f"Передача валюты | {ctx.author.name}#{ctx.author.discriminator}",
            description=f"{ctx.author.mention} передал пользователю {member.mention} `{amount}` {guild.emoji}",
            color=MAIN_COLOR,
        )
        embed.set_thumbnail(url=member.display_avatar)
        embed.set_footer(
            text=f"Ваш баланс: {new_balance}", icon_url=ctx.author.display_avatar
        )
        return await ctx.reply(embed=embed)

    @app_commands.guild_only()
    @app_commands.command(name="top", description="Посмотреть топ по балансу")
    @app_commands.choices(
	    where=[
            app_commands.Choice(name="Cash", value="cash"),
            app_commands.Choice(name="Bank", value="bank"),
	    ]
	)
    @app_commands.describe(where="Наличные/Банк")
    async def top(self, interaction: discord.Interaction, where: app_commands.Choice[str]):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)

        if not guild.premium:
            raise OnlyPremium(interaction.user.id)

        if where.value == "cash":
            db = self.db.users
        elif where.value == "bank":
            db = self.db.banks
        else:
            return interaction.response.send_message("Server error")

        embed = discord.Embed(
            title=f'Топ по балансу "{where.name}" | {interaction.guild.name}',
            color=MAIN_COLOR
        )
        embed.set_thumbnail(
            url=interaction.user.display_avatar
        )
        embed.set_footer(
            text=interaction.guild.name, 
            icon_url=interaction.guild.icon
        )
        users = await self.db.get_top(interaction.guild.id, db)
        for user in users:
            member = interaction.guild.get_member(user["user_id"])
            if member:
                name = member.name
            else:
                name = "Member left"
            embed.add_field(
                name=f"№{users.index(user) + 1} | `{name}`",
                value=f"Баланс: `{user['cash']}` {guild.emoji}",
                inline=False,
            )

        await interaction.response.send_message(embed=embed)
    
    @commands.guild_only()
    @commands.hybrid_command(name="rob", with_app_command=True, description="Ограбить пользователя", usage="[@пользователь]")
    @app_commands.describe(member="Пользователь, которого нужно ограбить")
    async def rob(self, ctx: commands.Context, member: discord.Member):
        guild = await self.db.get_or_create_guild(ctx.guild.id)

        if ctx.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, ctx.author.id)
    
        if member == ctx.author:
            embed = discord.Embed(
                title=f"Ограбление | {ctx.author.name}#{ctx.author.discriminator}",
                description=f"{ctx.author.mention}, Вы не можете ограбить себя",
                color=MAIN_COLOR
            )
            embed.set_thumbnail(
                url=ctx.author.display_avatar
            )
            embed.set_footer(
                text=ctx.guild.name, 
                icon_url=ctx.guild.icon
            )
            return await ctx.reply(embed=embed, ephemeral=True)

        embed = discord.Embed(
            title=f"Ограбление | {ctx.author.name}#{ctx.author.discriminator}",
            description=await self.db.rob_user(ctx.guild.id, ctx.author.id, member.id),
            color=MAIN_COLOR
        )
        embed.set_thumbnail(
            url=ctx.author.display_avatar
        )
        embed.set_footer(
            text=ctx.guild.name, 
            icon_url=ctx.guild.icon
        )
        
        await ctx.reply(embed=embed)

async def setup(bot):
    await bot.add_cog(Basic(bot))