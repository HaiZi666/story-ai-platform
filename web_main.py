#!/usr/bin/env python3
"""
课前AI教学资源生成平台 - Web版本
使用Flask提供Web界面
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify, send_file
import threading
import uuid
import json
import time
from datetime import datetime

from core.config import Config
from core.minimax_client import mini_client
from core.manim_renderer import manim_renderer
from core.h5_game_generator import h5_game_generator

import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'story-ai-platform-secret-key'
app.config['OUTPUT_DIR'] = Config.OUTPUT_DIR

# 初始化目录
Config.init_dirs()

# 存储生成状态
tasks = {}


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/story/generate', methods=['POST'])
def generate_story():
    """生成故事"""
    data = request.json
    knowledge = data.get('knowledge', '').strip()
    grade = data.get('grade', '初中一年级')
    style = data.get('style', '冒险')
    story_type = data.get('story_type', 'AI生成新故事')
    
    if not knowledge:
        return jsonify({'success': False, 'error': '请输入知识点'})
    
    task_id = str(uuid.uuid4())
    tasks[task_id] = {'status': 'generating', 'type': 'story', 'result': '', 'script_prompt': '', 'video_url': ''}
    
    def do_generate():
        try:
            if story_type == "AI生成新故事":
                result = mini_client.generate_story(knowledge, grade, style)
            else:
                result_dict = mini_client.generate_history_story(knowledge, grade)
                result = f"【历史典故】\n{result_dict.get('典故名称', '')}\n\n【故事正文】\n{result_dict.get('故事正文', '')}\n\n【知识点引入】\n{result_dict.get('知识点引入', '')}"
            
            # 保存到文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"story_{timestamp}.txt"
            filepath = os.path.join(Config.STORIES_DIR, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"知识点：{knowledge}\n")
                f.write(f"生成时间：{datetime.now()}\n")
                f.write("-" * 50 + "\n\n")
                f.write(result)
            
            tasks[task_id].update({
                'status': 'completed',
                'type': 'story',
                'result': result,
                'filepath': filepath,
                'knowledge': knowledge,
                'grade': grade,
                'style': style,
                'story_type': story_type
            })
        except Exception as e:
            tasks[task_id] = {'status': 'failed', 'type': 'story', 'error': str(e)}
    
    threading.Thread(target=do_generate, daemon=True).start()
    return jsonify({'success': True, 'task_id': task_id})


@app.route('/api/story/status/<task_id>')
def story_status(task_id):
    """查询故事生成状态"""
    task = tasks.get(task_id)
    if not task:
        return jsonify({'status': 'not_found'})
    return jsonify({
        'status': task['status'], 
        'result': task.get('result', ''), 
        'error': task.get('error', ''),
        'script_prompt': task.get('script_prompt', ''),
        'video_url': task.get('video_url', '')
    })


@app.route('/api/story/update', methods=['POST'])
def update_story():
    """更新故事内容（编辑）"""
    data = request.json
    task_id = data.get('task_id', '')
    edited_story = data.get('story', '')
    
    if not task_id or task_id not in tasks:
        return jsonify({'success': False, 'error': '任务不存在'})
    
    tasks[task_id]['result'] = edited_story
    tasks[task_id]['edited'] = True
    return jsonify({'success': True})


@app.route('/api/story/script-prompt', methods=['POST'])
def generate_script_prompt():
    """根据故事生成视频剧本提示词"""
    data = request.json
    task_id = data.get('task_id', '')
    story = data.get('story', '').strip()
    video_style = data.get('video_style', '动画风')
    
    if not task_id or task_id not in tasks:
        return jsonify({'success': False, 'error': '任务不存在'})
    
    if not story:
        return jsonify({'success': False, 'error': '请输入故事内容'})
    
    subtask_id = str(uuid.uuid4())
    tasks[subtask_id] = {'status': 'generating', 'type': 'script_prompt'}
    
    def do_generate():
        try:
            prompt = f"""你是一个视频剧本创作专家。请根据以下故事内容，生成一段详细的视频生成提示词（用于AI视频生成模型）：

故事内容：
{story}

视频风格：{video_style}

要求：
1. 描述场景画面、人物动作、情感表达
2. 使用英文提示词（因为大多数AI视频模型使用英文）
3. 提示词要详细、具体，包含场景描述、人物特征、动作、氛围等
4. 长度适中（50-150词），便于AI视频模型理解

请直接输出提示词内容，不要包含解释说明。"""
            
            script_prompt = mini_client.generate(prompt, max_tokens=500, temperature=0.7)
            tasks[task_id]['script_prompt'] = script_prompt
            tasks[subtask_id]['status'] = 'completed'
            
        except Exception as e:
            tasks[subtask_id]['status'] = 'failed'
            tasks[subtask_id]['error'] = str(e)
    
    threading.Thread(target=do_generate, daemon=True).start()
    return jsonify({'success': True, 'subtask_id': subtask_id})


@app.route('/api/story/update-script-prompt', methods=['POST'])
def update_script_prompt():
    """更新剧本提示词（编辑）"""
    data = request.json
    task_id = data.get('task_id', '')
    edited_prompt = data.get('script_prompt', '')
    
    if not task_id or task_id not in tasks:
        return jsonify({'success': False, 'error': '任务不存在'})
    
    tasks[task_id]['script_prompt'] = edited_prompt
    tasks[task_id]['script_edited'] = True
    return jsonify({'success': True})


@app.route('/api/story/generate-video', methods=['POST'])
def generate_video():
    """根据剧本提示词生成视频（使用MiniMax API）"""
    data = request.json
    task_id = data.get('task_id', '')
    script_prompt = data.get('script_prompt', '').strip()
    
    print(f"[DEBUG] generate-video called: task_id={task_id}, prompt_len={len(script_prompt)}")
    
    if not task_id or task_id not in tasks:
        return jsonify({'success': False, 'error': '任务不存在'})
    
    if not script_prompt:
        return jsonify({'success': False, 'error': '请先生成或输入剧本提示词'})
    
    videotask_id = str(uuid.uuid4())
    tasks[videotask_id] = {'status': 'generating', 'type': 'video'}
    
    def do_generate():
        try:
            # 使用 MiniMax 视频生成 API
            result = mini_client.generate_video(script_prompt, duration=5)
            
            if result.get('success'):
                video_url = result.get('video_url', '')
                tasks[task_id]['video_url'] = video_url
                tasks[videotask_id]['status'] = 'completed'
                tasks[videotask_id]['video_url'] = video_url
            else:
                tasks[videotask_id]['status'] = 'failed'
                tasks[videotask_id]['error'] = result.get('error', '视频生成失败')
                    
        except Exception as e:
            tasks[videotask_id]['status'] = 'failed'
            tasks[videotask_id]['error'] = str(e)
    
    threading.Thread(target=do_generate, daemon=True).start()
    return jsonify({'success': True, 'videotask_id': videotask_id})


@app.route('/api/story/video-status/<videotask_id>')
def video_status(videotask_id):
    """查询视频生成状态"""
    task = tasks.get(videotask_id)
    if not task:
        return jsonify({'status': 'not_found'})
    return jsonify({
        'status': task['status'],
        'video_url': task.get('video_url', ''),
        'error': task.get('error', '')
    })


@app.route('/api/animation/storyboard', methods=['POST'])
def generate_storyboard():
    """生成分镜脚本"""
    data = request.json
    knowledge = data.get('knowledge', '').strip()
    style = data.get('style', '简洁学术风')
    duration = int(data.get('duration', 60))
    
    if not knowledge:
        return jsonify({'success': False, 'error': '请输入数学知识点'})
    
    task_id = str(uuid.uuid4())
    tasks[task_id] = {'status': 'generating', 'type': 'storyboard', 'storyboard': '', 'code': ''}
    
    def do_generate():
        try:
            # 生成分镜
            storyboard = mini_client.generate_animation_storyboard(knowledge, style, duration)
            
            # 生成Manim代码
            manim_code = mini_client.generate_manim_code(knowledge, storyboard, style)
            
            # 保存代码
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"manim_{timestamp}.py"
            filepath = os.path.join(Config.OUTPUT_DIR, "manim_scripts", filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(manim_code)
            
            tasks[task_id].update({
                'status': 'completed',
                'type': 'storyboard',
                'storyboard': storyboard,
                'code': manim_code,
                'filepath': filepath
            })
        except Exception as e:
            tasks[task_id] = {'status': 'failed', 'type': 'storyboard', 'error': str(e)}
    
    threading.Thread(target=do_generate, daemon=True).start()
    return jsonify({'success': True, 'task_id': task_id})


@app.route('/api/animation/status/<task_id>')
def animation_status(task_id):
    """查询动画生成状态"""
    task = tasks.get(task_id)
    if not task:
        return jsonify({'status': 'not_found'})
    return jsonify({
        'status': task['status'],
        'storyboard': task.get('storyboard', ''),
        'code': task.get('code', ''),
        'error': task.get('error', '')
    })


@app.route('/api/animation/render', methods=['POST'])
def render_animation():
    """渲染动画"""
    data = request.json
    manim_code = data.get('code', '').strip()
    
    if not manim_code:
        return jsonify({'success': False, 'error': '请先生成分镜脚本和代码'})
    
    task_id = str(uuid.uuid4())
    tasks[task_id] = {'status': 'rendering', 'type': 'render'}
    
    def do_render():
        result = manim_renderer.render(manim_code)
        tasks[task_id].update({
            'status': 'completed' if result['success'] else 'failed',
            'type': 'render',
            'video_path': result.get('video_path', ''),
            'error': result.get('error', '')
        })
    
    threading.Thread(target=do_render, daemon=True).start()
    return jsonify({'success': True, 'task_id': task_id})


@app.route('/api/game/generate', methods=['POST'])
def generate_game():
    """生成游戏"""
    data = request.json
    knowledge = data.get('knowledge', '').strip()
    grade = data.get('grade', '初中一年级')
    game_type = data.get('game_type', '选择题')
    count = int(data.get('count', 5))
    difficulty = data.get('difficulty', '中等')
    
    if not knowledge:
        return jsonify({'success': False, 'error': '请输入知识点'})
    
    task_id = str(uuid.uuid4())
    tasks[task_id] = {'status': 'generating', 'type': 'game'}
    
    def do_generate():
        try:
            question_types = [game_type] if game_type != "消消乐" else ["选择题"]
            questions = mini_client.generate_game_questions(
                knowledge, grade, question_types, count, difficulty
            )
            
            if not questions:
                tasks[task_id] = {'status': 'failed', 'type': 'game', 'error': '题目生成失败'}
                return
            
            result = h5_game_generator.generate_game(
                game_type, questions,
                title=f"{knowledge} - {game_type}",
                countdown=30
            )
            
            if result['success']:
                tasks[task_id].update({
                    'status': 'completed',
                    'type': 'game',
                    'game_id': result['game_id'],
                    'game_file': result['game_file'],
                    'play_url': result['play_url']
                })
            else:
                tasks[task_id] = {'status': 'failed', 'type': 'game', 'error': '游戏生成失败'}
                
        except Exception as e:
            tasks[task_id] = {'status': 'failed', 'type': 'game', 'error': str(e)}
    
    threading.Thread(target=do_generate, daemon=True).start()
    return jsonify({'success': True, 'task_id': task_id})


@app.route('/api/game/status/<task_id>')
def game_status(task_id):
    """查询游戏生成状态"""
    task = tasks.get(task_id)
    if not task:
        return jsonify({'status': 'not_found'})
    return jsonify({
        'status': task['status'],
        'game_id': task.get('game_id', ''),
        'game_file': task.get('game_file', ''),
        'play_url': task.get('play_url', ''),
        'error': task.get('error', '')
    })


@app.route('/game/<game_id>')
def play_game(game_id):
    """打开游戏"""
    for filename in os.listdir(Config.GAMES_DIR):
        if filename.startswith(f"game_") and filename.endswith(".html"):
            filepath = os.path.join(Config.GAMES_DIR, filename)
            return send_file(filepath, mimetype='text/html')
    return "游戏不存在", 404


if __name__ == '__main__':
    print("=" * 50)
    print("课前AI教学资源生成平台 - Web版本")
    print("=" * 50)
    print(f"请访问: http://0.0.0.0:8080")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    app.run(host='0.0.0.0', port=8080, debug=False, threaded=True)
