"""
MiniMax API 客户端
用于故事生成、动画分镜生成、游戏题目生成
"""

import json
import time
import requests
from typing import Optional, Dict, Any
from core.config import Config


class MiniMaxClient:
    """MiniMax API 客户端"""
    
    def __init__(self):
        self.api_key = Config.MINIMAX_API_KEY
        self.base_url = Config.MINIMAX_API_BASE
        self.model = "MiniMax-Text-01"  # 或其他可用模型
    
    def generate(self, prompt: str, system_prompt: str = "", max_tokens: int = 2000, temperature: float = 0.7) -> str:
        """
        调用MiniMax API生成文本
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示
            max_tokens: 最大生成token数
            temperature: 温度参数
            
        Returns:
            生成的文本内容
        """
        if not self.api_key:
            raise ValueError("MINIMAX_API_KEY 未配置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/v1/text/chatcompletion_v2",
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except requests.exceptions.RequestException as e:
            raise Exception(f"MiniMax API请求失败: {str(e)}")
    
    def generate_story(self, knowledge_point: str, grade_level: str, 
                       story_style: str, main_character: str = "") -> str:
        """
        生成故事
        
        Args:
            knowledge_point: 知识点
            grade_level: 年级
            story_style: 故事风格
            main_character: 主角信息
            
        Returns:
            生成的故事文本
        """
        prompt = f"""你是一位专业的教育故事作家。请根据以下信息创作一个适合课堂导入的故事：

知识点：{knowledge_point}
年级：{grade_level}
故事风格：{story_style}
主角：{main_character or '可与学生年级匹配'}

要求：
1. 故事时长约 30-60 秒朗读时间（150-300 字）
2. 故事要有趣、有悬念，能吸引学生注意力
3. 自然地引出即将讲解的知识点
4. 适合 {grade_level} 学生理解
5. 结尾留有讨论空间

请直接输出故事内容，不要包含其他说明。"""
        
        return self.generate(prompt, max_tokens=1000, temperature=0.8)
    
    def generate_history_story(self, knowledge_point: str, grade_level: str) -> Dict[str, str]:
        """
        生成历史故事（包含典故、故事正文、知识点引入）
        
        Returns:
            包含历史典故、故事正文、知识点引入的字典
        """
        prompt = f"""你是一位历史故事专家。请根据以下知识点，搜索相关的历史典故和故事：

知识点：{knowledge_point}
年级：{grade_level}

请输出格式如下：
【历史典故】
典故名称/来源：xxx

【故事正文】
（完整的故事情节，200-400字）

【知识点引入】
（故事如何引出本课知识点）

请直接输出，不要包含其他说明。"""
        
        result = self.generate(prompt, max_tokens=1500, temperature=0.7)
        
        # 解析结果
        story_data = {"典故名称": "", "故事正文": "", "知识点引入": ""}
        current_key = None
        
        for line in result.split('\n'):
            if '【历史典故】' in line:
                current_key = "典故名称"
            elif '【故事正文】' in line:
                current_key = "故事正文"
            elif '【知识点引入】' in line:
                current_key = "知识点引入"
            elif current_key and line.strip():
                if story_data[current_key]:
                    story_data[current_key] += "\n" + line.strip()
                else:
                    story_data[current_key] = line.strip()
        
        return story_data
    
    def generate_animation_storyboard(self, knowledge_point: str, 
                                     animation_style: str, duration: int) -> str:
        """
        生成数学动画分镜脚本
        
        Args:
            knowledge_point: 数学知识点
            animation_style: 动画风格
            duration: 时长（秒）
            
        Returns:
            分镜脚本
        """
        prompt = f"""你是一位专业的数学动画导演。请为以下数学知识点设计动画分镜脚本：

知识点：{knowledge_point}
动画风格：{animation_style}
时长：{duration} 秒

要求：
1. 分步骤描述动画场景，每个步骤说明：场景内容、动画效果、时长
2. 考虑数学概念的特点，设计直观的可视化方式
3. 标注关键帧的数学元素
4. 适合 {animation_style} 风格

请输出分镜脚本，格式如下：
【步骤1】场景描述 | 动画效果 | 时长
【步骤2】场景描述 | 动画效果 | 时长
..."""
        
        return self.generate(prompt, max_tokens=1500, temperature=0.6)
    
    def generate_manim_code(self, knowledge_point: str, storyboard: str,
                           animation_style: str, resolution: str = "1280x720") -> str:
        """
        生成Manim Python代码
        
        Args:
            knowledge_point: 知识点
            storyboard: 分镜脚本
            animation_style: 动画风格
            resolution: 分辨率
            
        Returns:
            Manim Python代码
        """
        prompt = f"""你是一位Manim动画专家。请根据以下分镜脚本生成Python代码：

知识点：{knowledge_point}
动画风格：{animation_style}
分辨率：{resolution}

分镜脚本：
{storyboard}

要求：
1. 使用ManimCE语法
2. 代码必须可执行
3. 使用{animation_style}配色
4. 合理使用Transform, Write, ReplacementTransform等动画函数
5. 添加适当的pause()增强节奏感
6. 确保数学公式和图形准确

请直接输出Python代码，不要包含任何说明和注释。"""
        
        return self.generate(prompt, max_tokens=2000, temperature=0.3)
    
    def generate_game_questions(self, knowledge_point: str, grade_level: str,
                               question_types: list, question_count: int = 5,
                               difficulty: str = "中等") -> list:
        """
        生成游戏题目
        
        Args:
            knowledge_point: 知识点
            grade_level: 年级
            question_types: 题目类型列表
            question_count: 题目数量
            difficulty: 难度
            
        Returns:
            题目列表
        """
        types_str = "、".join(question_types)
        
        prompt = f"""你是一位资深数学教师。请为以下知识点生成配套的课堂互动游戏题目：

知识点：{knowledge_point}
年级：{grade_level}
题目类型：{types_str}
题目数量：{question_count}
难度等级：{difficulty}

要求：
1. 题目要紧扣知识点，有代表性
2. 选择题要有清晰的题干和3-5个选项，正确答案唯一
3. 填空题要合理设置空缺
4. 判断题要明确对错
5. 答案要准确，解析要清晰

请以JSON格式输出：
{{
  "questions": [
    {{
      "type": "选择题",
      "question": "题目内容",
      "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
      "answer": "A",
      "analysis": "解析说明"
    }},
    {{
      "type": "填空题",
      "question": "题目内容___填空内容",
      "answer": "填空答案",
      "analysis": "解析说明"
    }}
  ]
}}

请直接输出JSON，不要包含其他说明。"""
        
        result = self.generate(prompt, max_tokens=2000, temperature=0.5)
        
        # 解析JSON
        try:
            # 尝试提取JSON
            start = result.find('{')
            end = result.rfind('}') + 1
            if start != -1 and end != 0:
                json_str = result[start:end]
                data = json.loads(json_str)
                return data.get("questions", [])
        except json.JSONDecodeError:
            pass
        
        return []


    def generate_video(self, prompt: str, duration: int = 6) -> dict:
        """
        使用MiniMax API生成视频
        
        Args:
            prompt: 英文视频生成提示词
            duration: 视频时长（秒），默认6秒
            
        Returns:
            包含视频URL或任务ID的字典
        """
        if not self.api_key:
            raise ValueError("MINIMAX_API_KEY 未配置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # MiniMax 视频生成 API 端点（注意：视频API使用不同的域名）
        video_url = "https://api.minimaxi.com/v1/video_generation"
        
        payload = {
            "model": "MiniMax-Hailuo-2.3",
            "prompt": prompt,
            "duration": duration,
            "resolution": "1080P"  # 可选 768P 或 1080P
        }
        
        try:
            # 步骤1: 提交视频生成任务
            response = requests.post(
                video_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            print(f"[DEBUG] MiniMax video response status: {response.status_code}")
            print(f"[DEBUG] MiniMax video response body: {response.text[:200]}")
            response.raise_for_status()
            result = response.json()
            
            # 获取 task_id
            task_id = result.get("task_id")
            print(f"[DEBUG] Extracted task_id: {task_id}")
            if not task_id:
                return {"success": False, "error": "视频生成失败，未获取到任务ID"}
            
            # 步骤2: 轮询等待视频生成完成
            return self._wait_for_video(task_id, headers)
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"MiniMax视频API请求失败: {str(e)}")
    
    def _wait_for_video(self, task_id: str, headers: dict, timeout: int = 600) -> dict:
        """轮询等待视频生成完成"""
        query_url = "https://api.minimaxi.com/v1/query/video_generation"
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # 查询视频生成状态
                response = requests.get(
                    query_url,
                    headers=headers,
                    params={"task_id": task_id},
                    timeout=30
                )
                response.raise_for_status()
                result = response.json()
                
                status = result.get("status")
                
                if status == "Success":
                    # 步骤3: 获取视频下载链接
                    file_id = result.get("file_id")
                    if file_id:
                        download_url = self._fetch_video_url(file_id, headers)
                        return {"success": True, "video_url": download_url}
                    return {"success": False, "error": "视频生成成功但未获取到文件ID"}
                elif status == "Fail":
                    error_msg = result.get("error_message", "视频生成失败")
                    return {"success": False, "error": error_msg}
                
                # 等待10秒后继续轮询（推荐间隔）
                time.sleep(10)
                
            except requests.exceptions.RequestException:
                break
        
        return {"success": False, "error": "视频生成超时"}
    
    def _fetch_video_url(self, file_id: str, headers: dict) -> str:
        """获取视频下载链接"""
        url = "https://api.minimaxi.com/v1/files/retrieve"
        response = requests.get(
            url,
            headers=headers,
            params={"file_id": file_id},
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        return result.get("file", {}).get("download_url", "")


# 全局客户端实例
mini_client = MiniMaxClient()
