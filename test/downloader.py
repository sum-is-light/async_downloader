import os
import sys
import asyncio

# 添加src目录到sys.path，以便导入src模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import check_support_range, get_range_length, download_tool


async def test():
    test_url = 'https://openaipublic.azureedge.net/main/whisper/models/aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a/large-v3-turbo.pt'
    test_url = 'https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt'
    test_url = 'https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9/tiny.pt'
    test_url = 'https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt'
    test_url = 'https://download-cdn.jetbrains.com/idea/ideaIU-2025.1.1.exe'
    flag = await check_support_range(test_url)
    if not flag:
        print('不支持')
    else:
        print('支持')
    length = await get_range_length(test_url)
    print('数据长度为：', length)
    # await download_tool(test_url, length, 'medium.pt', task_cnt=10)
    # await download_tool(test_url, length, 'medium.pt', task_cnt=100)
    await download_tool(test_url, length, 'ideaIU-2025.1.1.exe', semaphore_cnt=100)


if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(test())
    # 显式关闭事件循环
    loop.close()
    # asyncio.run(test())
