#!python3

import os
import asyncio
import json
import discord
from discord import RawReactionActionEvent, Message
from discord.ext import commands
from discord.utils import get
import discord.iterators

STAR = "⭐"

class BotClient(discord.Client):
    def __init__(self, **args):
        super().__init__(options=args)
    def loadConfig(self):
        with open("config.json", "r") as f:
            tempDict: dict[str, dict[str, int]] = json.load(f)
        self.config = { int(k): v for k, v in tempDict.items()}

    def createEmbed(self, pMsg: Message) -> discord.Embed:
        embed = discord.Embed(
            title=pMsg.clean_content,
            colour=discord.Colour.gold(),
        )
        embed.set_author(name=pMsg.author.display_name, icon_url=pMsg.author.avatar.url)
        embed.add_field(name="Source", value=f"[Source]({pMsg.jump_url})")
        if(len(pMsg.attachments) > 0):
            embed.set_image(url=pMsg.attachments[0].url)
        return embed

    async def on_raw_reaction_add(self, pPayload: RawReactionActionEvent):
        print("reaction added")
        #print(pPayload)
        if (pPayload.emoji.name == STAR):
            channel = self.get_channel(pPayload.channel_id)
            serverId: int = pPayload.guild_id
            message: Message = await channel.fetch_message(pPayload.message_id)
            reaction = get(message.reactions, emoji=pPayload.emoji.name)
            numStars = reaction.count
            threshold = self.config[serverId]["threshold"]
            outputChannelId = self.config[serverId]["channel"]
            outputChannel = self.get_channel(outputChannelId)
            if (numStars >= threshold):
                await outputChannel.send(f":star2:{numStars}", embed=self.createEmbed(message))

    async def on_ready(self):
        print("bot ready")

intents = discord.Intents.default()
intents.emojis = True
intents.message_content = True
intents.messages = True
intents.reactions = True


client = BotClient(intents=intents)
client.loadConfig()
botToken = os.environ["STARBOARD_TOKEN"]
client.run(token=botToken)