import random
import string
import threading
import time
import datetime

file1_interval =1
file2_interval =2
monitor_interval = 3

stop_event = threading.Event()

"""handles  Generation of pseudo strings with atleast 50% probability of getting 'MARUTI' """
def generate_random_string():

    characters = string.ascii_letters + string.digits + string.punctuation

    if random.random() < 0.6:
        return 'MARUTI'
    else:
        return ''.join([random.choice(characters) for _ in range(random.randint(6,10))]).upper()

"""Performs Write in files in regular intervals"""
def write_in_file(file_name,file_number):

    if file_number == 1:
        interval = file1_interval
    else:
        interval = file2_interval

    try:
        while not stop_event.is_set():
            if file_name.endswith('.txt'):
                with open(file_name, 'a') as file:
                    file.write(generate_random_string()+'\n')
                    file.flush()
                time.sleep(interval)
            else:
                raise Exception('Invalid File extension')
    except Exception as e:
        print(e,'for file', file_name)
    finally:
        print('Writing operation has ended.')

"""Logs the occurance of 'MARUTI' in count.log file at regular intervals"""
def log_occurance(file_1,file_2):
    try:
        while not stop_event.is_set():
            file1_count = 0
            file2_count = 0
            """reduced the use of try block"""
            try:
                with open(file_1, 'r') as file:
                    file1_count = file.read().splitlines().count('MARUTI')

                with open(file_2, 'r') as file:
                    file2_count = file.read().splitlines().count('MARUTI')
            except FileNotFoundError as f:
                print(f'File not found : {f}')

            try:
                timestamp = datetime.datetime.now()

                #opens the file if exists else create one and then performs write operation
                with open('count.log','a') as file:
                    file.write(f'[{timestamp}]File1_count: {file1_count}\tFile2_count: {file2_count}\n')

                time.sleep(monitor_interval)
            except Exception as e:
                print('Error while logging data : ',e)

    except Exception as e:
        print(f'Exception occurred while monitoring: {e}\n')
    finally:
        print('Logging operation has ended.')

def main():

    start = datetime.datetime.now()

    # Handles cleaning old files and overriding them in new runs
    for fname in ['file1.txt', 'file2.txt','count.log']:
        open(fname,'w').close()

    # Creating threads
    file1_thread = threading.Thread(target=write_in_file,args=('file1.txt',1))
    file2_thread = threading.Thread(target=write_in_file,args=('file2.txt',2))
    monitoring_thread = threading.Thread(target=log_occurance,args=('file1.txt','file2.txt'))

    #running threads
    file1_thread.start()
    file2_thread.start()
    monitoring_thread.start()

    print('File Monitoring started!\n')
    print('Press Ctrl+C to exit\n')


    try:
        # main funciton waits till the evnet is triggered
        while not stop_event.is_set():
            time.sleep(0.1)

    except KeyboardInterrupt:
        # This catches Ctrl+C if signal handler doesn't
        print("Shutting down the system ...")
        stop_event.set()

        """brought the thread handling in the except block"""
        file1_thread.join(timeout=2)
        file2_thread.join(timeout=2)
        monitoring_thread.join(timeout=2)
    finally:
        print('System shutdown successful!')
        print('Time elapsed: ', datetime.datetime.now() - start)

if __name__ == '__main__':
    main()