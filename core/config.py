"""
配置管理模块
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Config:
    """配置类"""
    
    # MiniMax API配置
    MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
    MINIMAX_API_BASE = os.getenv("MINIMAX_API_BASE", "https://api.minimaxi.com")
    
    # 豆包SeedAce API配置
    SEEDACE_API_KEY = os.getenv("SEEDACE_API_KEY", "")
    SEEDACE_API_BASE = os.getenv("SEEDACE_API_BASE", "https://live.volcengine.com")
    
    # Manim配置
    MANIM_QUALITY = os.getenv("MANIM_QUALITY", "medium")  # low, medium, high
    MANIM_RESOLUTION = os.getenv("MANIM_RESOLUTION", "1280x720")
    
    # 游戏配置
    GAME_DEFAULT_COUNTDOWN = int(os.getenv("GAME_DEFAULT_COUNTDOWN", "30"))
    GAME_QUESTION_COUNT = int(os.getenv("GAME_QUESTION_COUNT", "5"))
    
    # 存储路径
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    OUTPUT_DIR = os.path.join(BASE_DIR, os.getenv("OUTPUT_DIR", "output"))
    STORIES_DIR = os.path.join(OUTPUT_DIR, "stories")
    ANIMATIONS_DIR = os.path.join(OUTPUT_DIR, "animations")
    GAMES_DIR = os.path.join(OUTPUT_DIR, "games")
    
    @classmethod
    def init_dirs(cls):
        """初始化目录结构"""
        for dir_path in [cls.OUTPUT_DIR, cls.STORIES_DIR, cls.ANIMATIONS_DIR, cls.GAMES_DIR]:
            os.makedirs(dir_path, exist_ok=True)
    
    @classmethod
    def check_api_keys(cls):
        """检查API配置"""
        missing = []
        if not cls.MINIMAX_API_KEY or cls.MINIMAX_API_KEY == "your_minimax_api_key_here":
            missing.append("MINIMAX_API_KEY")
        if not cls.SEEDACE_API_KEY or cls.SEEDACE_API_KEY == "your_seedace_api_key_here":
            missing.append("SEEDACE_API_KEY")
        return missing
