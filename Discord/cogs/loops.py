from discord.ext import commands, tasks
import discord

from utils import mongodb

class Loops(commands.Cog):
	def __init__(self, bot: commands.Bot):
		self.bot = bot
		self.db = mongodb.MongoDB()

		self.premiums_and_banks.start()

	@tasks.loop(minutes=10)
	async def premiums_and_banks(self):
		await self.bot.wait_until_ready()

		await self.db.remove_premiums()
		await self.db.check_banks()

async def setup(bot):
	await bot.add_cog(Loops(bot))
