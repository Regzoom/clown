from discord.ext import commands
from discord import app_commands
import discord

from utils import mongodb
from utils.errors import InvalidChannel, PermissionsDenied
from config import MAIN_COLOR

@app_commands.guild_only()
class ShopGroup(commands.GroupCog, group_name='shop'):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.db = mongodb.MongoDB()

    @app_commands.command(name="roles", description="Информация о ролях в магазине")
    async def roles(self, interaction: discord.Interaction):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)

        roles = await self.db.get_shop(interaction.guild.id)

        embed = discord.Embed(
            title=f"Shop | {interaction.user.name}#{interaction.user.discriminator}",
            timestamp=interaction.created_at,
            color=MAIN_COLOR
        )

        if roles is None:
            embed.description = "`Пусто`"
        else:
            for role_info in roles:
                role = interaction.guild.get_role(int(role_info[0]))

                if role is None:
                    await self.db.remove_role(interaction.guild.id, role_info[0])

                embed.add_field(
                    name="> " + role.name,
                    value=str(role_info[1]) + f" {guild.emoji}",
                    inline=False
                )

        embed.set_thumbnail(
            url=interaction.user.display_avatar
        )
        embed.set_footer(
            text=interaction.guild.name,
            icon_url=interaction.guild.icon,
        )
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="add", description="Добавить роль в магазин")
    @app_commands.describe(role="Роль, которую нужно добавить в магазин", price="Цена на роль")
    async def add(self, interaction: discord.Interaction, role: discord.Role, price: app_commands.Range[int, 50, 100000000]):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)
        
        if not interaction.user.guild_permissions.administrator:
            raise PermissionsDenied(interaction.user.id)
        
        if len(guild.roles) >= 10:
            embed = discord.Embed(
                title=f"Добавление роли в магазин | {interaction.user.name}#{interaction.user.discriminator}",
                description="Ваш магазин уже переполнен.",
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
            return await interaction.response.send_message(embed=embed, ephemeral=True) 


        if role.position > interaction.user.top_role.position and not interaction.user.id == interaction.guild.owner_id:
            embed = discord.Embed(
                title=f"Добавление роли в магазин | {interaction.user.name}#{interaction.user.discriminator}",
                description=f"Вы не можете добавить роль {role.mention}",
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
            return await interaction.response.send_message(embed=embed, ephemeral=True) 

        responce = await self.db.add_role(interaction.guild.id, role, price) 

        embed = discord.Embed(
            title=f"Добавление роли в магазин | {interaction.user.name}#{interaction.user.discriminator}",
            description=responce,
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

    @app_commands.command(name="remove", description="Удалить роль из магазина")
    @app_commands.describe(role="Роль, которую нужно удалить из магазина")
    async def remove(self, interaction: discord.Interaction, role: discord.Role):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)
        
        if not interaction.user.guild_permissions.administrator:
            raise PermissionsDenied(interaction.user.id)
        
        responce = await self.db.remove_role(interaction.guild.id, role.id)

        embed = discord.Embed(
            title=f"Удаление роли из магазина | {interaction.user.name}#{interaction.user.discriminator}",
            description=responce,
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

    @app_commands.command(name="buy", description="Купить роль в магазине")
    @app_commands.describe(role="Роль, которую нужно купить")
    async def buy(self, interaction: discord.Interaction, role: str):
        guild = await self.db.get_or_create_guild(interaction.guild.id)

        if interaction.channel.id != guild.channel_id:
            raise InvalidChannel(guild.channel_id, interaction.user.id)
        

        role_price = guild.roles.get(role)

        if role_price is None:
            embed = discord.Embed(
                title=f"Покупка роли | {interaction.user.name}#{interaction.user.discriminator}",
                description=f"Роль `{role}` не найдена в магазине",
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
            return await interaction.response.send_message(embed=embed, ephemeral=True)
        
        user = await self.db.get_or_create_user(interaction.guild.id, interaction.user.id)

        if user.cash < role_price:
            embed = discord.Embed(
                title=f"Покупка роли | {interaction.user.name}#{interaction.user.discriminator}",
                description=f"У вас нет `{role_price}` {guild.emoji} для покупки роли",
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
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        role = interaction.guild.get_role(int(role))

        if role in interaction.user.roles:
            embed = discord.Embed(
                title=f"Покупка роли | {interaction.user.name}#{interaction.user.discriminator}",
                description=f"У вас уже есть роль {role.mention}",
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
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        try:
            await interaction.user.add_roles(role)

            await self.db.inc_balance(interaction.guild.id, interaction.user.id, -role_price)

            embed = discord.Embed(
                title=f"Покупка роли | {interaction.user.name}#{interaction.user.discriminator}",
                description=f"{interaction.user.mention}, Вы успешно купили роль {role.mention} за `{role_price}` {guild.emoji}",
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
        except:
            embed = discord.Embed(
                title=f"Покупка роли | {interaction.user.name}#{interaction.user.discriminator}",
                description=f"{interaction.user.mention}, к сожалению я не могу продать вам роль {role.mention}, потому что у меня нету прав на выдачу этой роли.",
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
            await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @buy.autocomplete('role')
    async def autocomplete_callback(self, interaction: discord.Interaction, current: str):
        roles = await self.db.get_shop(interaction.guild.id)

        autocomplete_roles = list()
        if roles is None:
            autocomplete_roles.append(app_commands.Choice(name="Магазин пуст", value="К сожаленю магазин пуст"))
        else:
            for role_info in roles:
                role = interaction.guild.get_role(int(role_info[0]))

                if role.name.startswith(current):
                    autocomplete_roles.append(app_commands.Choice(name=f"{role.name} - {role_info[1]}", value=str(role.id)))
                    
        return autocomplete_roles
    
async def setup(bot):
    await bot.add_cog(ShopGroup(bot))