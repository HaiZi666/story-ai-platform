"""
Manim 渲染服务模块
"""

import os
import subprocess
import tempfile
from datetime import datetime
from core.config import Config


class ManimRenderer:
    """Manim渲染器"""
    
    def __init__(self):
        self.quality = Config.MANIM_QUALITY
        self.resolution = Config.MANIM_RESOLUTION
        self.output_dir = Config.ANIMATIONS_DIR
        self.scripts_dir = os.path.join(Config.OUTPUT_DIR, "manim_scripts")
        os.makedirs(self.scripts_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
    
    def render(self, manim_code: str, scene_name: str = "ManimScene") -> dict:
        """
        渲染Manim动画
        
        Args:
            manim_code: Manim Python代码
            scene_name: 场景类名
            
        Returns:
            包含渲染结果的字典
        """
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        script_name = f"animation_{timestamp}.py"
        script_path = os.path.join(self.scripts_dir, script_name)
        
        # 写入脚本文件
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(manim_code)
        
        # 准备输出文件名
        output_name = f"animation_{timestamp}"
        output_path = os.path.join(self.output_dir, output_name)
        
        try:
            # 执行Manim渲染
            # 使用 -qm 参数生成中等质量视频
            cmd = [
                "manim",
                "-qm",  # 中等质量
                "-o", output_name,
                script_path,
                scene_name
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5分钟超时
                cwd=self.output_dir
            )
            
            if result.returncode == 0:
                # 查找生成的视频文件
                video_file = self._find_output_file(output_name)
                if video_file:
                    return {
                        "success": True,
                        "video_path": video_file,
                        "script_path": script_path
                    }
            
            return {
                "success": False,
                "error": result.stderr or "渲染失败"
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "渲染超时（超过5分钟）"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "Manim未安装，请执行: pip install manim"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _find_output_file(self, base_name: str) -> str:
        """查找生成的视频文件"""
        # Manim会在 media/videos 目录生成视频
        video_dir = os.path.join(self.output_dir, "media", "videos")
        
        if not os.path.exists(video_dir):
            return ""
        
        for root, dirs, files in os.walk(video_dir):
            for file in files:
                if file.startswith(base_name) and file.endswith(".mp4"):
                    return os.path.join(root, file)
        
        return ""


# 全局渲染器实例
manim_renderer = ManimRenderer()
