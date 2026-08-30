import discord
from discord.ext import commands


# CONFIG

import os

TOKEN = os.getenv("TOKEN")
AUTO_BAN_CHANNEL_ID = 1534231898564333618
CONFESSION_CHANNEL_ID = 1528035641353310228


# BOT SETUP

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

confession_number = 0


# CONFESSION MODAL

class ConfessionModal(discord.ui.Modal, title="Anonymous Confession"):

    confession = discord.ui.TextInput(
        label="Confession",
        placeholder="Write your confession here...",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=1000
    )

    async def on_submit(self, interaction: discord.Interaction):

        global confession_number
        confession_number += 1

        channel = bot.get_channel(CONFESSION_CHANNEL_ID)

        if channel is None:
            await interaction.response.send_message(
                "❌ Confession channel not found.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title=f"Anonymous Confession (#{confession_number})",
            description=f'"{self.confession.value}"'
        )

        embed.set_footer(text="Anonymous")

        await channel.send(
            embed=embed,
            view=ConfessionButtons()
        )

        await interaction.response.send_message(
            "✅ Your confession was posted anonymously!",
            ephemeral=True
        )


# REPLY MODAL

class ReplyModal(discord.ui.Modal, title="Anonymous Reply"):

    reply = discord.ui.TextInput(
        label="Reply",
        placeholder="Write your anonymous reply...",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=1000
    )

    async def on_submit(self, interaction: discord.Interaction):

        embed = discord.Embed(
            title="💬 Anonymous Reply",
            description=f'"{self.reply.value}"'
        )

        embed.set_footer(text="Anonymous")

        await interaction.channel.send(
            embed=embed
        )

        await interaction.response.send_message(
            "✅ Your anonymous reply was posted!",
            ephemeral=True
        )


# CONFESSION BUTTONS

class ConfessionButtons(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Reply",
        style=discord.ButtonStyle.secondary,
        emoji="💬",
        custom_id="confession_reply"
    )
    async def reply_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        await interaction.response.send_modal(
            ReplyModal()
        )

    @discord.ui.button(
        label="New Confess",
        style=discord.ButtonStyle.primary,
        emoji="📝",
        custom_id="confession_new"
    )
    async def new_confess_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        await interaction.response.send_modal(
            ConfessionModal()
        )



# /CONFESS COMMAND

@bot.tree.command(
    name="confess",
    description="Send an anonymous confession"
)
async def confess(interaction: discord.Interaction):

    await interaction.response.send_modal(
        ConfessionModal()
    )



# AUTO-BAN SYSTEM

@bot.event
async def on_message(message):

    if message.author.bot:
        return

    if message.channel.id == AUTO_BAN_CHANNEL_ID:

        if message.author.id == message.guild.owner_id:
            return

        if message.author.guild_permissions.administrator:
            return

        try:

            await message.author.ban(
                reason="Sent a message in the restricted channel"
            )

            print(
                f"🚫 Banned {message.author} "
                f"for messaging in the restricted channel."
            )

        except discord.Forbidden:

            print(
                "❌ I don't have permission to ban this user."
            )

        except discord.HTTPException as e:

            print(
                f"❌ Discord error: {e}"
            )

    await bot.process_commands(message)


@bot.event
async def on_ready():

    await bot.tree.sync()

    print(f"✅ Logged in as {bot.user}")
    print("✅ Auto-ban system is active")
    print("✅ Confession system is active")


bot.run(TOKEN)