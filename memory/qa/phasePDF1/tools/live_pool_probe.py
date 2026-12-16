import asyncio,os,signal,sys,time
sys.path.insert(0,'/var/lib/kkt_lab/livepool'); sys.path.insert(0, os.getcwd())
import export_pool_live as P
async def idle():
    first = await P.run(os.getpid); os.kill(first, signal.SIGKILL); await asyncio.sleep(0.5)
    try: await asyncio.wait_for(P.run(os.getpid), 20); return 'answered'
    except asyncio.TimeoutError: return 'HUNG >20s'
async def mid():
    t = asyncio.ensure_future(P.run(time.sleep, 3)); await asyncio.sleep(1.5)
    for w in P._POOL._pool: os.kill(w.pid, signal.SIGKILL)
    try: await asyncio.wait_for(t, 20); return 'answered'
    except asyncio.TimeoutError: return 'HUNG >20s'
if __name__ == '__main__':
    mode = sys.argv[1]
    print('RESULT', mode, asyncio.run(idle() if mode == 'idle' else mid()), flush=True)
    os._exit(0)
