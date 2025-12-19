import random
import string
import asyncio
import datetime
from asyncio import CancelledError

import aiofiles

file1_interval = 1
file2_interval = 2
monitor_interval = 3

stop_event = asyncio.Event()

"""Handles Generation of pseudo strings with 50% probability of getting 'MARUTI'"""
def generate_random_string():
    characters = string.ascii_letters + string.digits + string.punctuation

    if random.random() < 0.6:
        return 'MARUTI'
    else:
        return ''.join([random.choice(characters) for _ in range(random.randint(6, 10))]).upper()

"""Asynchronously performs write in files at regular intervals"""
async def write_in_file(file_name, file_number):
    if file_number == 1:
        interval = file1_interval
    else:
        interval = file2_interval

    try:
        while not stop_event.is_set():
            if file_name.endswith('.txt'):
                async with aiofiles.open(file_name, 'a') as file:
                    await file.write(generate_random_string() + '\n')
                await asyncio.sleep(interval)
            else:
                raise Exception('Invalid File extension')

    # Re-raise CancelledError so the task can exit immediately during shutdown.
    except asyncio.CancelledError:
        raise
    except Exception as e:
        print(f'{e} has occurred in file {file_name}')
    finally:
        print(datetime.datetime.now(), 'Ending the write file occurance ')

"""Asynchronously monitor files and log counts in count.log at regular intervals"""
async def log_occurance(file_1, file_2):

    try:
        while not stop_event.is_set():
            file1_count = 0
            file2_count = 0
            try:
                async with aiofiles.open(file_1, 'r') as file:
                    file1_count = (await file.read()).splitlines().count('MARUTI')

                async with aiofiles.open(file_2, 'r') as file:
                    file2_count = (await file.read()).splitlines().count('MARUTI')
            except FileNotFoundError:
                pass

            timestamp = datetime.datetime.now()

            async with aiofiles.open('count.log', 'a') as file:
                await file.write(f'[{timestamp}] : File1_count: {file1_count}\tFile2_count: {file2_count}\n')

            await asyncio.sleep(monitor_interval)

    # Re-raise CancelledError so the task can exit immediately during shutdown.
    except asyncio.CancelledError:
        raise
    except Exception as e:
        print(f'Exception occurred while monitoring: {e}\n')
    finally:
        print(datetime.datetime.now(), 'Ending the log_occurance method')

async def main():

    start = datetime.datetime.now()

    # Handles cleaning old files and overriding them in new runs
    for fname in ['file1.txt', 'file2.txt', 'count.log']:
        open(fname, 'w').close()

    print(' File Monitoring started!\n')
    print('Press Ctrl+C to exit\n')

    """instead of creating individual variables for each task , created a list of tasks"""
    # Create asynchronous tasks of writing and monitoring
    tasks = [
     asyncio.create_task(write_in_file("file1.txt", 1)),
     asyncio.create_task(write_in_file("file2.txt", 2)),
     asyncio.create_task(log_occurance("file1.txt", "file2.txt"))
    ]

    # Wait until stop_event is set
    try:
        await stop_event.wait()
        """changed the KeyboardInterrupt Exception to CancelledError exception to catch the correct exception and handle it"""
    except CancelledError:
        print('\nShutting down the system from async task...')
        stop_event.set()

    """handling clean up for tasks where list of tasks replaces individual variables"""
    # Cancel all tasks
    for x in tasks:
        x.cancel()

    # Wait for cancellation to complete
    await asyncio.gather(*tasks, return_exceptions=True)

    elapsed = datetime.datetime.now() - start
    print('System shutdown successful!')
    print(f'Total time elapsed: {elapsed}')


if __name__ == '__main__':
        asyncio.run(main())