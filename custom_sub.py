import time
import struct
import numpy as np
from multiprocessing.shared_memory import SharedMemory

SHM_NAME = "custom_ipc_shm"

shm = SharedMemory(name=SHM_NAME, create=False)

try:
    latency_samples = []
    collection_start_time = time.time()
    sample_period = 10.0
    last_seq = 0

    print("Starting latency measurement for 10 seconds...")

    while True:
        # Spin-wait for new sequence number
        seq = struct.unpack_from("Q", shm.buf, 0)[0]
        if seq == last_seq:
            continue
        last_seq = seq

        current_time = time.time()
        t_send = struct.unpack_from("d", shm.buf, 8)[0]
        latency = current_time - t_send

        if current_time - collection_start_time <= sample_period:
            latency_samples.append(latency)

        elapsed = current_time - collection_start_time
        if elapsed >= sample_period and len(latency_samples) > 0:
            latency_array = np.array(latency_samples)
            percentiles = [50, 75, 90, 95, 99]
            stats = np.percentile(latency_array, percentiles)

            print(f"\nLatency Statistics (from {len(latency_samples)} samples over {sample_period} seconds):")
            print(f"  50th percentile (median): {stats[0]*1000:.3f} ms")
            print(f"  75th percentile:          {stats[1]*1000:.3f} ms")
            print(f"  90th percentile:          {stats[2]*1000:.3f} ms")
            print(f"  95th percentile:          {stats[3]*1000:.3f} ms")
            print(f"  99th percentile:          {stats[4]*1000:.3f} ms")
            print(f"  Min latency:              {np.min(latency_array)*1000:.3f} ms")
            print(f"  Max latency:              {np.max(latency_array)*1000:.3f} ms")
            print(f"  Mean latency:             {np.mean(latency_array)*1000:.3f} ms")
            print(f"  Std deviation:            {np.std(latency_array)*1000:.3f} ms")

            latency_samples = []
            collection_start_time = current_time
            print(f"\nStarting next measurement cycle...")

except KeyboardInterrupt:
    print("\nStopping subscriber.")
finally:
    shm.close()
