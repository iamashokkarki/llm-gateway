import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


class RequestLogger:
        
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        self.request_log_file = self.log_dir / "requests.jsonl"
        self.error_log_file = self.log_dir / "errors.jsonl"
        
        print(f"Request logger initialized (logs in {log_dir}/)")
    
    def log_request(
        self,
        user_id: str,
        prompt: str,
        provider: str,
        model: str,
        response: str,
        tokens: dict,
        cost: float,
        cached: bool,
        latency_ms: int,
        metadata: Optional[dict] = None
    ):
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "request",
            "user_id": user_id,
            "provider": provider,
            "model": model,
            "prompt_preview": prompt[:100] + ("..." if len(prompt) > 100 else ""),
            "response_preview": response[:100] + ("..." if len(response) > 100 else ""),
            "tokens": tokens,
            "cost_usd": cost,
            "cached": cached,
            "latency_ms": latency_ms,
            "metadata": metadata or {}
        }
        
        self._write_log(self.request_log_file, log_entry)
    
    def log_error(
        self,
        user_id: str,
        prompt: str,
        provider: str,
        error_type: str,
        error_message: str,
        metadata: Optional[dict] = None
    ):
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "error",
            "user_id": user_id,
            "provider": provider,
            "prompt_preview": prompt[:100] + ("..." if len(prompt) > 100 else ""),
            "error_type": error_type,
            "error_message": error_message,
            "metadata": metadata or {}
        }
        
        self._write_log(self.error_log_file, log_entry)
    
    def _write_log(self, log_file: Path, entry: dict):
        try:
            with open(log_file, 'a') as f:
                f.write(json.dumps(entry) + '\n')
        except Exception as e:
            print(f"Failed to write log: {e}")
    
    def get_recent_logs(self, log_type: str = "request", limit: int = 10) -> list:
                
        log_file = self.request_log_file if log_type == "request" else self.error_log_file
        
        if not log_file.exists():
            return []
        
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
            
            recent_lines = lines[-limit:]            
            entries = [json.loads(line) for line in recent_lines]            
            return entries[::-1]
            
        except Exception as e:
            print(f"Failed to read logs: {e}")
            return []
    
    def get_stats(self) -> dict:        
        stats = {
            "total_requests": 0,
            "total_errors": 0
        }
        
        if self.request_log_file.exists():
            with open(self.request_log_file, 'r') as f:
                stats["total_requests"] = sum(1 for _ in f)
        
        if self.error_log_file.exists():
            with open(self.error_log_file, 'r') as f:
                stats["total_errors"] = sum(1 for _ in f)
        
        return stats