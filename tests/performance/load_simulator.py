import asyncio
import time
import httpx
import argparse
import statistics
import structlog
import sys

logger = structlog.get_logger(__name__)

async def run_single_job(client: httpx.AsyncClient, target_id: str) -> float:
    """Creates a job, polls until completion, and returns the duration in seconds."""
    start_time = time.perf_counter()
    try:
        # Create job
        resp = await client.post("/api/v1/jobs", json={"target_id": target_id})
        resp.raise_for_status()
        job = resp.json()
        job_id = job["job_id"]
        
        # Poll until complete
        while True:
            resp = await client.get(f"/api/v1/jobs/{job_id}")
            resp.raise_for_status()
            current_status = resp.json()["status"]
            
            if current_status in ["COMPLETED", "FAILED", "CANCELLED"]:
                break
                
            await asyncio.sleep(0.5)
            
        return time.perf_counter() - start_time
    except Exception as e:
        logger.error("Job failed", error=str(e))
        return -1.0

async def simulate_load(concurrency: int):
    """Simulates concurrent jobs against the API."""
    logger.info("Starting Load Simulation", concurrency=concurrency)
    
    # We assume the FastAPI backend is running locally on 8000
    base_url = "http://127.0.0.1:8000"
    
    async with httpx.AsyncClient(base_url=base_url, timeout=30.0) as client:
        # Verify API is up
        try:
            await client.get("/api/v1/health")
        except httpx.ConnectError:
            logger.error(f"API is not running at {base_url}. Please start it first.")
            sys.exit(1)
            
        tasks = []
        for i in range(concurrency):
            tasks.append(run_single_job(client, f"load-target-{i}"))
            
        results = await asyncio.gather(*tasks)
        
    successful_durations = [r for r in results if r > 0]
    failed_count = len(results) - len(successful_durations)
    
    if not successful_durations:
        logger.error("All jobs failed.")
        return
        
    p50 = statistics.median(successful_durations)
    p95 = statistics.quantiles(successful_durations, n=20)[18] if len(successful_durations) >= 20 else max(successful_durations)
    
    logger.info("Load Simulation Completed", 
                total=concurrency, 
                success=len(successful_durations), 
                failed=failed_count,
                p50=f"{p50:.2f}s",
                p95=f"{p95:.2f}s")
                
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--concurrency", type=int, default=10, help="Number of concurrent jobs")
    args = parser.parse_args()
    
    asyncio.run(simulate_load(args.concurrency))
