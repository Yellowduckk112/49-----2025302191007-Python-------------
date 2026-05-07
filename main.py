#!/usr/bin/env python
"""
启动脚本
"""

import sys
from random import choice

import dashscope
from dashscope import Generation
from flask import Flask, Response, jsonify, request, stream_with_context
from flask_cors import CORS
import os
import json
import requests

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app import create_app
from app.config.settings import settings

app = create_app()
CORS(app)

def call_qwen_stream(messages, api_key, model, temperature, max_tokens, base_url, persona):
    """调用千问流式API"""
    print(messages)
    url = base_url
    dashscope.api_key = api_key
    response = Generation.call(
        model=model,  # 或 'qwen-plus', 'qwen-max'
#       prompt=messages[-1]['content'],
        messages=messages,
        # 可选参数
        seed=124,
        top_p=0.8,
        incremental_output=True,
        result_format='message',  # 返回消息格式
        stream=True,  # 是否流式输出
    )
#    response = requests.post(url, json=payload, headers=headers, stream=True)
    for chunk in response:
        print(chunk)
        if (chunk.status_code == 200):
            data = {
                "text": chunk.output.choices[0].message.content,
                "reason": False
            }
            yield json.dumps(data, ensure_ascii=False)
            choice = chunk.output.choices[0]
            if hasattr(choice, 'finish_reason') and choice.finish_reason == "stop":
                print(f"流结束: {choice.finish_reason}")
                break


@app.route('/stream_generate', methods=['POST'])
def stream_generate():
    try:
        data = request.json

        # 准备消息
        base_url = data['base_url']
        messages = data.get('messages', [])
        new_message = data.get('newMessage', '')
        api_key = data.get('api_key', '')
        model = data.get('model', '')
        provider = data.get('provider', '')
        temperature = data.get('temperature', 0.7)
        max_tokens = data.get('max_tokens', 1000)
        persona = data.get('persona', '')

        b = [{"role": "system", "content": persona}]
        i = 0
        for a in messages:
            #print(a)
            if i % 2 == 0:
                b.append({"content": a["text"], "role": "assistant"})
            else :
                b.append({"content": a["text"], "role": "user"})
            i+=1

        def generate():
            try:
                # 根据provider选择API
                if provider == 'qwen' and api_key:
                    # 调用千问API
                    for chunk in call_qwen_stream(b, api_key, model, temperature, max_tokens,base_url,persona):
                        yield chunk

                else:
                    # 如果没有配置或provider未知，返回模拟数据
                    answer_parts = [
                        "您好！根据您的提问，",
                        f"关于「{new_message}」这个问题，",
                        "\n\n我的回答是：这是一个很好的问题。",
                        "\n在人工智能领域，这涉及到多个方面。",
                        "\n首先，我们需要理解基础概念。",
                        "\n其次，分析实际应用场景。",
                        "\n最后，展望未来发展趋势。",
                        "\n\n希望这个回答对您有帮助！"
                    ]

                    for part in answer_parts:
                        yield json.dumps({"text": part, "reason": False}, ensure_ascii=False)

                # 结束标记
                yield "[DONE]"

            except Exception as e:
                error_msg = f"生成过程出错：{str(e)}"
                #print(e,type(e))
                yield json.dumps({"text": error_msg, "reason": False}, ensure_ascii=False)
                yield "[DONE]"

        def stream():
            for chunk in generate():
                if chunk == "[DONE]":
                    yield f"data: [DONE]\n\n"
                else:
                    yield f"data: {chunk}\n\n"

        return Response(
            stream_with_context(stream()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'X-Accel-Buffering': 'no'
            }
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/list_providers')
def list_providers():
    return jsonify(settings.AI_PROVIDERS)


@app.route('/list_models')
def list_models():
    provider = request.args.get('provider')
    return jsonify(settings.PROVIDER_MODELS[provider])


if __name__ == '__main__':
    app.run(debug=True, host=settings.SERVER_HOST, port=settings.SERVER_PORT)