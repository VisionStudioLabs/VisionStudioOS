
import asyncio
import concurrent.futures
from typing import List, Callable, Any

class AsyncPipelineProcessor:
    def __init__(self, max_workers=4):
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=max_workers)
        
    async def execute_parallel(self, tasks: List[Callable]) -> List[Any]:
        """Execute tasks in parallel"""
        loop = asyncio.get_event_loop()
        futures = [loop.run_in_executor(self.executor, task) for task in tasks]
        results = await asyncio.gather(*futures)
        return results
    
    async def execute_pipeline(self, stages: List[Callable], data: Any) -> Any:
        """Execute pipeline stages with async optimization"""
        result = data
        for stage in stages:
            if asyncio.iscoroutinefunction(stage):
                result = await stage(result)
            else:
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(self.executor, stage, result)
        return result

# Global async processor
async_processor = AsyncPipelineProcessor()
