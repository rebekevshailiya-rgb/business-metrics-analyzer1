import asyncio,time
async def mock_request(): await asyncio.sleep(.5); return 1
async def main():
    t=time.perf_counter()
    for _ in range(5): await mock_request()
    seq=time.perf_counter()-t
    t=time.perf_counter()
    await asyncio.gather(*(mock_request() for _ in range(5)))
    concurrent=time.perf_counter()-t
    print(f'5 mock requests, 0.5 s each\nSequential: {seq:.3f} s\nConcurrent: {concurrent:.3f} s\nSpeedup: {seq/concurrent:.2f}x')
if __name__=='__main__': asyncio.run(main())
