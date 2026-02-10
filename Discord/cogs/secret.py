import discord
from discord.ext import commands

from config import OWNERS_IDS, MAIN_COLOR

class Secret(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command()
    async def guilds(self, ctx: commands.Context):
        if ctx.author.id in OWNERS_IDS:
            embed = discord.Embed(
                title="Все гильдии бота",
                description="\n".join(
                    [
                        f"`{guild.name}` | {guild.id} - **{len(guild.members)}** users. Owner: `{guild.owner.name}#{guild.owner.discriminator}` | {guild.owner.id}." for guild in self.bot.guilds
                    ]
                ),
                color=MAIN_COLOR,
                timestamp=ctx.message.created_at
            )
            embed.set_thumbnail(url=ctx.author.display_avatar)
            embed.set_footer(text=ctx.guild.name, icon_url=ctx.guild.icon)

            await ctx.send(
                embed=embed
            )

async def setup(bot):
    await bot.add_cog(Secret(bot))
