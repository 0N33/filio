import sys
import os
import asyncio
import time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from telethon import TelegramClient
import config
from database.db import get_chunks, get_file

BUFFER_SIZE = 1 * 1024 * 1024  # 1MB
MAX_PARALLEL = 5  # try 5, reduce if flood errors

current_dir = os.path.dirname(__file__)
root_dir = os.path.abspath(os.path.join(current_dir, ".."))
temp_dir = os.path.join(root_dir, "temp")
downloads_dir = os.path.join(root_dir, "downloads")

os.makedirs(temp_dir, exist_ok=True)
os.makedirs(downloads_dir, exist_ok=True)

client = TelegramClient(config.SESSION_NAME, config.API_ID, config.API_HASH)

async def download_chunk(message_id, chunk_index, semaphore):
    async with semaphore:  # max 5 at a time
        print(f"Starting chunk {chunk_index}...")
        
        message = await client.get_messages("me", ids=message_id)
        temp_path = os.path.join(temp_dir, f"chunk_{chunk_index}")
        
        start_time = time.time()
        last_current = [0]  # track last value for speed calc
        
        def progress_callback(current, total):
            percent = (current / total) * 100
            elapsed = time.time() - start_time
            if elapsed > 0:
                speed = current / elapsed / 1024 / 1024
            else:
                speed = 0
            bar = int(percent / 5) * "█" + (20 - int(percent / 5)) * "░"
            print(f"\rChunk {chunk_index}: [{bar}] {percent:.1f}% | {speed:.2f} MB/s    ", end="")
            last_current[0] = current
        
        await client.download_media(message, temp_path, progress_callback=progress_callback)
        print(f"\nChunk {chunk_index} downloaded ✅")
        
        return (chunk_index, temp_path)


async def dechunked_download(filename):
    chunks = get_chunks(filename)
    
    if not chunks:
        print("File not found in database!")
        return
    
    total_chunks = len(chunks)
    print(f"Downloading {filename} — {total_chunks} chunks")
    
    output_path = os.path.join(downloads_dir, filename)
    semaphore = asyncio.Semaphore(MAX_PARALLEL)
    
    # download ALL chunks in parallel with semaphore limiting to 5
    tasks = [
        download_chunk(msg_id, chunk_index, semaphore)
        for chunk_index, (msg_id,) in enumerate(chunks)
    ]
    results = await asyncio.gather(*tasks)
    
    # sort by chunk_index to ensure correct order
    results.sort(key=lambda x: x[0])
    
    print(f"\nAll chunks downloaded! Joining...")
    
    # join chunks in correct order
    with open(output_path, "wb") as output:
        for chunk_index, temp_path in results:
            with open(temp_path, "rb") as cf:
                while True:
                    buffer = cf.read(BUFFER_SIZE)
                    if not buffer:
                        break
                    output.write(buffer)
            os.remove(temp_path)
            print(f"Chunk {chunk_index} joined ✅")
    
    print(f"\nDone! File saved to {output_path}")


with client:
    client.loop.run_until_complete(dechunked_download("hehe"))