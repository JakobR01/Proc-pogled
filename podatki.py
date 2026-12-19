import psutil
import time

#procese hranimo med klici, da cpu_percent dobi drugo meritev
shranjeni={}

#vrne seznam procesov: pid, ime, uporabnik, stanje, pomnilnik, cpu
def readProcesses():
    procesi = []
    alive = set()
    for proc in psutil.process_iter(['pid','name','username','status','memory_info']): #vrne psutil.Process
        pid = proc.info['pid']
        if pid not in shranjeni or proc != shranjeni[pid]: #isti pid lahko dobi nov proces
            shranjeni[pid] = proc
        try:
            cpu = shranjeni[pid].cpu_percent(interval=None)/psutil.cpu_count() #prvi klic vrne 0
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        alive.add(pid)
        proces={
            'pid': pid,
            'ime': proc.info['name'],
            'uporabnik': proc.info['username'],
            'stanje': proc.info['status'],
            'pomnilnik': proc.info['memory_info'],
            'cpu': cpu
        }
        if proces['uporabnik'] is None: #sistemski procesi nam ne dajo uporabnika
            proces['uporabnik'] = '—'
        if proces['pomnilnik'] is not None:
            proces['pomnilnik'] = proces['pomnilnik'].rss / 1024 / 1024 #pretvori v MB
        procesi.append(proces)
    for pid in list(shranjeni): #list, ker med sprehodom brišemo
        if pid not in alive:
            del shranjeni[pid]
    return procesi


if __name__ == "__main__":
    readProcesses()
    time.sleep(1)
    for proces in sorted(readProcesses(), key=lambda p: p['cpu'], reverse=True)[:10]:
        print(proces)
