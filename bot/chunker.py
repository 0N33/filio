import sys
import os 
import time
import math
import asyncio
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from telethon import TelegramClient
import config

from database.db import save_chunk, save_file


CHUNK_SIZE = 1.9*1024*1024*1024
BUFFER_SIZE = 1*1024*1024
MAX_PARALLEL = 3


current_dir = os.path.dirname(__file__)
root_dir = os.path.abspath(os.path.join(current_dir, ".."))
temp_dir = os.path.join(root_dir, "temp")
upload_dir = os.path.join(root_dir, 'uploads')
upload_path = os.path.join(upload_dir, 'hehe')
os.makedirs(temp_dir, exist_ok=True)

#client
client = TelegramClient(config.SESSION_NAME, config.API_ID, config.API_HASH)


async def producer(filepath, queue):
    chunk_index = 0

    with open(filepath, "rb") as f:
        while True:
            bytes_read = 0
            temp_path = os.path.join(temp_dir, f"temp{chunk_index}")

            with open(temp_path, "wb") as cf:
                while bytes_read < CHUNK_SIZE:
                    buffer = f.read(BUFFER_SIZE)
                    if not buffer:
                        break
                    cf.write(buffer)        # write directly to disk
                    bytes_read += len(buffer)
                    
            
            if bytes_read == 0:            # nothing written = file done
                os.remove(temp_path)       # delete empty temp file
                break

            print(f"Bytes Read Now: {bytes_read}")
            await queue.put((chunk_index, temp_path, bytes_read))
            chunk_index += 1

    for _ in range(MAX_PARALLEL):
        await queue.put(None)


async def consumer(queue, file_id, results):
    
    while True:

        item = await queue.get()

        if item is None:
            break

        chunk_index, temp_path, chunk_size = item
        #callback function

        start_time = time.time()

        def progress_callback(current, total):
            percent = (current / total) * 100
            elapsed = time.time() - start_time
            speed = current / elapsed / 1024 / 1024
            bar = int(percent / 5) * "█" + (20 - int(percent / 5)) * "░"
            print(f"\rChunk {chunk_index}: [{bar}] {percent:.1f}% | {speed:.2f} MB/s", end="")

        message = await client.send_file("me", temp_path, progress_callback=progress_callback)
        print()  # new line after progress bar
        save_chunk(file_id, chunk_index, message.id, chunk_size)

        os.remove(temp_path)
        results[chunk_index] = message.id


async def chunked_upload(filepath):
    queue = asyncio.Queue(maxsize=MAX_PARALLEL)



    filename = os.path.basename(filepath)
    file_size = os.path.getsize(filepath)
    total_chunks = math.ceil(file_size / CHUNK_SIZE)
    results = {}
    file_id = save_file(filename, file_size, total_chunks, 1)
    await asyncio.gather(
        producer(filepath, queue),
        consumer(queue, file_id, results),
        consumer(queue, file_id, results),
        consumer(queue, file_id, results)
    )



with client:
    client.loop.run_until_complete(chunked_upload(upload_path))