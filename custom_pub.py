import time
import struct
from multiprocessing.shared_memory import SharedMemory

SHM_NAME = "custom_ipc_shm"
SHM_SIZE = 16  # 8 bytes seq counter + 8 bytes timestamp

# Create shared memory (clean up stale segment if it exists)
try:
    shm = SharedMemory(name=SHM_NAME, create=True, size=SHM_SIZE)
except FileExistsError:
    old = SharedMemory(name=SHM_NAME, create=False)
    old.close()
    old.unlink()
    shm = SharedMemory(name=SHM_NAME, create=True, size=SHM_SIZE)

print(f"Publishing on shared memory '{SHM_NAME}'...")

try:
    seq = 0
    while True:
        time.sleep(0.001)
        ts = time.time()
        struct.pack_into("d", shm.buf, 8, ts)  # write timestamp first
        seq += 1
        struct.pack_into("Q", shm.buf, 0, seq)  # then write sequence counter
except KeyboardInterrupt:
    print("\nStopping publisher.")
finally:
    shm.close()
    shm.unlink()
