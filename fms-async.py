import random
import string
import asyncio
import datetime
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

"""Asynchronously monitor files and log counts in count.log at regular intervals"""
async def log_occurance(file_1, file_2):

    try:
        while not stop_event.is_set():
            file1_count = 0
            try:
                async with aiofiles.open(file_1, 'r') as file:
                    file1_count = (await file.read()).splitlines().count('MARUTI')
            except FileNotFoundError:
                pass

            file2_count = 0
            try:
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

async def main():

    start = datetime.datetime.now()

    # Handles cleaning old files and overriding them in new runs
    for fname in ['file1.txt', 'file2.txt', 'count.log']:
        async with aiofiles.open(fname, 'w') as f:
            await f.write('')

    print(' File Monitoring started!\n')
    print('Press Ctrl+C to exit\n')

    # Create asynchronous tasks of writing and monitoring
    writer1 = asyncio.create_task(write_in_file("file1.txt", 1))
    writer2 = asyncio.create_task(write_in_file("file2.txt", 2))
    monitor = asyncio.create_task(log_occurance("file1.txt", "file2.txt"))

    # Wait until stop_event is set
    try:
        await stop_event.wait()
    except KeyboardInterrupt:
        print('\nShutting down the system...')
        stop_event.set()

    # Cancel all tasks
    writer1.cancel()
    writer2.cancel()
    monitor.cancel()

    # Wait for cancellation to complete
    await asyncio.gather(writer1, writer2, monitor, return_exceptions=True)

    elapsed = datetime.datetime.now() - start
    print('System shutdown successful!')
    print(f'Total time elapsed: {elapsed}')


if __name__ == '__main__':
    asyncio.run(main())