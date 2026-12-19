import psutil

#shranimo procese, da lahko izračunamo cpu in za prikaz
shranjeni={}

#vrne seznam procesov: pid, ime, uporabnik, stanje, pomnilnik, cpu
def readProcesses():
    procesi = []
    alive = set()
    for proc in psutil.process_iter(['pid','name','username','status','memory_info','cpu_percent']): #vrne psutil.Process
        pid = proc.info['pid']
        if(pid == 0): # drugace kaze  system idle process
            continue
        if pid not in shranjeni or proc != shranjeni[pid]: #isti pid lahko dobi nov proces
            shranjeni[pid] = proc
        if proc.info['cpu_percent'] is None:
            continue
        cpu = proc.info['cpu_percent']/psutil.cpu_count()
        alive.add(pid)
        proces={
            'pid': pid,
            'ime': proc.info['name'],
            'uporabnik': proc.info['username'],
            'stanje': proc.info['status'],
            'pomnilnik': proc.info['memory_info'],
            'cpu': cpu
        }
        if proces['uporabnik'] is None:
            proces['uporabnik'] = '—'
        if proces['pomnilnik'] is not None:
            proces['pomnilnik'] = proces['pomnilnik'].rss / 1024 / 1024 #pretvori v MB
        procesi.append(proces)
    for pid in list(shranjeni): #list, ker med sprehodom brišemo
        if pid not in alive:
            del shranjeni[pid]
    return procesi


#vrne None, če uspe, sicer besedilo napake
def koncajProces(pid):
    try:
        shranjeni[pid].terminate()
        return None
    except (KeyError, psutil.NoSuchProcess):
        return "Proces se je že končal"
    except psutil.AccessDenied:
        return "Nimam dovoljenja za končanje procesa"
