from discord.ext import commands
from discord import app_commands
import discord

from utils import mongodb 
from utils.errors import InvalidChannel, OnlyPremium
from utils.views import BlackJackView
from config import MAIN_COLOR, max_bet

@app_commands.guild_only()
class BlackjackGroup(commands.GroupCog, group_name='blackjack'):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    @app_commands.command(name="info", description="Информация об игре Blackjack")
    async def info(self, interaction: discord.Interaction):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)

        if not guild.premium:
            raise OnlyPremium(interaction.user.id)

        embed1 = discord.Embed(
            title="Blackjack: Информация",
            description="""
            **
            ```Blackjack, также известный как 21, — популярная карточная игра, в которую играют в казино по всему миру. Цель игры состоит в том, чтобы иметь ценность руки 21 или как можно ближе к 21, не перебирая.```
            ```В целом, Blackjack — это игра удачи и мастерства, и многим игрокам нравятся стратегические элементы игры. Прежде чем играть в казино, важно понять основные правила и стратегии игры в Blackjack.```
            **
            """,
            color=MAIN_COLOR,
        )

        embed2 = discord.Embed(
            title="Blackjack: Правила",
            description="""
            **
            ```В игру обычно играют с одной или несколькими колодами из 52 карт, и каждой карте присваивается определенное количество очков. Пронумерованные карты имеют номинальную стоимость, а лицевые карты (валет, дама и король) приносят по 10 очков каждая. Туз может стоить 1 или 11 очков, в зависимости от того, какое значение более выгодно для игрока.```
            ```В начале игры каждому игроку раздается по две карты лицом вверх, а дилер получает одну карту лицом вверх и одну карту лицом вниз. Игроки могут выбрать «ударить» или получить еще одну карту, чтобы добавить ее в свою руку, или «стоять», или сохранить свою текущую руку. Цель состоит в том, чтобы получить общее значение руки, которое выше, чем у дилера, но меньше или равно 21```
            ```Если рука игрока превышает 21, он разоряется и проигрывает игру. Если дилер вылетает, все оставшиеся игроки выигрывают игру. Если рука дилера выше руки игрока без перебора, игрок проигрывает. Если рука игрока выше руки дилера без перебора, игрок выигрывает. Если рука игрока и рука дилера имеют одинаковое значение, это считается ничьей или «пушем», и ставка игрока возвращается.```
            **
            """,
            color=MAIN_COLOR,
            timestamp=interaction.created_at
        )

        embed2.set_footer(
            icon_url=interaction.guild.icon,
            text=interaction.guild.name
        )

        embeds = [
            embed1, 
            embed2
        ]
        await interaction.response.send_message(embeds=embeds, ephemeral=True)
        
    @app_commands.command(name="play", description="Сыграть в Blackjack")
    @app_commands.describe(bet="Ставка")
    async def play(self, interaction: discord.Interaction, bet: app_commands.Range[int, 50, max_bet]):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)
        
        if not guild.premium:
            raise OnlyPremium(interaction.user.id)

        user = await self.db.get_or_create_user(interaction.guild.id, interaction.user.id)

        if user.cash < bet:
            embed = discord.Embed(
                title=f"BlackJack | {interaction.user.name}#{interaction.user.discriminator}",
                description=f"{interaction.user.mention}, у Вас нет `{bet}` {guild.emoji}",
                color=MAIN_COLOR,
            )
            embed.set_thumbnail(
                url=interaction.user.display_avatar
            )
            embed.set_footer(
                text=interaction.guild.name, 
                icon_url=interaction.guild.icon
            )
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        blackjack = await self.db.create_blackjack(interaction.user.id, bet)

        if blackjack is None:
            embed = discord.Embed(
                title=f"BlackJack | {interaction.user.name}#{interaction.user.discriminator}",
                description=f"{interaction.user.mention}, Вы уже играете в BlackJack",
                color=MAIN_COLOR,
            )
            embed.set_thumbnail(
                url=interaction.user.display_avatar
            )
            embed.set_footer(
                text=interaction.guild.name, 
                icon_url=interaction.guild.icon
            )
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        await interaction.response.defer()

        await self.db.inc_balance(interaction.guild.id, interaction.user.id, -bet)

        embed = discord.Embed(
            title=f"BlackJack | {interaction.user.name}#{interaction.user.discriminator}",
            description=f"**{interaction.user.display_name}** играет на `{bet}` {guild.emoji}",
            color=MAIN_COLOR,
            timestamp=interaction.created_at
        )
        embed.set_thumbnail(
            url=interaction.user.display_avatar
        )
        embed.set_footer(
            text=interaction.guild.name, 
            icon_url=interaction.guild.icon
        )

        embed, player_total, dealer_total = self.db.get_blackjack_cards(blackjack, embed, interaction.user)

        view = discord.utils.MISSING
        if player_total > 21:
            embed, _, _ = self.db.get_blackjack_cards(blackjack, embed, interaction.user, True)
            embed.description = f"**Дилер** выиграл **{interaction.user.display_name}** и **забрал** `{blackjack.bet}` {guild.emoji}"
            await self.db.remove_blackjack(blackjack._id)
        elif dealer_total > 21:
            embed, _, _ = self.db.get_blackjack_cards(blackjack, embed, interaction.user, True)
            await self.db.inc_balance(interaction.guild.id, interaction.user.id, blackjack.bet * 2)
            embed.description = f"**{interaction.user.display_name}** победил и **забрал** `{blackjack.bet}` {guild.emoji}"
            await self.db.remove_blackjack(blackjack._id)
        elif player_total == 21:
            if dealer_total == 21:
                embed, _, _ = self.db.get_blackjack_cards(blackjack, embed, interaction.user, True)
                await self.db.inc_balance(interaction.guild.id, interaction.user.id, blackjack.bet)
                embed.description = f"**Ничья**, `{blackjack.bet}`{guild.emoji} возвращены"
                await self.db.remove_blackjack(blackjack._id)
            else:
                embed, _, _ = self.db.get_blackjack_cards(blackjack, embed, interaction.user, True)
                await self.db.inc_balance(interaction.guild.id, interaction.user.id, blackjack.bet * 2)
                embed.description = f"**{interaction.user.display_name}** победил и **забрал** `{blackjack.bet}` {guild.emoji}"
                await self.db.remove_blackjack(blackjack._id)
        else:
            view = BlackJackView(timeout=20.0, embed=embed, user=interaction.user, blackjack=blackjack, emoji=guild.emoji)

        message = await interaction.followup.send(embed=embed, view=view)
        view.response = message

async def setup(bot):
    await bot.add_cog(BlackjackGroup(bot))