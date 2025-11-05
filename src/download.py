import os, shutil
import aiohttp, asyncio, aiofiles
from tqdm import tqdm
from src.log import log_info


async def download_chunk(
    semaphore: asyncio.Semaphore, task_idx: int, session: aiohttp.ClientSession, url: str,
    chunk_start: int, chunk_end: int, process_bar: tqdm, save_path: str, timeout: int=60 * 3
) -> bool:
    while True:
        range_headers = {'Range': f'bytes={chunk_start}-{chunk_end}'}
        chunk_size = 1024
        try:
            async with semaphore:       # 等待信号量
                async with session.get(url, headers=range_headers, timeout=timeout) as resp:
                    async with aiofiles.open(save_path, 'wb') as fd:
                        # iter_chunked() 设置每次保存文件内容大小，单位bytes
                        async for chunk in resp.content.iter_chunked(chunk_size):
                            await fd.write(chunk)
                            process_bar.update(chunk_size)
                    return True
        except Exception as e:
            log_info(f'第{task_idx}个任务失败，原因：{e}, 正在重试！')


def make_chunk_list(length: int, chunk_size: int) -> list[tuple[int, int]]:
    chunk_list = []
    cur_chunk_idx = 0
    while cur_chunk_idx < length:
        next_chunk_idx = min(cur_chunk_idx + chunk_size, length)
        chunk_list.append((cur_chunk_idx, next_chunk_idx - 1))
        cur_chunk_idx = next_chunk_idx
    return chunk_list


async def download_tool(url: str, length: int, final_save_path: str = '', chunk_size: int = 2, semaphore_cnt: int = 10):
    # 创建任务
    if not final_save_path:
        final_save_path = os.path.join('.', url.split('/')[-1])
    save_dir = os.path.dirname(final_save_path)
    temp_dir = os.path.join(save_dir, '.dl_temp')
    log_info(f'chunk 临时存放位置：{temp_dir}')
    os.makedirs(temp_dir, exist_ok=True)
    task_list = []
    semaphore = asyncio.Semaphore(semaphore_cnt)
    process_bar = tqdm(total=length, unit='B', unit_scale=True)
    # NOTE: 只创建一个session，创建过多会导致报各种错误
    chunk_list = make_chunk_list(length, chunk_size * 1024 * 1024)
    async with aiohttp.ClientSession() as session:
        for idx, (chunk_start, chunk_end) in enumerate(chunk_list):
            save_path = os.path.join(temp_dir, f'{idx}.chunk')
            task_list.append(download_chunk(
                semaphore, idx, session, url,
                chunk_start, chunk_end, process_bar,
                save_path
            ))
        # 下载文件
        results = await asyncio.gather(*task_list)
    log_info(f'共{len(results)}块，都已下载完毕，正在合并！')
    # 合并任务
    async with aiofiles.open(final_save_path, 'wb') as fp:
        for idx in tqdm(range(len(chunk_list)), desc='合并块'):
            chunk_file_name = f'{idx}.chunk'
            async with aiofiles.open(os.path.join(temp_dir, chunk_file_name), 'rb') as chunk_fp:
                await fp.write(await chunk_fp.read())
    # 删除文件夹
    shutil.rmtree(temp_dir)
    log_info(f'文件已保存，地址：{final_save_path}')
