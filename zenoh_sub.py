import time
import numpy as np
import zenoh


with zenoh.open(zenoh.Config()) as session:
    latency_samples = []
    collection_start_time = time.time()
    sample_period = 10.0  # 10 seconds



    def callback(sample: zenoh.Sample):
        current_time = time.time()
        b = sample.payload.to_bytes()
        arr = np.frombuffer(b)
        t_send = arr[0]
        latency = current_time - t_send

        # Collect samples during the 10-second window
        if current_time - collection_start_time <= sample_period:
            latency_samples.append(latency)

    session.declare_subscriber("hoge", callback)

    print("Starting latency measurement for 10 seconds...")

    while True:
        current_time = time.time()
        elapsed = current_time - collection_start_time

        if elapsed >= sample_period and len(latency_samples) > 0:
            # Compute percentile statistics
            latency_array = np.array(latency_samples)
            percentiles = [50, 75, 90, 95, 99]
            stats = np.percentile(latency_array, percentiles)

            # Display results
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

            # Reset for next collection period
            latency_samples = []
            collection_start_time = current_time
            print(f"\nStarting next measurement cycle...")

        time.sleep(0.1)

