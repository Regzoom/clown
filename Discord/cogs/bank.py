from discord.ext import commands
from discord import app_commands
import discord

from utils import mongodb
from utils.errors import InvalidChannel, OnlyPremium
from config import MAIN_COLOR, bank_interest, emojis

@app_commands.guild_only()
class BankGroup(commands.GroupCog, group_name='bank'):

	def __init__(self, bot: commands.Bot):
		self.bot = bot
		self.db = mongodb.MongoDB()

	@app_commands.command(name="info", description="Информация о банке")
	async def info(self, interaction: discord.Interaction):
		embed = discord.Embed(
			title=f"Банк INFO | {interaction.user.name}#{interaction.user.discriminator}",
			description=f"> • Каждый день с вашего счета в банке будет **сниматься {bank_interest * 100}%** от максимального количества валюты, лежащей на счету.\n\n> • В банке ваши деньги никто **не сможет украсть**\n\n> • Вы в любой момент можете снять и положить туда **любую сумму**\n\n> • Эта функция доступна при покупке `Premium`",
			timestamp=interaction.created_at,
			color=MAIN_COLOR
		)
		embed.set_thumbnail(
			url=interaction.user.display_avatar
		)
		embed.set_footer(
			text=interaction.guild.name,
			icon_url=interaction.guild.icon,
		)
		await interaction.response.send_message(embed=embed)
	
	@app_commands.command(name="put", description="Положить деньги на счет в банке")
	@app_commands.describe(amount="Количество средств, которые нужно положить в банк")
	async def put(self, interaction: discord.Interaction, amount: app_commands.Range[int, 50, 500000]):
		guild = await self.db.get_or_create_guild(interaction.guild.id)

		if interaction.channel.id != guild.channel_id:
			raise InvalidChannel(guild.channel_id, interaction.user.id)
	
		if not guild.premium:
			raise OnlyPremium(interaction.user.id)

		user = await self.db.get_or_create_user(interaction.guild.id, interaction.user.id)

		if user.cash < amount:
			embed = discord.Embed(
				title=f"Пополнение средств в банке| {interaction.user.name}#{interaction.user.discriminator}",
				description=f"{interaction.user.mention}, у Вас нет `{amount}` {guild.emoji}",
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

		limit = await self.db.get_bank_limit(
			guild_id=interaction.guild.id,
			user_id=interaction.user.id
		)
		if user.bank + amount > limit or user.bank > limit:
			embed = discord.Embed(
				title=f"Пополнение средств в банке | {interaction.user.name}#{interaction.user.discriminator}",
				description=f"{interaction.user.mention}, максимальное количество денег в банке - `{limit}` {guild.emoji}\n\nСейчас у вас в банке `{user.bank}` {guild.emoji}",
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

		user.cash = await self.db.inc_balance(interaction.guild.id, interaction.user.id, -amount)
		await self.db.inc_bank(interaction.guild.id, interaction.user.id, amount)

		embed = discord.Embed(
			title=f"Пополнение средств в банке | {interaction.user.name}#{interaction.user.discriminator}",
			description=f"{interaction.user.mention} пополнил банк на `{amount}` {guild.emoji}",
			color=MAIN_COLOR,
		)
		embed.set_thumbnail(url=interaction.user.display_avatar)
		embed.set_footer(
			text=f"Ваш баланс: {user.cash}", icon_url=interaction.user.display_avatar
		)
		return await interaction.response.send_message(embed=embed)

	@app_commands.command(name="take", description="Снять деньги с счета в банке")
	@app_commands.describe(amount="Количество средств, которые нужно снять из банка")
	async def take(self, interaction: discord.Interaction, amount: app_commands.Range[int, 50, 500000]):
		guild = await self.db.get_or_create_guild(interaction.guild.id)

		if interaction.channel.id != guild.channel_id:
			raise InvalidChannel(guild.channel_id, interaction.user.id)

		if not guild.premium:
			raise OnlyPremium(interaction.user.id)

		user = await self.db.get_or_create_user(interaction.guild.id, interaction.user.id)

		if user.bank < amount:
			embed = discord.Embed(
				title=f"Снятие средств из банка | {interaction.user.name}#{interaction.user.discriminator}",
				description=f"{interaction.user.mention}, у Вас нет `{amount}` {guild.emoji} на счету в банке\n\nСейчас у вас в банке `{user.bank}` {guild.emoji}",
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

		avg = await self.db.get_bank_avg(interaction.guild.id, interaction.user.id)
		save_money = self.db.percentage(3, avg)

		if user.bank - amount < save_money:
			embed = discord.Embed(
				title=f"Снятие средств из банка | {interaction.user.name}#{interaction.user.discriminator}",
				description=f"{interaction.user.mention}, у Вас на счету в банке должно оставаться `{save_money}` {guild.emoji} (3% от максимальной суммы за день)\nПопробуйте снять меньше.",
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

		user.cash = await self.db.inc_balance(interaction.guild.id, interaction.user.id, amount)
		await self.db.inc_bank(interaction.guild.id, interaction.user.id, -amount)

		embed = discord.Embed(
			title=f"Снятие средств из банка | {interaction.user.name}#{interaction.user.discriminator}",
			description=f"{interaction.user.mention} снял из банка `{amount}` {guild.emoji}",
			color=MAIN_COLOR,
		)
		embed.set_thumbnail(url=interaction.user.display_avatar)
		embed.set_footer(
			text=f"Ваш баланс: {user.cash}", icon_url=interaction.user.display_avatar
		)
		return await interaction.response.send_message(embed=embed)


	subgroup = app_commands.Group(name='limit', description='Лимит')

	@subgroup.command(name="info", description="Узнать свой лимит в банке")
	async def up(self, interaction: discord.Interaction):
		guild = await self.db.get_or_create_guild(interaction.guild.id)

		if interaction.channel.id != guild.channel_id:
			raise InvalidChannel(guild.channel_id, interaction.user.id)

		if not guild.premium:
			raise OnlyPremium(interaction.user.id)

		limit = await self.db.get_bank_limit(
			guild_id=interaction.guild.id,
			user_id=interaction.user.id
		)

		embed = discord.Embed(
			title=f"Лимит в банке | {interaction.user.name}#{interaction.user.discriminator}",
			description=f"Вы можете увеличить лимит баланса в банке.\nДля этого напишите `/bank limit up`.\nНапример, пополняя через команду на `100` {guild.emoji} Вы повысите лимит на `200` {guild.emoji}.",
			color=MAIN_COLOR
		)
		embed.add_field(
			name=f"> {emojis['bank']} Ваш Лимит",
			value=f"```{limit}```"
		)
		embed.set_thumbnail(
			url=interaction.user.display_avatar
		)
		embed.set_footer(
			text=interaction.guild.name, 
			icon_url=interaction.guild.icon
		)
		return await interaction.response.send_message(embed=embed)

	@subgroup.command(name="up", description="Повысить лимит баланса в банке")
	@app_commands.describe(amount="Количество средств")
	async def up(self, interaction: discord.Interaction, amount: app_commands.Range[int, 50, 100000000]):
		guild = await self.db.get_or_create_guild(interaction.guild.id)

		if interaction.channel.id != guild.channel_id:
			raise InvalidChannel(guild.channel_id, interaction.user.id)

		if not guild.premium:
			raise OnlyPremium(interaction.user.id)

		user = await self.db.get_or_create_user(interaction.guild.id, interaction.user.id)

		if user.cash < amount:
			embed = discord.Embed(
				title=f"Повышение лимитов | {interaction.user.name}#{interaction.user.discriminator}",
				description=f"{interaction.user.mention}, у Вас нет `{amount}` {guild.emoji} на счету\n\nСейчас у вас `{user.cash}` {guild.emoji}",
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
		
		user.cash, limit = await self.db.up_bank_limit(
			guild_id=interaction.guild.id,
			user_id=interaction.user.id,
			amount=amount,
		)

		embed = discord.Embed(
			title=f"Повышение лимитов | {interaction.user.name}#{interaction.user.discriminator}",
			description=f"Вы **повысили** лимит в банке на `{amount * 2}` {guild.emoji}.",
			color=MAIN_COLOR
		)
		embed.add_field(
			name=f"> {guild.emoji} Наличные",
			value=f"```{user.cash}```"
		)
		embed.add_field(
			name=f"> {emojis['bank']} Лимит",
			value=f"```{limit}```"
		)
		embed.set_thumbnail(
			url=interaction.user.display_avatar
		)
		embed.set_footer(
			text=interaction.guild.name, 
			icon_url=interaction.guild.icon
		)
		return await interaction.response.send_message(embed=embed)

async def setup(bot):
	await bot.add_cog(BankGroup(bot))