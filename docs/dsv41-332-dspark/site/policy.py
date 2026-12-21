def danger(available,oom,hardware,swap,pressure):
    # Emergency floor only. Above it, pressure must persist; swap and faults are independent.
    if available < 3<<30:return 'available below 3 GiB'
    if oom:return 'OOM kill'
    if hardware:return 'GPU or storage error'
    if swap and swap[-1]>=64<<20:return 'swap-out burst'
    if len(swap)>=3 and min(swap[-3:])>=1<<20:return 'sustained swap-out'
    if len(swap)>=6 and all(s>0 for s in swap[-6:]):return 'sustained swap-out'
    if pressure>=6:return 'sustained memory pressure'
    return None
