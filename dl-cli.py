import time
import asyncio
from argparse import ArgumentParser
from src.log import log_info
from src import check_support_range, get_range_length, download_tool


async def main(url: str, save_path: str, chunk_size: int=2, semaphore_cnt: int = 10):
    log_info(f'下载地址： {url}')
    flag = await check_support_range(url)
    if not flag:
        log_info('不支持该技术，无法进行加速下载！')
        return
    length = await get_range_length(url)
    log_info(f'数据长度为：{length}')
    start_tm = time.time()
    await download_tool(url, length, save_path, chunk_size, semaphore_cnt=semaphore_cnt)
    end_tm = time.time()
    use_tm = end_tm - start_tm
    use_tm_str = f'{use_tm: .2f}秒'
    # 一小时以内
    if 60 < use_tm < 3600:
        m = use_tm // 60
        use_tm_str = f'{m}分钟{use_tm - m * 60: .2f}秒'
    elif use_tm > 3600:
        h = use_tm // 3600
        use_tm = use_tm - 3600 * h
        m = use_tm // 60
        use_tm_str = f'{h}小时{m}分钟{use_tm - m * 60: .2f}秒'
    log_info(f'下载完毕，耗时：{use_tm_str}')


if __name__ == '__main__':
    # 解析参数
    parser = ArgumentParser(description='异步协程下载工具（async downloader）')
    parser.add_argument('url', help='需要下载的网络地址')
    parser.add_argument('save_path', help='需要保存的文件名')
    parser.add_argument('-t', '--task_cnt', type=int, default=100, help='每次运行的最大任务数量')
    parser.add_argument('-c', '--chunk_size', type=int, default=2, help='每个块大小，单位未MB，默认为2')
    args = parser.parse_args()
    # 启动事件循环，启动任务
    loop = asyncio.get_event_loop()
    main_coroutine = main(args.url, args.save_path, args.chunk_size, args.task_cnt)
    loop.run_until_complete(main_coroutine)
    # 显式关闭事件循环
    loop.close()
