from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv

app = Flask(__name__)

# 加载环境变量
load_dotenv()

# 获取阿里云百炼 API Key
API_KEY = os.getenv('ALIYUN_BAILIAN_API_KEY', '')

if not API_KEY:
    print("警告：未设置 ALIYUN_BAILIAN_API_KEY 环境变量，请设置后使用")

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')

@app.route('/api/modify_resume', methods=['POST'])
def modify_resume():
    """AI 修改简历接口"""
    try:
        data = request.get_json()
        original_resume = data.get('resume', '')
        job_description = data.get('job_description', '')
        modification_type = data.get('modification_type', 'optimize')
        
        if not original_resume:
            return jsonify({'success': False, 'error': '请输入简历内容'}), 400
        
        # 构建提示词
        prompt = build_prompt(original_resume, job_description, modification_type)
        
        # 调用阿里云百炼 API
        result = call_alibaba_ai_api(prompt)
        
        if result:
            return jsonify({
                'success': True, 
                'modified_resume': result,
                'modification_type': modification_type
            })
        else:
            return jsonify({'success': False, 'error': 'AI 服务调用失败'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def build_prompt(resume, job_description, modification_type):
    """构建 AI 提示词"""
    prompts = {
        'optimize': '''请优化以下简历，使其更加专业、有吸引力：

简历内容：
{resume}

请从以下方面进行优化：
1. 语言表达更加专业、精炼
2. 突出关键成就和技能
3. 使用更强的动词和量化成果
4. 改善整体结构和可读性

请返回优化后的完整简历内容。''',
        
        'match_job': '''请根据以下职位描述，修改简历以更好地匹配该职位：

职位描述：
{job_description}

当前简历：
{resume}

请修改简历，使其：
1. 突出与职位相关的技能和经验
2. 使用职位描述中的关键词
3. 调整经历描述以匹配职位要求
4. 保持简历的专业性和真实性

请返回修改后的完整简历内容。''',
        
        'expand': '''请扩展以下简历内容，使其更加详细和丰富：

简历内容：
{resume}

请：
1. 为每个工作经历添加更多细节
2. 使用 STAR 法则（情境、任务、行动、结果）描述成就
3. 添加量化的成果和数据
4. 保持专业性和真实性

请返回扩展后的完整简历内容。''',
        
        'summarize': '''请精简以下简历，使其更加简洁有力：

简历内容：
{resume}

请：
1. 删除冗余和不重要的内容
2. 精简语言表达，保持信息密度
3. 突出最重要的成就和技能
4. 控制在 1-2 页的篇幅

请返回精简后的完整简历内容。'''
    }
    
    template = prompts.get(modification_type, prompts['optimize'])
    return template.format(resume=resume, job_description=job_description)

def call_alibaba_ai_api(prompt):
    """调用阿里云百炼 API"""
    import requests
    
    if not API_KEY:
        # 如果没有 API Key，返回模拟结果
        return "请设置 ALIYUN_BAILIAN_API_KEY 环境变量以使用真实的 AI 服务。\n\n这是一个模拟的简历优化结果，请配置 API Key 后使用真实服务。"
    
    url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        "model": "qwen-turbo",
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        },
        "parameters": {
            "result_format": "text"
        }
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        # 阿里云百炼 API 返回格式：output.text
        if result.get('output', {}).get('text'):
            return result['output']['text']
        else:
            print(f"API 返回结果: {result}")
            return "AI 服务返回格式异常"
            
    except requests.exceptions.RequestException as e:
        print(f"API 调用失败: {e}")
        return f"AI 服务调用失败: {str(e)}"

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({'status': 'ok', 'message': 'AI 简历修改服务运行正常'})

if __name__ == '__main__':
    print("=" * 60)
    print("AI 简历修改服务")
    print("=" * 60)
    print("服务地址: http://localhost:5000")
    print("如需外部访问，请设置: FLASK_ENV=production python app.py")
    print("或使用: python app.py --host=0.0.0.0 --port=5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5001)
