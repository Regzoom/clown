import discord

from utils.mongodb import MongoDB
from utils.utils import BlackJack
from config import emojis, gifs, MAIN_COLOR

from asyncio import sleep

import random

mongo = MongoDB()

class CoinflipStart(discord.ui.View):
	def __init__(self, timeout: float, embed: discord.Embed, user: discord.Member, bet: int, emoji: str):
		super().__init__(timeout=timeout)
		
		self.response = None
		self.embed = embed
		self.user = user
		self.bet = bet
		self.emoji = emoji
		
		self.response_sent = False

	async def on_timeout(self):
		if not self.response_sent:
			for child in self.children: 
				child.disabled = True
			self.embed.description = f"{self.user.mention}, время **вышло**."
			await self.response.edit(embed=self.embed, view=self)

			await mongo.inc_balance(self.response.guild.id, self.user.id, self.bet)

	async def interaction_check(self, interaction: discord.Interaction) -> bool:
		if self.user and interaction.user.id != self.user.id:
			await interaction.response.defer()
			return False
		return True

	async def play(self, interaction: discord.Interaction, choice: str):
		self.response_sent = True

		self.embed.description = f"{self.user.mention}, хочет сразиться на `{self.bet}`{self.emoji}!\n\nЧтобы принять вызов - нажмите на кнопку ниже."
		view = CoinflipNext(
			timeout=120.0, 
			embed=self.embed, 
			user=self.user, 
			bet=self.bet, 
			emoji=self.emoji, 
			choice=choice,
			response=interaction.message
		)

		await interaction.response.edit_message(embed=self.embed, view=view)

	@discord.ui.button(style=discord.ButtonStyle.secondary, label="Орел")
	async def eagle(self, interaction: discord.Interaction, button: discord.ui.Button):
		await self.play(interaction, "Решка")

	@discord.ui.button(style=discord.ButtonStyle.secondary, label="Решка")
	async def tails(self, interaction: discord.Interaction, button: discord.ui.Button):
		await self.play(interaction, "Орел")

class CoinflipNext(discord.ui.View):
	def __init__(self, timeout: float, response: discord.Message, embed: discord.Embed, user: discord.Member, bet: int, emoji: str, choice: str):
		super().__init__(timeout=timeout)

		self.response = response
		self.embed = embed
		self.user = user
		self.bet = bet
		self.emoji = emoji
		self.choice = choice

		self.response_sent = False

	async def on_timeout(self):
		if not self.response_sent:
			for child in self.children: 
				child.disabled = True
			self.embed.description = f"Никто **не согласился** играть с {self.user.mention} на `{self.bet}`{self.emoji}"
			await self.response.edit(embed=self.embed, view=self)

			await mongo.inc_balance(self.response.guild.id, self.user.id, self.bet)

	async def interaction_check(self, interaction: discord.Interaction) -> bool:
		if interaction.data["custom_id"] == "delete":
			if interaction.user.id != self.user.id:
				await interaction.response.defer()
				return False
		else:
			if interaction.user.id == self.user.id:
				await interaction.response.defer()
				return False

		return True

	@discord.ui.button(style=discord.ButtonStyle.green, emoji=emojis['join'])
	async def connect(self, interaction: discord.Interaction, button: discord.ui.Button):
		user = await mongo.get_or_create_user(interaction.guild.id, interaction.user.id)

		if user.cash < self.bet:
			embed = discord.Embed(
				title=f"Бросить монетку | {interaction.user.name}#{interaction.user.discriminator}",
				description=f"{interaction.user.mention}, у Вас нет `{self.bet}`{self.emoji}",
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

		self.response_sent = True

		await mongo.inc_balance(interaction.guild.id, interaction.user.id, -self.bet)

		orel = lambda choice: interaction.user.mention if choice == "Орел" else self.user.mention
		reshka = lambda choice: interaction.user.mention if choice == "Решка" else self.user.mention

		self.embed.description = f"Бросаю монетку на `{self.bet}`{self.emoji}"
		self.embed.add_field(name=f"Орел", value=f"> {orel(self.choice)}")
		self.embed.add_field(name=f"Решка", value=f"> {reshka(self.choice)}", inline=False)

		coin = random.choice(["Орел", "Решка"])

		self.embed.set_thumbnail(url=gifs[coin])

		await interaction.response.edit_message(embed=self.embed, view=None)

		await sleep(10)

		self.embed.clear_fields()

		if self.choice == coin:
			winner = interaction.user
			loser = self.user
		else:
			winner = self.user
			loser = interaction.user

		await mongo.inc_balance(interaction.guild.id, winner.id, self.bet * 2)
		
		self.embed.description = f"{winner.mention} сыграл с {loser.mention} и **выиграл** `{self.bet}`{self.emoji}"
		self.embed.set_thumbnail(
			url=winner.display_avatar
		)
		await interaction.message.edit(embed=self.embed)

	@discord.ui.button(style=discord.ButtonStyle.red, emoji=emojis['delete'], custom_id="delete")
	async def delete(self, interaction: discord.Interaction, button: discord.ui.Button):
		self.response_sent = True

		view = discord.ui.View()
		for component in interaction.message.components:
			for button in component.children:
				view.add_item(discord.ui.Button(style=button.style, label=button.label, disabled=True, custom_id=button.custom_id, emoji=button.emoji))
				
		self.embed.description = f"{interaction.user.mention}, **передумал** подбрасывать монетку!"
		await interaction.response.edit_message(embed=self.embed,view=view)

		await mongo.inc_balance(interaction.guild.id, interaction.user.id, self.bet)

class BlackJackView(discord.ui.View):
	def __init__(self, timeout, embed: discord.Embed, user: discord.Member, emoji: str, blackjack: BlackJack):
		super().__init__(timeout=timeout)

		self.response = None
		self.embed = embed
		self.user = user
		self.blackjack = blackjack
		self.emoji = emoji

		self.response_sent = False

	async def on_timeout(self):
		if not self.response_sent:
			await mongo.remove_blackjack(self.blackjack._id)

			for child in self.children: 
				child.disabled = True
			self.embed.description = f"{self.user.mention}, Вы заснули и потеряли`{self.blackjack.bet}`{self.emoji}"

			self.embed.clear_fields()

			await self.response.edit(embed=self.embed, view=self)
	
	async def interaction_check(self, interaction: discord.Interaction) -> bool:
		if interaction.user.id != self.user.id:
			await interaction.response.defer()
			return False

		return True
	
	async def disable(self, interaction: discord.Interaction, blackjack: BlackJack, description = None):
		self.response_sent = True
		
		await mongo.remove_blackjack(interaction.user.id)

		view = discord.ui.View()
		
		for component in interaction.message.components:
			for button in component.children:
				view.add_item(discord.ui.Button(style=button.style, label=button.label, disabled=True, custom_id=button.custom_id, emoji=button.emoji))

		interaction.message.embeds[0], _, _ = mongo.get_blackjack_cards(blackjack, interaction.message.embeds[0], interaction.user, True)

		if description:
			interaction.message.embeds[0].description = description

		return view, interaction.message.embeds[0]


	@discord.ui.button(style=discord.ButtonStyle.primary, label="Взять")
	async def hit(self, interaction: discord.Interaction, button: discord.ui.Button):
		if self.response_sent:
			return await interaction.response.defer()

		card = self.blackjack.deck.pop()
		self.blackjack.player_hand.append(card)

		await mongo.edit_blackjack(self.blackjack)

		interaction.message.embeds[0], player_total, _ = mongo.get_blackjack_cards(self.blackjack, interaction.message.embeds[0], interaction.user)

		view = discord.utils.MISSING
		embed = interaction.message.embeds[0]
		if player_total == 21:
			await mongo.inc_balance(interaction.guild.id, interaction.user.id, self.blackjack.bet * 2)
			view, embed = await self.disable(interaction, self.blackjack, f"**{self.user.display_name}** победил и **забрал** `{self.blackjack.bet}`{self.emoji}")
		elif player_total > 21:
			view, embed = await self.disable(interaction, self.blackjack, f"**Дилер** выиграл **{self.user.display_name}** и **забрал** `{self.blackjack.bet}`{self.emoji}")

		await interaction.response.edit_message(embed=embed, view=view)

	
	@discord.ui.button(style=discord.ButtonStyle.primary, label="Оставить")
	async def stand(self, interaction: discord.Interaction, button: discord.ui.Button):

		self.response_sent = True

		await interaction.response.defer()

		dealer_total = mongo.get_total_cards_value(self.blackjack.dealer_hand)
		while dealer_total < 17:
			await sleep(1)
			card = self.blackjack.deck.pop()
			self.blackjack.dealer_hand.append(card)
			interaction.message.embeds[0], player_total, dealer_total = mongo.get_blackjack_cards(self.blackjack, interaction.message.embeds[0], interaction.user, True)
			await interaction.message.edit(embed=interaction.message.embeds[0])

		player_total = mongo.get_total_cards_value(self.blackjack.player_hand)

		if dealer_total > 21:
			await mongo.inc_balance(interaction.guild.id, interaction.user.id, self.blackjack.bet * 2)
			view, embed = await self.disable(interaction, self.blackjack, f"**{self.user.display_name}** победил и **забрал** `{self.blackjack.bet}`{self.emoji}")
		elif player_total > dealer_total:
			await mongo.inc_balance(interaction.guild.id, interaction.user.id, self.blackjack.bet * 2)
			view, embed = await self.disable(interaction, self.blackjack, f"**{self.user.display_name}** победил и **забрал** `{self.blackjack.bet}`{self.emoji}")
		elif dealer_total > player_total:
			view, embed = await self.disable(interaction, self.blackjack, f"**Дилер** выиграл **{self.user.display_name}** и **забрал** `{self.blackjack.bet}`{self.emoji}")
		else:
			await mongo.inc_balance(interaction.guild.id, interaction.user.id, self.blackjack.bet)
			view, embed = await self.disable(interaction, self.blackjack, f"**Ничья**, `{self.blackjack.bet}`{self.emoji} возвращены")

		await interaction.message.edit(embed=embed, view=view)
