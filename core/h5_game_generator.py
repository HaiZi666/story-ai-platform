"""
AI H5 游戏生成器
"""

import json
import os
from datetime import datetime
from core.config import Config


class H5GameGenerator:
    """H5游戏生成器"""
    
    def __init__(self):
        self.output_dir = Config.GAMES_DIR
        os.makedirs(self.output_dir, exist_ok=True)
    
    def generate_game(self, game_type: str, questions: list, 
                     title: str = "", countdown: int = 30) -> dict:
        """
        生成H5游戏
        
        Args:
            game_type: 游戏类型
            questions: 题目列表
            title: 游戏标题
            countdown: 倒计时秒数
            
        Returns:
            包含游戏文件路径的字典
        """
        if not title:
            title = f"知识问答游戏"
        
        # 生成游戏文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        game_id = f"game_{timestamp}"
        game_file = os.path.join(self.output_dir, f"{game_id}.html")
        
        # 根据游戏类型生成不同的游戏
        if game_type in ["选择题", "判断题"]:
            html_content = self._generate_choice_game(questions, title, countdown, game_id)
        elif game_type == "填空题":
            html_content = self._generate_fill_blank_game(questions, title, countdown, game_id)
        elif game_type == "消消乐":
            html_content = self._generate_elimination_game(questions, title, countdown, game_id)
        elif game_type == "抢答":
            html_content = self._generate_quiz_game(questions, title, countdown, game_id)
        else:
            html_content = self._generate_choice_game(questions, title, countdown, game_id)
        
        with open(game_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        # 生成游戏配置JSON
        config_file = os.path.join(self.output_dir, f"{game_id}.json")
        config = {
            "game_id": game_id,
            "title": title,
            "type": game_type,
            "questions": questions,
            "countdown": countdown,
            "created_at": datetime.now().isoformat()
        }
        
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        return {
            "success": True,
            "game_id": game_id,
            "game_file": game_file,
            "config_file": config_file,
            "play_url": f"file://{game_file}"
        }
    
    def _generate_choice_game(self, questions: list, title: str, 
                               countdown: int, game_id: str) -> str:
        """生成选择题游戏HTML"""
        questions_json = json.dumps(questions, ensure_ascii=False)
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: "Microsoft YaHei", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        .game-container {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            max-width: 700px;
            width: 90%;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #eee;
        }}
        .title {{ font-size: 24px; color: #333; font-weight: bold; }}
        .timer {{ 
            background: #ff6b6b; 
            color: white; 
            padding: 8px 20px; 
            border-radius: 20px;
            font-size: 18px;
            font-weight: bold;
        }}
        .progress {{
            margin-bottom: 20px;
            color: #666;
            font-size: 16px;
        }}
        .question-box {{
            background: #f8f9fa;
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;
        }}
        .question {{
            font-size: 20px;
            color: #333;
            line-height: 1.6;
            margin-bottom: 20px;
        }}
        .options {{
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}
        .option {{
            padding: 15px 20px;
            background: white;
            border: 2px solid #ddd;
            border-radius: 10px;
            cursor: pointer;
            font-size: 18px;
            transition: all 0.3s;
        }}
        .option:hover {{
            border-color: #667eea;
            background: #f0f0ff;
        }}
        .option.correct {{
            border-color: #51cf66;
            background: #d3f9d8;
        }}
        .option.wrong {{
            border-color: #ff6b6b;
            background: #ffe3e3;
        }}
        .option.disabled {{
            pointer-events: none;
        }}
        .result {{
            text-align: center;
            padding: 30px;
        }}
        .score {{
            font-size: 72px;
            color: #667eea;
            font-weight: bold;
        }}
        .score-label {{
            font-size: 24px;
            color: #666;
            margin-top: 10px;
        }}
        .btn {{
            margin-top: 20px;
            padding: 15px 40px;
            font-size: 18px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: background 0.3s;
        }}
        .btn:hover {{ background: #764ba2; }}
    </style>
</head>
<body>
    <div class="game-container">
        <div class="header">
            <div class="title">{title}</div>
            <div class="timer" id="timer">{countdown}</div>
        </div>
        <div class="progress" id="progress">第 1 / {len(questions)} 题</div>
        <div class="question-box">
            <div class="question" id="question"></div>
            <div class="options" id="options"></div>
        </div>
    </div>

    <script>
    const questions = {questions_json};
    let currentQuestion = 0;
    let score = 0;
    let timer = {countdown};
    let timerInterval = null;

    function startTimer() {{
        timer = {countdown};
        updateTimerDisplay();
        timerInterval = setInterval(() => {{
            timer--;
            updateTimerDisplay();
            if (timer <= 0) {{
                nextQuestion();
            }}
        }}, 1000);
    }}

    function updateTimerDisplay() {{
        document.getElementById('timer').textContent = timer;
    }}

    function showQuestion() {{
        const q = questions[currentQuestion];
        document.getElementById('question').textContent = q.question;
        document.getElementById('progress').textContent = `第 ${{currentQuestion + 1}} / ${{questions.length}} 题`;
        
        const optionsDiv = document.getElementById('options');
        optionsDiv.innerHTML = '';
        
        if (q.type === '判断题') {{
            ['正确', '错误'].forEach((opt, i) => {{
                const btn = document.createElement('div');
                btn.className = 'option';
                btn.textContent = opt;
                btn.onclick = () => checkAnswer(i === 0 ? 'true' : 'false', q.answer);
                optionsDiv.appendChild(btn);
            }});
        }} else {{
            q.options.forEach((opt, i) => {{
                const btn = document.createElement('div');
                btn.className = 'option';
                btn.textContent = opt;
                btn.onclick = () => checkAnswer(String.fromCharCode(65 + i), q.answer);
                optionsDiv.appendChild(btn);
            }});
        }}
        
        startTimer();
    }}

    function checkAnswer(selected, correct) {{
        clearInterval(timerInterval);
        
        const options = document.querySelectorAll('.option');
        options.forEach(opt => opt.classList.add('disabled'));
        
        const correctIndex = q.type === '判断题' 
            ? (correct === 'true' ? 0 : 1)
            : correct.charCodeAt(0) - 65;
        
        if (selected == correct) {{
            options[correctIndex].classList.add('correct');
            score++;
        }} else {{
            options[correctIndex].classList.add('correct');
            const selectedIndex = q.type === '判断题'
                ? (selected === 'true' ? 0 : 1)
                : selected.charCodeAt(0) - 65;
            if (selectedIndex >= 0 && selectedIndex < options.length) {{
                options[selectedIndex].classList.add('wrong');
            }}
        }}
        
        setTimeout(nextQuestion, 1500);
    }}

    function nextQuestion() {{
        clearInterval(timerInterval);
        currentQuestion++;
        
        if (currentQuestion < questions.length) {{
            showQuestion();
        }} else {{
            showResult();
        }}
    }}

    function showResult() {{
        document.getElementById('timer').style.display = 'none';
        document.getElementById('progress').style.display = 'none';
        document.getElementById('question').style.display = 'none';
        document.getElementById('options').innerHTML = `
            <div class="result">
                <div class="score">${{score}} / ${{questions.length}}</div>
                <div class="score-label">恭喜完成！</div>
                <button class="btn" onclick="location.reload()">再玩一次</button>
            </div>
        `;
    }}

    showQuestion();
    </script>
</body>
</html>'''
    
    def _generate_fill_blank_game(self, questions: list, title: str,
                                  countdown: int, game_id: str) -> str:
        """生成填空题游戏HTML"""
        questions_json = json.dumps(questions, ensure_ascii=False)
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: "Microsoft YaHei", Arial, sans-serif;
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        .game-container {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            max-width: 700px;
            width: 90%;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }}
        .title {{ font-size: 24px; color: #333; font-weight: bold; }}
        .timer {{ 
            background: #ff6b6b; 
            color: white; 
            padding: 8px 20px; 
            border-radius: 20px;
            font-size: 18px;
        }}
        .progress {{ margin-bottom: 20px; color: #666; }}
        .question-box {{
            background: #f8f9fa;
            padding: 25px;
            border-radius: 15px;
        }}
        .question {{
            font-size: 20px;
            color: #333;
            line-height: 1.8;
            margin-bottom: 20px;
        }}
        .input-box {{
            display: flex;
            gap: 10px;
            margin-bottom: 15px;
        }}
        .answer-input {{
            flex: 1;
            padding: 12px 15px;
            font-size: 18px;
            border: 2px solid #ddd;
            border-radius: 10px;
            outline: none;
        }}
        .answer-input:focus {{ border-color: #11998e; }}
        .submit-btn {{
            padding: 12px 25px;
            font-size: 18px;
            background: #11998e;
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
        }}
        .result {{
            text-align: center;
            padding: 30px;
        }}
        .score {{ font-size: 72px; color: #11998e; font-weight: bold; }}
        .btn {{
            margin-top: 20px;
            padding: 15px 40px;
            font-size: 18px;
            background: #11998e;
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
        }}
    </style>
</head>
<body>
    <div class="game-container">
        <div class="header">
            <div class="title">{title}</div>
            <div class="timer" id="timer">{countdown}</div>
        </div>
        <div class="progress" id="progress">第 1 / {len(questions)} 题</div>
        <div class="question-box">
            <div class="question" id="question"></div>
            <div class="input-box">
                <input type="text" class="answer-input" id="answerInput" placeholder="请输入答案">
                <button class="submit-btn" onclick="checkAnswer()">提交</button>
            </div>
        </div>
    </div>

    <script>
    const questions = {questions_json};
    let currentQuestion = 0;
    let score = 0;
    let timer = {countdown};
    let timerInterval = null;

    function startTimer() {{
        timer = {countdown};
        updateTimerDisplay();
        timerInterval = setInterval(() => {{
            timer--;
            updateTimerDisplay();
            if (timer <= 0) nextQuestion();
        }}, 1000);
    }}

    function updateTimerDisplay() {{
        document.getElementById('timer').textContent = timer;
    }}

    function showQuestion() {{
        const q = questions[currentQuestion];
        document.getElementById('question').textContent = q.question;
        document.getElementById('progress').textContent = `第 ${{currentQuestion + 1}} / ${{questions.length}} 题`;
        document.getElementById('answerInput').value = '';
        document.getElementById('answerInput').focus();
        startTimer();
    }}

    function checkAnswer() {{
        clearInterval(timerInterval);
        const q = questions[currentQuestion];
        const input = document.getElementById('answerInput').value.trim();
        const correct = q.answer.toString().trim();
        
        if (input === correct) {{
            score++;
            alert('正确！ ✓');
        }} else {{
            alert(`错误！正确答案：${{correct}}`);
        }}
        
        setTimeout(nextQuestion, 1000);
    }}

    function nextQuestion() {{
        currentQuestion++;
        if (currentQuestion < questions.length) {{
            showQuestion();
        }} else {{
            document.getElementById('timer').style.display = 'none';
            document.getElementById('progress').style.display = 'none';
            document.getElementById('question').style.display = 'none';
            document.querySelector('.input-box').innerHTML = `
                <div class="result">
                    <div class="score">${{score}} / ${{questions.length}}</div>
                    <button class="btn" onclick="location.reload()">再玩一次</button>
                </div>
            `;
        }}
    }}

    document.getElementById('answerInput').addEventListener('keypress', (e) => {{
        if (e.key === 'Enter') checkAnswer();
    }});

    showQuestion();
    </script>
</body>
</html>'''
    
    def _generate_elimination_game(self, questions: list, title: str,
                                    countdown: int, game_id: str) -> str:
        """生成消消乐游戏HTML"""
        # 从题目中提取概念构建卡牌对
        cards = []
        for i, q in enumerate(questions[:5]):
            cards.append({{"id": i*2, "text": q.question, "pair": i}})
            cards.append({{"id": i*2+1, "text": q.answer, "pair": i}})
        
        import random
        random.shuffle(cards)
        cards_json = json.dumps(cards, ensure_ascii=False)
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: "Microsoft YaHei", Arial, sans-serif;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        .game-container {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            max-width: 800px;
            width: 95%;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }}
        .title {{ font-size: 24px; color: #333; font-weight: bold; }}
        .score {{ font-size: 20px; color: #f5576c; font-weight: bold; }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 10px;
            margin-top: 20px;
        }}
        .card {{
            aspect-ratio: 1;
            background: #f8f9fa;
            border: 2px solid #ddd;
            border-radius: 10px;
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 12px;
            text-align: center;
            padding: 5px;
            cursor: pointer;
            transition: all 0.3s;
            word-break: break-all;
        }}
        .card:hover {{
            border-color: #f5576c;
            transform: scale(1.05);
        }}
        .card.selected {{
            border-color: #f5576c;
            background: #f5576c;
            color: white;
        }}
        .card.matched {{
            background: #51cf66;
            border-color: #51cf66;
            color: white;
            cursor: default;
        }}
        .card.hidden {{
            visibility: hidden;
        }}
        .btn {{
            margin-top: 20px;
            padding: 12px 30px;
            font-size: 16px;
            background: #f5576c;
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
        }}
    </style>
</head>
<body>
    <div class="game-container">
        <div class="header">
            <div class="title">{title}</div>
            <div class="score">得分: <span id="score">0</span></div>
        </div>
        <div class="grid" id="grid"></div>
        <div style="text-align: center;">
            <button class="btn" onclick="location.reload()">重新开始</button>
        </div>
    </div>

    <script>
    const cards = {cards_json};
    let selected = [];
    let score = 0;
    let matched = 0;

    function createGrid() {{
        const grid = document.getElementById('grid');
        cards.forEach((card, i) => {{
            const div = document.createElement('div');
            div.className = 'card';
            div.textContent = card.text.substring(0, 20);
            div.dataset.index = i;
            div.onclick = () => flipCard(i);
            grid.appendChild(div);
        }});
    }}

    function flipCard(index) {{
        const cardElements = document.querySelectorAll('.card');
        const card = cards[index];
        
        if (cardElements[index].classList.contains('matched') || 
            cardElements[index].classList.contains('selected')) return;
        
        cardElements[index].classList.add('selected');
        selected.push(index);
        
        if (selected.length === 2) {{
            const [first, second] = selected;
            
            if (cards[first].pair === cards[second].pair) {{
                // 配对成功
                setTimeout(() => {{
                    cardElements[first].classList.add('matched');
                    cardElements[second].classList.add('matched');
                    score += 10;
                    matched++;
                    document.getElementById('score').textContent = score;
                    
                    if (matched === cards.length / 2) {{
                        setTimeout(() => alert(`恭喜通关！得分：${{score}}`), 500);
                    }}
                }}, 300);
            }} else {{
                // 配对失败
                setTimeout(() => {{
                    cardElements[first].classList.remove('selected');
                    cardElements[second].classList.remove('selected');
                }}, 800);
            }}
            
            selected = [];
        }}
    }}

    createGrid();
    </script>
</body>
</html>'''
    
    def _generate_quiz_game(self, questions: list, title: str,
                            countdown: int, game_id: str) -> str:
        """生成抢答游戏HTML"""
        questions_json = json.dumps(questions, ensure_ascii=False)
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: "Microsoft YaHei", Arial, sans-serif;
            background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        .game-container {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            max-width: 700px;
            width: 90%;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            text-align: center;
        }}
        .title {{ font-size: 28px; color: #333; font-weight: bold; margin-bottom: 20px; }}
        .timer-box {{
            font-size: 64px;
            color: #fa709a;
            font-weight: bold;
            margin: 30px 0;
        }}
        .question {{
            font-size: 22px;
            color: #333;
            line-height: 1.6;
            margin: 20px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 15px;
        }}
        .options {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-top: 20px;
        }}
        .option {{
            padding: 20px;
            font-size: 18px;
            background: #fee140;
            border: none;
            border-radius: 15px;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .option:hover {{
            transform: scale(1.05);
            box-shadow: 0 5px 20px rgba(0,0,0,0.2);
        }}
        .option.correct {{
            background: #51cf66;
            color: white;
        }}
        .option.wrong {{
            background: #ff6b6b;
            color: white;
        }}
        .result {{
            padding: 40px;
        }}
        .score {{
            font-size: 80px;
            color: #fa709a;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="game-container">
        <div class="title">{title}</div>
        <div class="timer-box" id="countdown">准备开始</div>
        <div class="question" id="question" style="display: none;"></div>
        <div class="options" id="options" style="display: none;"></div>
        <div class="result" id="result" style="display: none;">
            <div class="score" id="finalScore">0</div>
            <p style="font-size: 24px; color: #666;">抢答完成！</p>
        </div>
    </div>

    <script>
    const questions = {questions_json};
    let current = 0;
    let score = 0;
    let canAnswer = false;

    function startRound() {{
        if (current >= questions.length) {{
            showResult();
            return;
        }}
        
        const q = questions[current];
        document.getElementById('countdown').textContent = '3';
        document.getElementById('countdown').style.display = 'block';
        document.getElementById('question').style.display = 'none';
        document.getElementById('options').style.display = 'none';
        
        let count = 3;
        const countInterval = setInterval(() => {{
            count--;
            if (count > 0) {{
                document.getElementById('countdown').textContent = count;
            }} else {{
                clearInterval(countInterval);
                document.getElementById('countdown').textContent = '开始！';
                setTimeout(() => showQuestion(q), 500);
            }}
        }}, 1000);
    }}

    function showQuestion(q) {{
        document.getElementById('countdown').style.display = 'none';
        document.getElementById('question').style.display = 'block';
        document.getElementById('options').style.display = 'grid';
        
        document.getElementById('question').textContent = q.question;
        const optionsDiv = document.getElementById('options');
        optionsDiv.innerHTML = '';
        
        canAnswer = true;
        let timeLeft = {countdown};
        
        const timer = setInterval(() => {{
            timeLeft--;
            if (timeLeft <= 0 || !canAnswer) {{
                clearInterval(timer);
                if (canAnswer) {{
                    canAnswer = false;
                    showAnswer(q, null);
                }}
            }}
        }}, 1000);
        
        if (q.type === '判断题') {{
            ['正确', '错误'].forEach((opt, i) => {{
                const btn = document.createElement('button');
                btn.className = 'option';
                btn.textContent = opt;
                btn.onclick = () => canAnswer && showAnswer(q, i === 0 ? 'true' : 'false');
                optionsDiv.appendChild(btn);
            }});
        }} else {{
            q.options.forEach((opt, i) => {{
                const btn = document.createElement('button');
                btn.className = 'option';
                btn.textContent = opt;
                btn.onclick = () => canAnswer && showAnswer(q, String.fromCharCode(65 + i));
                optionsDiv.appendChild(btn);
            }});
        }}
    }}

    function showAnswer(q, selected) {{
        canAnswer = false;
        const options = document.querySelectorAll('.option');
        
        const correctAnswer = q.type === '判断题'
            ? (q.answer === 'true' ? 'true' : 'false')
            : q.answer;
        
        if (selected === correctAnswer) {{
            score += 20;
            alert('回答正确！+20分');
        }} else {{
            alert(`回答错误！正确答案：${{q.answer}}`);
        }}
        
        current++;
        setTimeout(startRound, 1500);
    }}

    function showResult() {{
        document.getElementById('question').style.display = 'none';
        document.getElementById('options').style.display = 'none';
        document.getElementById('countdown').style.display = 'none';
        document.getElementById('result').style.display = 'block';
        document.getElementById('finalScore').textContent = score;
    }}

    setTimeout(startRound, 1000);
    </script>
</body>
</html>'''


# 全局游戏生成器实例
h5_game_generator = H5GameGenerator()
