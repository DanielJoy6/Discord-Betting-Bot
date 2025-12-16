# This example requires the 'message_content' intent.

import discord
import json
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os


load_dotenv()
token = os.getenv("DISCORD_BOT_TOKEN")

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

bets = []
balances = {}
DATA_FILE = "data.json"

class Bet:
    def __init__(self, title, creator, amount):
        self.title = title
        self.creator = creator
        self.yesPrice = amount
        self.playersFor = set()
        self.playersAgainst = set()
        self.pot = 10 #Intentional so people win money

def save_data():
    data = {
        "balances": balances,
        "bets": [
            {
                "title": bet.title,
                "creator": bet.creator,
                "yesPrice": bet.yesPrice,
                "playersFor": list(bet.playersFor),
                "playersAgainst": list(bet.playersAgainst),
                "pot": bet.pot
            }
            for bet in bets
        ]
    }
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=4)
    os.replace(tmp, DATA_FILE)


def load_data():
    global balances, bets
    if not os.path.exists(DATA_FILE):
        return

    with open(DATA_FILE, "r") as f:
        data = json.load(f)

    balances = {int(k): v for k, v in data.get("balances", {}).items()}
    bets = []

    for b in data.get("bets", []):
        bet = Bet(b["title"], b["creator"], b["yesPrice"])
        bet.playersFor = set(b["playersFor"])
        bet.playersAgainst = set(b["playersAgainst"])
        bet.pot = b["pot"]
        bets.append(bet)

@bot.event
async def on_ready():
    load_data()
    print(f"We are ready to go in, {bot.user.name}")

@bot.event
async def on_member_join(member):
    try:
        await member.send(f"Welcome to the server {member.name}!")
        set_up_balance(member.id)
    except discord.Forbidden:
        pass #User has dms turned off

@bot.event
async def on_message(message):
    
    if "shit" in message.content.lower():
        await message.delete()
        await message.channel.send(f"{message.author.mention} don't use that word!")

    await bot.process_commands(message)

@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}!")

@bot.command()
async def make_bet(ctx, amount: int, *, title: str):
    if amount <= 0 or amount >= 100:
        await ctx.reply("Bet amount must be between 0 and 100!")
        return
    if ctx.author.id not in balances.keys():
        print("Bet author has no balance, giving $100")
        balances[ctx.author.id] = 100
        await ctx.send("You weren't the system yet, so you got $100 of betting money!")
    if(balances[ctx.author.id] < amount):
        await ctx.send("You don't have enough money to make this bet! Select a different price.")
        return
    balances[ctx.author.id] -= amount
    bet = Bet(title, ctx.author.id, amount)
    bet.pot += amount

    bets.append(bet)
    await ctx.send(
        f"🎲 **Bet Created!**\n"
        f"**Creator:** {ctx.author.mention}\n"
        f"**Yes price:** {amount}\n"
        f"**Title:** {title}"
    )
    save_data()

@bot.command()
async def list_bets(ctx):
    if len(bets) == 0:
        await ctx.send("There are no bets right now!")
        return
    msg = "Bets:\n"
    for bet in bets:
        creator = bot.get_user(bet.creator)
        creator_name = creator.name if creator else "Unknown"
        msg += (
            f"**Title:** {bet.title}\n"
            f"**Creator:** {creator_name}\n"
            f"**Price to bet yes:** {bet.yesPrice}\n"
            f"**Price to bet no:** {100-bet.yesPrice}\n"
            f"**Current pot:** {bet.pot}\n"
            "----------------------\n"
        )

    await ctx.send(msg)

@bot.command()
async def join_bet(ctx, betTitle: str, yesOrNo: str):
    bet = None
    found = False
    for betItter in bets:
        if betItter.title.lower() == betTitle.lower():
            bet = betItter
            found = True
            break
    if not found:
        await ctx.send("Bet not in database")
        return

    if ctx.author.id in bet.playersFor or ctx.author.id in bet.playersAgainst:
        await ctx.send("You already joined this bet!")
        return
    
    if ctx.author.id not in balances:
        set_up_balance(ctx.author.id)

    print("You attempted to join", betTitle, "on the", yesOrNo, "side")
    if(yesOrNo.lower() == "yes" and balances[ctx.author.id] >= bet.yesPrice):
        await ctx.send("You have successfully joined the bet.")
        bet.playersFor.add(ctx.author.id)
        bet.pot += bet.yesPrice
        balances[ctx.author.id] -= bet.yesPrice
    elif(yesOrNo.lower() == "no" and balances[ctx.author.id] >= (100-bet.yesPrice)):
        await ctx.send("You have successfully joined the bet.")
        bet.playersAgainst.add(ctx.author.id)
        bet.pot += (100-bet.yesPrice)
        balances[ctx.author.id] -= (100-bet.yesPrice)
    else:
        await ctx.reply("You do not have enough money to join this bet! Ha poor.")
    save_data()

@bot.command()
async def settle_bet(ctx, title: str, outcome: str):
    bet = None
    found = False
    for betItter in bets:
        if betItter.title == title:
            bet = betItter
            found = True
            break
    if not found:
        await ctx.send("Bet not in database")
        return
    if ctx.author.id != bet.creator:
        await ctx.send("You are not the bet creator.")
        return
    if(outcome.lower() != "yes" and outcome.lower() != "no"):
        await ctx.send("You gave a wrong outcome! Valid outcomes are 'yes' and 'no'.")
        return
    if(outcome.lower() == "yes"):
        if(len(bet.playersFor) == 0):
            await ctx.send("Bet ended, but nobody won!")
            bets.remove(bet)
            save_data()
            return
        amountEach = bet.pot // len(bet.playersFor)
        print("Remainder of", bet.pot % len(bet.playersFor), "burnt")
        for player in bet.playersFor:
            balances[player] += amountEach
    else:
        if(len(bet.playersAgainst) == 0):
            await ctx.send("Bet ended, but nobody won!")
            bets.remove(bet)
            save_data()
            return
        amountEach = bet.pot // len(bet.playersAgainst)
        print("Remainder of", bet.pot % len(bet.playersAgainst), "burnt")
        for player in bet.playersAgainst:
            balances[player] += amountEach
    bets.remove(bet)
    save_data()
    

@bot.command()
async def set_up_player(ctx, member: discord.Member):
    balances[member.id] = 100
    await ctx.send(f"{member.mention} set up with $100 of betting money")
    return

def set_up_balance(user):
    balances.setdefault(user, 100)

@bot.command()
async def give_money(ctx, member: discord.Member, amount: int):
    print(balances.keys())
    if(amount < 0):
        await ctx.send("You cannot give someone negative money!")
        return
    if(member.id in balances.keys()):
        await ctx.send(f"{member.mention} old balance:", balances[member.id])
        balances[member.id] += amount
        await ctx.send(f"new balance: {balances[member.id]}")
    else:
        set_up_balance(member.id)
        balances[member.id] += amount
        await ctx.send(f"new balance: {balances[member.id]}")
    save_data()
    return

@bot.command()
async def balance(ctx, member: discord.Member):
    if(member.id in balances):
        await ctx.send(f"{member.mention}'s balance: {balances[member.id]}")
    else:
        set_up_balance(member.id)
        await ctx.send(f"{member.mention} added - default balance of $100")



bot.run(token, log_handler=handler, log_level=logging.DEBUG)