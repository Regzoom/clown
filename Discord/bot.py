import discord
from discord.ext import commands

# These are constants that are used throughout the code
# DISCORD_TOKEN is the API token for the Discord bot
# PREFIX is the command prefix that the bot uses
# OWNERS_IDS is the Discord user ID for the owner of the bot
from config import DISCORD_TOKEN, PREFIX, OWNERS_IDS, DEV_MODE
from utils import mongodb
from utils.cogs_loaders import HotLoad, load_extensions

import asyncio

# Create a new Discord bot with the specified command prefix and intents

db = mongodb.MongoDB()

async def _prefix_callable(bot, msg: discord.Message):
    user_id = bot.user.id
    base = [f"<@!{user_id}> ", f"<@{user_id}> "]
    if msg.guild is None:
        base.append(PREFIX)
    else:
        base.append(await db.get_or_set_prefix(msg.guild.id))
    return base

bot = commands.Bot(
    command_prefix=_prefix_callable, 
    intents=discord.Intents.all(), 
    help_command=None,
)

@bot.command()
async def sync(ctx: commands.Context):
    if ctx.author.id in OWNERS_IDS:
        try:
            await bot.tree.sync()
            await ctx.message.add_reaction("✔️")
        except Exception as error:
            await ctx.reply(f"{ctx.command.name} error: ||{error}||")

# This is a command that loads a cog (a module containing commands)
@bot.command()
async def load(ctx: commands.Context, extension):
    # Check if the user who ran the command is the bot owner
    if ctx.author.id in OWNERS_IDS:
        # Load the cog
        try:
            await bot.load_extension(f"cogs.{extension}")
            await ctx.message.add_reaction("✔️")
        except Exception as error:
            await ctx.reply(f"{ctx.command.name} error: ||{error}||")

# This is a command that unloads a cog
@bot.command()
async def unload(ctx: commands.Context, extension):
    # Check if the user who ran the command is the bot owner
    if ctx.author.id in OWNERS_IDS:
        # Unload the cog
        try:
            await bot.unload_extension(f"cogs.{extension}")
            await ctx.message.add_reaction("✔️")
        except Exception as error:
            await ctx.reply(f"{ctx.command.name} error: ||{error}||")


# This is a command that reloads a cog
@bot.command()
async def reload(ctx: commands.Context, extension):
    # Check if the user who ran the command is the bot owner
    if ctx.author.id in OWNERS_IDS:
        # Unload and then load the cog
        try:
            await bot.unload_extension(f"cogs.{extension}")
            await bot.load_extension(f"cogs.{extension}")
            await ctx.message.add_reaction("✔️")
        except Exception as error:
            await ctx.reply(f"{ctx.command.name} error: ||{error}||")

@bot.event
async def on_ready():
    print("Bot online!")

    await bot.change_presence(
        status=discord.Status.dnd,
        activity= discord.Activity(
            name=f'за {len(bot.guilds)} серверами', 
            type=discord.ActivityType.watching
        )
    )

    await db.blackjacks.delete_many({})

    if DEV_MODE:
        await HotLoad(bot)
    else:
        await load_extensions(bot)

# This is the main function that starts the bot
async def main():
    # Open a "context" for the bot
    async with bot:
        # Start the bot
        await bot.start(DISCORD_TOKEN)


# Run the main function
asyncio.run(main())
