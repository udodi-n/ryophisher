import socketio
from fastapi import FastAPI
import asyncio
from rich.console import Console
from pyfiglet import Figlet
import random
import json
import os
import subprocess

console = Console()

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=[
])

static_files = {
    '/': {
        'filename': '../public/index.html',
        'content_type': 'text/html'
    },
    '/static': '../public'
}

print(os.path.abspath("../"))
print(os.listdir("../"))

with open("../public/pages.json", "r", encoding="utf-8") as file:
    data = json.load(file)


api = FastAPI()
app = socketio.ASGIApp(sio, api, static_files=static_files)
selected = ""

@api.get("/")
async def home():
    return { "message": "Hello there" }

@sio.event
async def connect(sid, environ, auth):
    print('connect to this bitch', sid)
    await sio.emit('custom', {'data': 'whateevs'})
    await sio.emit('platform', selected)
    subprocess.Popen("cloudflared tunnel --url http://localhost:8000", shell=True)
    print('sent that bitch')

@sio.event
async def disconnect(sid, reason):
    print('disconnect ', sid, reason)


async def run_function(platform):
    global selected
    console.print(f"\n[bold green]Selected: {platform}[/]")
    selected = platform
    pass


fig = Figlet(font="slant", width=150)
console.print(fig.renderText("RYOPHISHER"), style="bold bright_green")

options = list(data)
colors = [
    "bright_cyan",
    "bright_yellow",
    "bright_magenta",
    "bright_red",
    "bright_green",
    "bright_blue",
    "cyan",
    "yellow",
    "magenta",
    "green",
    "blue",
    "dark_cyan",
    "dark_green",
    "dark_magenta",
    "dark_orange",
    "orange1",
    "spring_green3"
]
console.print("[bold white]SELECT A PLATFORM[/]\n")

for number, option in enumerate(options, 1):
    color = random.choice(colors)
    console.print(f"[bold {color}]{number}. {option}[/]")

choice = console.input("\n[bold bright_green]Choose: [/]")

if choice.isdigit() and 1 <= int(choice) <= len(options):
    selected = options[int(choice) - 1]
    asyncio.create_task(run_function(selected))
else:
    console.print("[bold red]Invalid selection.[/]")