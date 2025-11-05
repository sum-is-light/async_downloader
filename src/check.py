import aiohttp


async def request_range_with_url(url: str) -> aiohttp.ClientResponse:
    """ 使用给定的url请求range """
    check_headers = {'Range': 'bytes=0-'}
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=check_headers) as resp:
            return resp
    return None


async def check_support_range(url: str) -> bool:
    """ 检查给定的下载网址是否支持断点续传 """
    resp = await request_range_with_url(url)
    if resp.status != 206:
        return False
    if not resp.headers.get('Content-Range'):
        return False
    return True

async def get_range_length(url: str) -> int:
    """ 获取给定地址的range长度 """
    resp = await request_range_with_url(url)
    content_range = resp.headers.get('Content-Range')
    if not content_range:
        return 0
    return int(content_range.split('/')[-1])
