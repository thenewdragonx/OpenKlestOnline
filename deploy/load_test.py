"""Нагрузочная проверка только собственного локального стенда."""
import argparse, concurrent.futures, time, statistics, urllib.request, urllib.parse, json

def run(url, workers, count):
    def request(_):
        start=time.perf_counter()
        try:
            with urllib.request.urlopen(url,timeout=10) as r:
                size=len(r.read()); ok=r.status==200
        except Exception:
            size=0; ok=False
        return time.perf_counter()-start,size,ok
    start=time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        results=list(pool.map(request,range(count)))
    elapsed=time.perf_counter()-start
    times=sorted(x[0] for x in results)
    return dict(concurrency=workers,requests=count,errors=sum(not x[2] for x in results),rps=round(count/elapsed,2),median_ms=round(statistics.median(times)*1000,2),p95_ms=round(times[(95*count+99)//100-1]*1000,2),bytes=sum(x[1] for x in results))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('url');p.add_argument('--count',type=int,default=200);a=p.parse_args()
    u=urllib.parse.urlsplit(a.url)
    if u.scheme!='http' or u.hostname not in ('127.0.0.1','localhost','::1') or not 1<=a.count<=10000: p.error('Только локальный HTTP стенд, 1–10000 запросов')
    for n in (1,10,25,50,100): print(json.dumps(run(a.url,n,a.count)))
