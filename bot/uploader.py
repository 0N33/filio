import sys
import os
import time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config
from telethon import TelegramClient
from database.db import init_db , save_file

#paths

#current dir path
current_dir = os.path.dirname(__file__)

#root directory path
root_dir = os.path.abspath(os.path.join(current_dir, '..'))

#upload directory path

upload_dir = os.path.join(root_dir, 'uploads')


if not os.path.exists(upload_dir):
    os.makedirs(upload_dir)
    print(f"Created Folder: {upload_dir}")


init_db()
client = TelegramClient(config.SESSION_NAME, config.API_ID, config.API_HASH)

#callback funciton
start_time = time.time()

def progress_callback(current,total):
    percent = (current / total) * 100
    elapsed = time.time() - start_time
    speed = current / elapsed / 1024 / 1024  # MB/s
    bar = int(percent / 5) * "█" + (20 - int(percent / 5)) * "░"
    print(f"\r[{bar}] {percent:.1f}% | {speed:.2f} MB/s", end="")




#for uploading files


async def upload_file(filename):
    full_path = os.path.join(upload_dir, filename)


    #if file does not exist return none:
    if not os.path.exists(full_path):
        print(f"File does not exist!")
        return None


    print(f"Uploading {full_path}...")

    message = await client.send_file("me", full_path, progress_callback=progress_callback)

    print(f"Upload Completed: Message Id: {message.id}")

    file_size = os.path.getsize(full_path)
    save_file(filename,message.id,file_size)
    print("Saved in database!")
    return message.id

with client:
    client.loop.run_until_complete(upload_file("tlaunch.exe"))