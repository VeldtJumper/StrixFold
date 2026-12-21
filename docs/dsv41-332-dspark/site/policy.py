def danger(available,oom,hardware,swap,pressure):
    if available < 4<<30:return 'available below 4 GiB'
    if oom:return 'OOM kill'
    if hardware:return 'GPU or storage error'
    if swap and swap[-1]>=64<<20:return 'swap-out burst'
    if len(swap)>=3 and min(swap[-3:])>=1<<20:return 'sustained swap-out'
    if len(swap)>=6 and all(s>0 for s in swap[-6:]):return 'sustained swap-out'
    if pressure>=6:return 'sustained memory pressure'
    return None
