import os 
import sys
import time 
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config
from telethon import TelegramClient
from database.db import get_file

#setting up directory
current_dir = os.path.dirname(__file__)
root_dir = os.path.abspath(os.path.join(current_dir, ".."))
download_dir = os.path.join(root_dir, "downloads")

if not os.path.exists(download_dir):
    os.makedirs(download_dir)
    print(f"Created folder: {download_dir}")


#callback funciton
start_time = time.time()

def progress_callback(current,total):
    percent = (current / total) * 100
    elapsed = time.time() - start_time
    speed = current / elapsed / 1024 / 1024  # MB/s
    bar = int(percent / 5) * "█" + (20 - int(percent / 5)) * "░"
    print(f"\r[{bar}] {percent:.1f}% | {speed:.2f} MB/s", end="")



#client
client = TelegramClient(config.SESSION_NAME, config.API_ID, config.API_HASH)


async def download_file(filename):

    #getting fileinfo
    file_info = get_file(filename)

    if file_info is None:
        print("File not found in database")
        return

    message_id = file_info[2]
    message = await client.get_messages("me", ids=message_id)
    await client.download_media(message, download_dir,progress_callback=progress_callback)
    print(f"download complete {file_info[1]} {message_id} ")

with client:
    client.loop.run_until_complete(download_file("tlaunch.exe"))