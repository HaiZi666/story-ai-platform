"""
豆包 SeedAce 2.0 API 客户端
用于故事视频生成
"""

import requests
import time
from typing import Optional
from core.config import Config


class SeedAceClient:
    """豆包 SeedAce 2.0 API 客户端"""
    
    def __init__(self):
        self.api_key = Config.SEEDACE_API_KEY
        self.base_url = Config.SEEDACE_API_BASE
    
    def generate_video(self, story_text: str, video_style: str = "动画风",
                      duration: int = 60) -> dict:
        """
        生成视频
        
        Args:
            story_text: 故事文本
            video_style: 视频风格
            duration: 时长（秒）
            
        Returns:
            包含视频URL的字典
        """
        if not self.api_key:
            raise ValueError("SEEDACE_API_KEY 未配置")
        
        # 注意：这是示例，实际API请参考火山引擎文档
        # https://www.volcengine.com/docs/82379/2291680
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "seedace-2.0",
            "prompt": story_text,
            "duration": duration,
            "style": video_style
        }
        
        try:
            # 提交任务
            response = requests.post(
                f"{self.base_url}/api/v1/video/generate",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            
            task_id = result.get("task_id")
            
            # 轮询任务状态
            return self._wait_for_completion(task_id)
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"SeedAce API请求失败: {str(e)}")
    
    def _wait_for_completion(self, task_id: str, timeout: int = 300) -> dict:
        """等待视频生成完成"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(
                    f"{self.base_url}/api/v1/video/status/{task_id}",
                    headers=headers,
                    timeout=30
                )
                response.raise_for_status()
                result = response.json()
                
                status = result.get("status")
                if status == "completed":
                    return {"success": True, "video_url": result.get("video_url")}
                elif status == "failed":
                    return {"success": False, "error": result.get("error", "生成失败")}
                
                time.sleep(10)  # 等待10秒后再查询
                
            except requests.exceptions.RequestException:
                break
        
        return {"success": False, "error": "等待超时"}


# 全局客户端实例
seedace_client = SeedAceClient()
