import asyncio
import json
import discord
import a2s
from pathlib import Path
from discord.ext import tasks
from mcstatus import JavaServer


# Load config.json
config_path = Path(__file__).resolve().parent / 'config.json'
with open(config_path, 'r') as f:
    config = json.load(f)

TOKEN = config['token']
MINECRAFT_SERVER_ADDRESS = config['minecraft_server_address']
VRISING_SERVER_ADDRESS = (config['vrising_ip'], config['vrising_port'])


class MyBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.presences = True 
        super().__init__(intents=intents)

    async def on_ready(self):
        await self.update_status()
        if not self.update_status.is_running():
            self.update_status.start()
        print(f'Logged in as {self.user} (ID: {self.user.id})')
        print('------')

    @tasks.loop(seconds=30)
    async def update_status(self):
        try:
            mc_server = await JavaServer.async_lookup(MINECRAFT_SERVER_ADDRESS)
            mc_status = await mc_server.async_status()
            mc_online = True
        except Exception as e:
            mc_online = False
            print(f'Minecraft query error: {e}')
        try:
            vrising_server_info = await asyncio.to_thread(a2s.info, VRISING_SERVER_ADDRESS) 
            vrising_online = True
        except Exception as e:
            vrising_online = False
            print(f'V Rising query error: {e}')
        
        if mc_online:
            mc_status_msg = f'🟢{mc_status.players.online}'
        else:
            mc_status_msg = f'🔴'

        if vrising_online:
            vrising_status_msg = f'🟢{vrising_server_info.player_count}'
        else:
            vrising_status_msg = f'🔴'

        msg = f'MC {mc_status_msg} | VR {vrising_status_msg}'
        await self.change_presence(activity=discord.Game(name=msg))
        print(f'Status Updated: {msg}')

if __name__ == '__main__':
    bot = MyBot()
    bot.run(TOKEN)
