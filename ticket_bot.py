#!/usr/bin/env python3
"""SOLSTICE PROFIT - Own Ticket Bot (no Ticket Tool needed)
Run:  pip install discord.py
      python ticket_bot.py YOUR_BOT_TOKEN
In Discord: type !panel in #support-ticket, then click Open Ticket.
"""
import asyncio, os, sys, discord
from discord.ext import commands
from discord.ui import View, Button

TOKEN = os.environ.get("TICKET_TOKEN") or (sys.argv[1] if len(sys.argv) > 1 else input("Bot Token: ").strip())
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

_lock = asyncio.Lock()
class TicketView(View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🎫 Open Ticket", style=discord.ButtonStyle.primary, custom_id="open_ticket")
    async def open(self, interaction: discord.Interaction, button: Button):
        guild = interaction.guild; user = interaction.user
        name = f"ticket-{user.name}".lower().replace(" ", "-")[:90]
        async with _lock:
            existing = next((c for c in guild.text_channels if c.name.startswith(f"ticket-{user.name.lower()}")), None)
            if existing:
                return await interaction.response.send_message(f"Your ticket already exists: {existing.mention}", ephemeral=True)
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
                bot.user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            }
            for role_name in ("Admin", "Moderator"):
                r = discord.utils.get(guild.roles, name=role_name)
                if r: overwrites[r] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
            cat = discord.utils.get(guild.categories, name="🔴 Customer Support")
            ch = await guild.create_text_channel(name, category=cat, overwrites=overwrites,
                                                 topic=f"Support ticket for {user} — SOLSTICE PROFIT")
            await interaction.response.send_message(f"✅ Ticket created: {ch.mention}", ephemeral=True)
            await ch.send(f"🎫 **Welcome {user.mention}!**\nDescribe your problem here — Admin/Moderator will reply.\n"
                          f"💰 Payment • 📊 Signals • 💬 General", view=CloseView())

class CloseView(View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="🔒 Close Ticket", style=discord.ButtonStyle.danger, custom_id="close_ticket")
    async def close(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message("Closing ticket in 3 seconds...", ephemeral=True)
        await interaction.channel.delete()

@bot.event
async def on_ready():
    bot.add_view(TicketView()); bot.add_view(CloseView())
    print(f"✅ Ticket Bot online as {bot.user}")
    for guild in bot.guilds:
        ch = discord.utils.get(guild.text_channels, name="🎫--support-ticket") or \
             next((c for c in guild.text_channels if "support-ticket" in c.name), None)
        if ch:
            async for m in ch.history(limit=5):
                if "SOLSTICE PROFIT — SUPPORT" in (m.content or ''): break
            else:
                await ch.send("🎫 **SOLSTICE PROFIT — SUPPORT**\nClick below to open a private ticket. Only you + Admin/Moderator can see it.", view=TicketView())
                print(f"Panel posted in #{ch.name}")

@bot.command()
async def panel(ctx):
    await ctx.send("🎫 **SOLSTICE PROFIT — SUPPORT**\nClick below to open a private ticket. Only you + Admin/Moderator can see it.",
                   view=TicketView())

bot.run(TOKEN)
