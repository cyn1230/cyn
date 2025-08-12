import sys
import traceback
import time
import openai
import os
import random
import datetime
VLLM_CONFIG = []

# 配置 DeepSeek（你可以设置成环境变量）
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "your-deepseek-key")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
LLM_CONFIG = eval(os.getenv("VLLM_CONFIG", "[('127.0.0.1', 8000), ('127.0.0.1', 8001)]"))
# DeepSeek 使用的是 OpenAI 接口风格
deepseek_client = openai.OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL,
    max_retries=1,
    timeout=200
)

# 支持的 DeepSeek 模型
deepseek_models = ["deepseek-chat", "deepseek-coder"]

def call_llm(
    messages,
    model="deepseek-chat",
    temperature=0.7,
    max_tokens=2048,
    max_retries=5,
    stop=None,
    llm_port_idx=None
):
    if model in deepseek_models:
        client = deepseek_client
    else:
        raise ValueError(f"Unsupported model: {model}")
    
    while True:
        try:
            print(f"{datetime.datetime.now()} Calling DeepSeek model {model}...")

            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stop=stop
            )

            content = response.choices[0].message.content
            print(f"{datetime.datetime.now()} LLM call completed.")
            return content

        except Exception as e:
            print(f"Error calling DeepSeek: {e}")
            traceback.print_exc()
            time.sleep(5)
            max_retries -= 1
            if max_retries <= 0:
                raise RuntimeError("LLM call failed after max retries.")
