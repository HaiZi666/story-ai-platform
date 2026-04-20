"""
主窗口界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import os
import webbrowser
from datetime import datetime

from core.config import Config
from core.minimax_client import mini_client
from core.manim_renderer import manim_renderer
from core.h5_game_generator import h5_game_generator


class MainWindow:
    """主窗口类"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("课前AI教学资源生成平台")
        self.root.geometry("900x700")
        
        # 初始化目录
        Config.init_dirs()
        
        # 创建notebook（多标签页）
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 创建三个标签页
        self.story_frame = ttk.Frame(self.notebook)
        self.animation_frame = ttk.Frame(self.notebook)
        self.game_frame = ttk.Frame(self.notebook)
        
        self.notebook.add(self.story_frame, text="📖 AI生成故事")
        self.notebook.add(self.animation_frame, text="📐 AI数学动画")
        self.notebook.add(self.game_frame, text="🎮 AI生成游戏")
        
        # 初始化各标签页
        self._init_story_tab()
        self._init_animation_tab()
        self._init_game_tab()
    
    def _init_story_tab(self):
        """故事生成标签页"""
        # 顶部说明
        ttk.Label(self.story_frame, text="AI课前故事生成器", 
                  font=('Arial', 18, 'bold')).pack(pady=10)
        ttk.Label(self.story_frame, text="输入知识点，AI为你生成有趣的故事用于课堂导入",
                  foreground='gray').pack()
        
        # 输入区域
        input_frame = ttk.LabelFrame(self.story_frame, text="输入", padding=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(input_frame, text="知识点：").grid(row=0, column=0, sticky='w')
        self.story_knowledge = ttk.Entry(input_frame, width=50)
        self.story_knowledge.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(input_frame, text="年级：").grid(row=1, column=0, sticky='w')
        self.story_grade = ttk.Combobox(input_frame, width=20, 
                                        values=["小学三年级", "小学四年级", "小学五年级", 
                                               "初中一年级", "初中二年级", "初中三年级",
                                               "高中一年级", "高中二年级", "高中三年级"])
        self.story_grade.grid(row=1, column=1, sticky='w', padx=5, pady=5)
        self.story_grade.current(0)
        
        ttk.Label(input_frame, text="故事风格：").grid(row=2, column=0, sticky='w')
        self.story_style = ttk.Combobox(input_frame, width=20,
                                       values=["冒险", "童话", "生活场景", "历史穿越", "科幻"])
        self.story_style.grid(row=2, column=1, sticky='w', padx=5, pady=5)
        self.story_style.current(0)
        
        ttk.Label(input_frame, text="故事类型：").grid(row=3, column=0, sticky='w')
        self.story_type = ttk.Combobox(input_frame, width=20,
                                      values=["AI生成新故事", "历史故事·趣事"])
        self.story_type.grid(row=3, column=1, sticky='w', padx=5, pady=5)
        self.story_type.current(0)
        
        # 按钮区域
        btn_frame = ttk.Frame(self.story_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="生成故事", command=self.generate_story).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="清空", command=self.clear_story).pack(side='left', padx=5)
        
        # 结果区域
        result_frame = ttk.LabelFrame(self.story_frame, text="生成的故事", padding=10)
        result_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.story_result = scrolledtext.ScrolledText(result_frame, width=80, height=20,
                                                       font=('Arial', 11))
        self.story_result.pack(fill='both', expand=True)
    
    def _init_animation_tab(self):
        """数学动画标签页"""
        ttk.Label(self.animation_frame, text="AI数学动画生成器", 
                  font=('Arial', 18, 'bold')).pack(pady=10)
        ttk.Label(self.animation_frame, text="输入数学知识点，AI为你生成Manim动画",
                  foreground='gray').pack()
        
        # 输入区域
        input_frame = ttk.LabelFrame(self.animation_frame, text="输入", padding=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(input_frame, text="数学知识点：").grid(row=0, column=0, sticky='w')
        self.anim_knowledge = ttk.Entry(input_frame, width=50)
        self.anim_knowledge.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(input_frame, text="动画风格：").grid(row=1, column=0, sticky='w')
        self.anim_style = ttk.Combobox(input_frame, width=20,
                                       values=["简洁学术风", "色彩丰富风", "黑板粉笔画风"])
        self.anim_style.grid(row=1, column=1, sticky='w', padx=5, pady=5)
        self.anim_style.current(0)
        
        ttk.Label(input_frame, text="动画时长（秒）：").grid(row=2, column=0, sticky='w')
        self.anim_duration = ttk.Combobox(input_frame, width=20,
                                          values=["30", "60", "90", "120", "180"])
        self.anim_duration.grid(row=2, column=1, sticky='w', padx=5, pady=5)
        self.anim_duration.current(1)
        
        # 按钮区域
        btn_frame = ttk.Frame(self.animation_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="生成分镜脚本", command=self.generate_storyboard).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="渲染动画", command=self.render_animation).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="清空", command=self.clear_animation).pack(side='left', padx=5)
        
        # 结果区域
        result_frame = ttk.LabelFrame(self.animation_frame, text="分镜脚本 / Manim代码", padding=10)
        result_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.anim_result = scrolledtext.ScrolledText(result_frame, width=80, height=20,
                                                     font=('Consolas', 10))
        self.anim_result.pack(fill='both', expand=True)
    
    def _init_game_tab(self):
        """游戏生成标签页"""
        ttk.Label(self.game_frame, text="AI互动游戏生成器", 
                  font=('Arial', 18, 'bold')).pack(pady=10)
        ttk.Label(self.game_frame, text="输入知识点，AI为你生成H5互动小游戏",
                  foreground='gray').pack()
        
        # 输入区域
        input_frame = ttk.LabelFrame(self.game_frame, text="输入", padding=10)
        input_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(input_frame, text="知识点：").grid(row=0, column=0, sticky='w')
        self.game_knowledge = ttk.Entry(input_frame, width=50)
        self.game_knowledge.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(input_frame, text="年级：").grid(row=1, column=0, sticky='w')
        self.game_grade = ttk.Combobox(input_frame, width=20,
                                       values=["小学三年级", "小学四年级", "小学五年级",
                                              "初中一年级", "初中二年级", "初中三年级",
                                              "高中一年级", "高中二年级", "高中三年级"])
        self.game_grade.grid(row=1, column=1, sticky='w', padx=5, pady=5)
        self.game_grade.current(0)
        
        ttk.Label(input_frame, text="游戏类型：").grid(row=2, column=0, sticky='w')
        self.game_type = ttk.Combobox(input_frame, width=20,
                                     values=["选择题", "判断题", "填空题", "消消乐", "抢答"])
        self.game_type.grid(row=2, column=1, sticky='w', padx=5, pady=5)
        self.game_type.current(0)
        
        ttk.Label(input_frame, text="题目数量：").grid(row=3, column=0, sticky='w')
        self.game_count = ttk.Combobox(input_frame, width=20,
                                       values=["3", "5", "8", "10"])
        self.game_count.grid(row=3, column=1, sticky='w', padx=5, pady=5)
        self.game_count.current(1)
        
        ttk.Label(input_frame, text="难度：").grid(row=4, column=0, sticky='w')
        self.game_difficulty = ttk.Combobox(input_frame, width=20,
                                           values=["简单", "中等", "困难"])
        self.game_difficulty.grid(row=4, column=1, sticky='w', padx=5, pady=5)
        self.game_difficulty.current(1)
        
        # 按钮区域
        btn_frame = ttk.Frame(self.game_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="生成游戏", command=self.generate_game).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="打开游戏", command=self.open_game).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="清空", command=self.clear_game).pack(side='left', padx=5)
        
        # 结果区域
        result_frame = ttk.LabelFrame(self.game_frame, text="游戏生成结果", padding=10)
        result_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.game_result = scrolledtext.ScrolledText(result_frame, width=80, height=18,
                                                      font=('Arial', 11))
        self.game_result.pack(fill='both', expand=True)
    
    # ========== 故事生成相关方法 ==========
    
    def generate_story(self):
        """生成故事"""
        knowledge = self.story_knowledge.get().strip()
        if not knowledge:
            messagebox.showwarning("提示", "请输入知识点")
            return
        
        grade = self.story_grade.get()
        style = self.story_style.get()
        story_type = self.story_type.get()
        
        self.story_result.delete(1.0, 'end')
        self.story_result.insert('end', "正在生成故事，请稍候...\n")
        self.story_result.update()
        
        def do_generate():
            try:
                if story_type == "AI生成新故事":
                    result = mini_client.generate_story(knowledge, grade, style)
                else:
                    result_dict = mini_client.generate_history_story(knowledge, grade)
                    result = f"【历史典故】\n{result_dict.get('典故名称', '')}\n\n【故事正文】\n{result_dict.get('故事正文', '')}\n\n【知识点引入】\n{result_dict.get('知识点引入', '')}"
                
                self.story_result.delete(1.0, 'end')
                self.story_result.insert('end', result)
                
                # 保存到文件
                self._save_story(result, knowledge)
                
            except Exception as e:
                self.story_result.delete(1.0, 'end')
                self.story_result.insert('end', f"生成失败：{str(e)}")
        
        threading.Thread(target=do_generate, daemon=True).start()
    
    def _save_story(self, content, knowledge):
        """保存故事到文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"story_{timestamp}.txt"
        filepath = os.path.join(Config.STORIES_DIR, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"知识点：{knowledge}\n")
            f.write(f"生成时间：{datetime.now()}\n")
            f.write("-" * 50 + "\n\n")
            f.write(content)
        
        self.story_result.insert('end', f"\n\n✅ 故事已保存至：{filepath}")
    
    def clear_story(self):
        """清空故事结果"""
        self.story_knowledge.delete(0, 'end')
        self.story_result.delete(1.0, 'end')
    
    # ========== 动画生成相关方法 ==========
    
    def generate_storyboard(self):
        """生成分镜脚本"""
        knowledge = self.anim_knowledge.get().strip()
        if not knowledge:
            messagebox.showwarning("提示", "请输入数学知识点")
            return
        
        style = self.anim_style.get()
        duration = int(self.anim_duration.get())
        
        self.anim_result.delete(1.0, 'end')
        self.anim_result.insert('end', "正在生成分镜脚本，请稍候...\n")
        self.anim_result.update()
        
        def do_generate():
            try:
                # 生成分镜
                storyboard = mini_client.generate_animation_storyboard(knowledge, style, duration)
                
                self.anim_result.delete(1.0, 'end')
                self.anim_result.insert('end', "【分镜脚本】\n\n")
                self.anim_result.insert('end', storyboard)
                self.anim_result.insert('end', "\n\n正在生成Manim代码...\n")
                self.anim_result.update()
                
                # 生成Manim代码
                manim_code = mini_client.generate_manim_code(knowledge, storyboard, style)
                
                self.anim_result.insert('end', "\n【Manim代码】\n\n")
                self.anim_result.insert('end', manim_code)
                
                # 保存代码
                self._save_manim_code(manim_code, knowledge)
                
            except Exception as e:
                self.anim_result.delete(1.0, 'end')
                self.anim_result.insert('end', f"生成失败：{str(e)}")
        
        threading.Thread(target=do_generate, daemon=True).start()
    
    def render_animation(self):
        """渲染动画"""
        manim_code = self.anim_result.get(1.0, 'end')
        if not manim_code or "生成失败" in manim_code:
            messagebox.showwarning("提示", "请先生成分镜脚本和Manim代码")
            return
        
        def do_render():
            self.anim_result.insert('end', "\n\n正在渲染动画（可能需要几分钟）...\n")
            self.anim_result.update()
            
            result = manim_renderer.render(manim_code)
            
            if result["success"]:
                self.anim_result.insert('end', f"\n✅ 渲染完成！\n视频路径：{result['video_path']}")
            else:
                self.anim_result.insert('end', f"\n❌ 渲染失败：{result['error']}")
        
        threading.Thread(target=do_render, daemon=True).start()
    
    def _save_manim_code(self, code, knowledge):
        """保存Manim代码"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"manim_{timestamp}.py"
        filepath = os.path.join(Config.OUTPUT_DIR, "manim_scripts", filename)
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)
        
        self.anim_result.insert('end', f"\n\n✅ Manim代码已保存至：{filepath}")
    
    def clear_animation(self):
        """清空动画结果"""
        self.anim_knowledge.delete(0, 'end')
        self.anim_result.delete(1.0, 'end')
    
    # ========== 游戏生成相关方法 ==========
    
    def generate_game(self):
        """生成游戏"""
        knowledge = self.game_knowledge.get().strip()
        if not knowledge:
            messagebox.showwarning("提示", "请输入知识点")
            return
        
        grade = self.game_grade.get()
        game_type = self.game_type.get()
        count = int(self.game_count.get())
        difficulty = self.game_difficulty.get()
        
        self.game_result.delete(1.0, 'end')
        self.game_result.insert('end', "正在生成游戏题目，请稍候...\n")
        self.game_result.update()
        
        def do_generate():
            try:
                # 生成题目
                question_types = [game_type] if game_type != "消消乐" else ["选择题"]
                questions = mini_client.generate_game_questions(
                    knowledge, grade, question_types, count, difficulty
                )
                
                if not questions:
                    self.game_result.delete(1.0, 'end')
                    self.game_result.insert('end', "题目生成失败，请重试")
                    return
                
                self.game_result.delete(1.0, 'end')
                self.game_result.insert('end', f"✅ 生成 {len(questions)} 道题目\n\n")
                
                # 生成H5游戏
                result = h5_game_generator.generate_game(
                    game_type, questions,
                    title=f"{knowledge} - {game_type}",
                    countdown=30
                )
                
                if result["success"]:
                    self.game_result.insert('end', f"✅ 游戏生成成功！\n\n")
                    self.game_result.insert('end', f"游戏ID：{result['game_id']}\n")
                    self.game_result.insert('end', f"游戏文件：{result['game_file']}\n")
                    self.game_result.insert('end', f"\n点击「打开游戏」按钮在浏览器中体验！")
                    self.current_game_file = result['game_file']
                else:
                    self.game_result.insert('end', f"游戏生成失败")
                
            except Exception as e:
                self.game_result.delete(1.0, 'end')
                self.game_result.insert('end', f"生成失败：{str(e)}")
        
        threading.Thread(target=do_generate, daemon=True).start()
    
    def open_game(self):
        """在浏览器中打开游戏"""
        if hasattr(self, 'current_game_file') and self.current_game_file:
            webbrowser.open(f"file://{self.current_game_file}")
        else:
            messagebox.showinfo("提示", "请先生成游戏")
    
    def clear_game(self):
        """清空游戏结果"""
        self.game_knowledge.delete(0, 'end')
        self.game_result.delete(1.0, 'end')
        if hasattr(self, 'current_game_file'):
            delattr(self, 'current_game_file')
