import numpy as np
import zenoh
import time

with zenoh.open(zenoh.Config()) as session:
    provider = zenoh.shm.ShmProvider.default_backend(1024 * 1024)
    pub = session.declare_publisher("hoge")
    policy = zenoh.shm.BlockOn(zenoh.shm.GarbageCollect())
    while True:
        time.sleep(0.001)
        ts = time.time() 
        b = np.array(ts).tobytes()
        sbuf = provider.alloc(len(b), policy=policy)
        sbuf[:] = b
        pub.put(sbuf)
