import discord
from discord.ext import commands
from discord import app_commands
import asyncio

# ============ CONFIG ============
TOKEN = "MTQxMDMwODQyNzE4NzQ4Njg3NA.GLM49l.0q6tLG7zn0uMBxTev3DtBsxSsziy9_HtrbiE94"  # Put your bot token here
COLOR = discord.Color.from_str("#5c99ed")
intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# In-memory storage
tags = {}
suggestions = []
ticket_category_name = "Tickets"
ticket_logs_channel = None

# ============ EVENTS ============
@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} commands")
    except Exception as e:
        print(f"❌ Sync error: {e}")
    print(f"🤖 {bot.user} is online!")

@bot.event
async def on_member_join(member):
    channel = discord.utils.get(member.guild.text_channels, name="welcome")
    if channel:
        await channel.send(f"👋 Welcome {member.mention} to {member.guild.name}!")

@bot.event
async def on_member_update(before, after):
    if after.premium_since and not before.premium_since:
        channel = discord.utils.get(after.guild.text_channels, name="boosts")
        if channel:
            await channel.send(f"🚀 {after.mention} boosted the server! Thank you!")

# ============ SLASH COMMANDS ============
@bot.tree.command(name="tag-search", description="Search for a tag")
async def tag_search(interaction: discord.Interaction, input: str):
    results = [tag for tag in tags if input.lower() in tag.lower()]
    if results:
        embed = discord.Embed(title="Tag Search Results", description="\n".join(results), color=COLOR)
    else:
        embed = discord.Embed(title="No Results", description=f"No tags found for `{input}`", color=COLOR)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="tag-add", description="Add a new tag (Staff Only)")
@app_commands.checks.has_permissions(manage_guild=True)
async def tag_add(interaction: discord.Interaction, input: str):
    tags[input] = interaction.user.id
    embed = discord.Embed(title="Tag Added", description=f"Added tag: `{input}`", color=COLOR)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="tag-list", description="List tags by page")
async def tag_list(interaction: discord.Interaction, page: int = 1):
    per_page = 10
    all_tags = list(tags.keys())
    start, end = (page - 1) * per_page, page * per_page
    page_tags = all_tags[start:end]
    if page_tags:
        embed = discord.Embed(title=f"Tags (Page {page})", description="\n".join(page_tags), color=COLOR)
    else:
        embed = discord.Embed(title="No Tags", description=f"No tags on page {page}", color=COLOR)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="suggest-test", description="Submit a suggestion with invite link")
async def suggest_test(interaction: discord.Interaction, input: str, perm_invite_link: str):
    suggestions.append((input, perm_invite_link, interaction.user.id))
    embed = discord.Embed(title="Suggestion Submitted", description=f"**{input}**\nInvite: {perm_invite_link}", color=COLOR)
    await interaction.response.send_message(embed=embed)

# ============ TICKETS SYSTEM ============
@bot.tree.command(name="ticket-setup", description="Setup ticket system")
@app_commands.checks.has_permissions(manage_guild=True)
async def ticket_setup(interaction: discord.Interaction):
    category = discord.utils.get(interaction.guild.categories, name=ticket_category_name)
    if not category:
        category = await interaction.guild.create_category(ticket_category_name)
    embed = discord.Embed(title="Ticket System Setup", description=f"Category `{ticket_category_name}` ready.", color=COLOR)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="ticket-open", description="Open a ticket")
async def ticket_open(interaction: discord.Interaction):
    category = discord.utils.get(interaction.guild.categories, name=ticket_category_name)
    if not category:
        return await interaction.response.send_message("⚠️ Ticket system not set up.", ephemeral=True)
    ticket_channel = await interaction.guild.create_text_channel(f"ticket-{interaction.user.name}", category=category)
    await ticket_channel.set_permissions(interaction.user, read_messages=True, send_messages=True)
    await ticket_channel.set_permissions(interaction.guild.default_role, read_messages=False)
    await ticket_channel.send(f"🎫 Ticket opened by {interaction.user.mention}")
    await interaction.response.send_message(f"✅ Ticket created: {ticket_channel.mention}", ephemeral=True)

@bot.tree.command(name="ticket-close", description="Close the current ticket")
async def ticket_close(interaction: discord.Interaction):
    if interaction.channel.category and interaction.channel.category.name == ticket_category_name:
        await interaction.response.send_message("🔒 Closing ticket in 5 seconds...")
        await asyncio.sleep(5)
        await interaction.channel.delete()
    else:
        await interaction.response.send_message("⚠️ This is not a ticket channel.", ephemeral=True)

@bot.tree.command(name="ticket-claim", description="Claim a ticket")
@app_commands.checks.has_permissions(manage_messages=True)
async def ticket_claim(interaction: discord.Interaction):
    await interaction.response.send_message(f"✅ Ticket claimed by {interaction.user.mention}")

@bot.tree.command(name="ticket-logs", description="Set ticket logs channel")
@app_commands.checks.has_permissions(manage_guild=True)
async def ticket_logs(interaction: discord.Interaction):
    global ticket_logs_channel
    ticket_logs_channel = interaction.channel
    embed = discord.Embed(title="Ticket Logs Set", description=f"Logs will be stored in {interaction.channel.mention}", color=COLOR)
    await interaction.response.send_message(embed=embed)

# ============ ERROR HANDLING ============
@tag_add.error
async def tag_add_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("❌ You don't have permission for this command.", ephemeral=True)

# ============ RUN BOT ============
bot.run(TOKEN)
