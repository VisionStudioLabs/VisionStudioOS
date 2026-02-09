
class MemoryPool:
    def __init__(self, pool_size=1000):
        self.pool = queue.Queue(maxsize=pool_size)
        self.allocated = 0
        
    def get_buffer(self, size=1024):
        try:
            buffer = self.pool.get_nowait()
            return buffer
        except queue.Empty:
            self.allocated += 1
            return bytearray(size)
    
    def return_buffer(self, buffer):
        if self.pool.qsize() < self.pool.maxsize:
            self.pool.put(buffer)

# Global memory pool
memory_pool = MemoryPool()
