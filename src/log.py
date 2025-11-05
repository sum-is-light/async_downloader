from datetime import datetime


def log_info(msg: str):
    cur_time = datetime.now()
    time_str = cur_time.strftime('%Y-%m-%d %H:%M:%S')
    print(f'[{time_str}] async-downloader msg: {msg}')
