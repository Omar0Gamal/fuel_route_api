import requests
import time
import statistics

API_URL = "http://localhost:8000/api/route/"
TEST_CASES = [
    {"start": "New York, NY", "finish": "Los Angeles, CA"},
    {"start": "Chicago, IL", "finish": "Houston, TX"},
    {"start": "Seattle, WA", "finish": "Miami, FL"},
    {"start": "Denver, CO", "finish": "Phoenix, AZ"},
    {"start": "Boston, MA", "finish": "Atlanta, GA"}
]
NUM_RUNS = 2 

def run_benchmarks():
    print(f"Starting API Benchmark against {API_URL}...")
    print("-" * 50)
    
    all_times = []
    
    for i, test in enumerate(TEST_CASES, 1):
        print(f"Test Case {i}: {test['start']} -> {test['finish']}")
        
        for run in range(1, NUM_RUNS + 1):
            start_time = time.perf_counter()
            try:
                response = requests.post(API_URL, json=test, timeout=30)
                end_time = time.perf_counter()
                
                duration = end_time - start_time
                all_times.append(duration)
                
                status = "OK" if response.status_code == 200 else f"ERROR ({response.status_code})"
                cached = response.headers.get('X-Cache', 'Unknown')
                
                print(f"  Run {run}: {duration:.4f}s | Status: {status}")
                
            except Exception as e:
                print(f"  Run {run}: FAILED | {str(e)}")
        
        print("-" * 30)

    if all_times:
        min_time = min(all_times)
        max_time = max(all_times)
        avg_time = statistics.mean(all_times)
        
        print("\nBENCHMARK RESULTS")
        print("=" * 50)
        print(f"Total Requests: {len(all_times)}")
        print(f"Min Latency:    {min_time:.4f}s")
        print(f"Max Latency:    {max_time:.4f}s")
        print(f"Avg Latency:    {avg_time:.4f}s")
        print("=" * 50)
        print("Note: Run 1 includes external API calls + PostGIS processing.")
        print("      Run 2 represents a full Redis cache hit.")
    else:
        print("No results collected.")

if __name__ == "__main__":
    run_benchmarks()
