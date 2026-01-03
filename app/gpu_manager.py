#!/usr/bin/env python3
"""
GPU Manager - Auto-select GPU with least memory usage
"""
import os
from typing import Optional, Dict, List, Any

class GPUManager:
    def __init__(self):
        self.nvml_available = False
        self.pynvml = None
    
    def initialize(self):
        """Initialize NVML"""
        try:
            import pynvml
            pynvml.nvmlInit()
            self.pynvml = pynvml
            self.nvml_available = True
        except Exception:
            self.nvml_available = False
    
    def get_gpu_count(self) -> int:
        """Get number of GPUs"""
        if not self.nvml_available:
            return 0
        try:
            return self.pynvml.nvmlDeviceGetCount()
        except:
            return 0
    
    def get_gpu_info(self, gpu_id: int) -> Optional[Dict[str, Any]]:
        """Get GPU info by ID"""
        if not self.nvml_available:
            return None
        try:
            handle = self.pynvml.nvmlDeviceGetHandleByIndex(gpu_id)
            name = self.pynvml.nvmlDeviceGetName(handle)
            if isinstance(name, bytes):
                name = name.decode()
            memory = self.pynvml.nvmlDeviceGetMemoryInfo(handle)
            util = self.pynvml.nvmlDeviceGetUtilizationRates(handle)
            return {
                "id": gpu_id,
                "name": name,
                "memory_total_mb": memory.total // (1024 * 1024),
                "memory_used_mb": memory.used // (1024 * 1024),
                "memory_free_mb": memory.free // (1024 * 1024),
                "memory_used_percent": round(memory.used / memory.total * 100, 1),
                "gpu_utilization": util.gpu,
                "memory_utilization": util.memory
            }
        except Exception as e:
            return {"id": gpu_id, "error": str(e)}
    
    def get_status(self) -> Dict[str, Any]:
        """Get all GPUs status"""
        if not self.nvml_available:
            return {"available": False, "gpus": [], "message": "NVML not available"}
        
        count = self.get_gpu_count()
        gpus = [self.get_gpu_info(i) for i in range(count)]
        return {
            "available": True,
            "gpu_count": count,
            "gpus": gpus,
            "auto_select_enabled": os.getenv("GPU_AUTO_SELECT", "true").lower() == "true"
        }
    
    def select_best_gpu(self) -> Optional[int]:
        """Select GPU with least memory usage"""
        if not self.nvml_available:
            return None
        
        count = self.get_gpu_count()
        if count == 0:
            return None
        
        best_gpu = None
        min_memory_used = float('inf')
        
        for i in range(count):
            info = self.get_gpu_info(i)
            if info and "error" not in info:
                if info["memory_used_mb"] < min_memory_used:
                    min_memory_used = info["memory_used_mb"]
                    best_gpu = i
        
        return best_gpu
    
    def shutdown(self):
        """Shutdown NVML"""
        if self.nvml_available and self.pynvml:
            try:
                self.pynvml.nvmlShutdown()
            except:
                pass
