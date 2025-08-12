import json
import sys
import os
from call_llm import call_llm
from tqdm import tqdm
import logging

class ReflexionAgent:
    def __init__(self):
        pass
    
    def generate_thought_chain(self, task_logging, gold_action_obs_sequence, model, agent_logger):
        """
        生成思考链来分析 Agent 失败的原因
        
        Args:
            task_logging: str - 任务执行日志
            gold_action_obs_sequence: list - 黄金动作观察序列
            model: str - 使用的模型
            agent_logger: logger - 日志记录器
            
        Returns:
            str - 生成的思考链
        """
        reflexion_prompt = self._get_reflexion_prompt(task_logging, gold_action_obs_sequence)
        
        messages = [
            {
                "role": "user",
                "content": reflexion_prompt
            }
        ]
        
        agent_logger.info(f"[ReflexionAgent] Generating thought chain...")
        response = call_llm(messages, model=model, temperature=0.1, max_tokens=2048)
        agent_logger.info(f"[ReflexionAgent] Response: {response}")
        
        # 提取思考链内容
        if "<thought_chain>" in response and "</thought_chain>" in response:
            thought_chain = response.split("<thought_chain>")[1].split("</thought_chain>")[0].strip()
            return thought_chain
        else:
            agent_logger.warning("[ReflexionAgent] Invalid response format, using raw response")
            return response
    
    def _get_reflexion_prompt(self, task_logging, gold_action_obs_sequence):
        """生成 Reflexion 提示词"""
        return f"""You are an AI analyst tasked with analyzing why an Agent failed to complete a task. Your goal is to generate a detailed thought chain that explains the Agent's reasoning process and identifies potential issues.

# Task Execution Log
```txt
{task_logging}
```

# Gold Action and Observation Sequence
```txt
{chr(10).join(gold_action_obs_sequence)}
```

# Your Analysis Task

Analyze the Agent's execution trajectory and compare it with the gold sequence to understand:

1. **Agent's Reasoning Process**: What was the Agent thinking at each step?
2. **Decision Points**: Where did the Agent make key decisions?
3. **Failure Analysis**: Why did the Agent fail to complete the task?
4. **Misalignment Detection**: Are there any misalignments between the Agent's understanding and the environment's rules?
5. **Improvement Suggestions**: What could be improved in the environment or Agent's reasoning?

# Output Format

Provide your analysis in the following format:

<thought_chain>
## Agent's Reasoning Analysis

### Step-by-Step Thought Process
[Analyze each action the Agent took and explain its reasoning]

### Key Decision Points
[Identify critical moments where the Agent made important decisions]

### Failure Root Cause Analysis
[Explain why the Agent failed, considering both Agent-side and Environment-side factors]

### Potential Misalignments
[Identify any mismatches between Agent's understanding and environment rules]

### Environment Feedback Analysis
[Analyze whether the environment provided sufficient feedback for the Agent to understand its mistakes]

### Improvement Recommendations
[Suggest specific improvements for the environment or Agent's reasoning process]
</thought_chain>

Focus on providing a comprehensive analysis that will help identify the root causes of the Agent's failure and guide improvements to the environment or Agent's reasoning capabilities.
"""

def get_reflexion_prompt_template():
    """返回 Reflexion 提示词模板"""
    return """You are an AI analyst tasked with analyzing why an Agent failed to complete a task. Your goal is to generate a detailed thought chain that explains the Agent's reasoning process and identifies potential issues.

# Task Execution Log
```txt
{{ task_logging }}
```

# Gold Action and Observation Sequence
```txt
{{ gold_action_obs_sequence }}
```

# Your Analysis Task

Analyze the Agent's execution trajectory and compare it with the gold sequence to understand:

1. **Agent's Reasoning Process**: What was the Agent thinking at each step?
2. **Decision Points**: Where did the Agent make key decisions?
3. **Failure Analysis**: Why did the Agent fail to complete the task?
4. **Misalignment Detection**: Are there any misalignments between the Agent's understanding and the environment's rules?
5. **Improvement Suggestions**: What could be improved in the environment or Agent's reasoning?

# Output Format

Provide your analysis in the following format:

<thought_chain>
## Agent's Reasoning Analysis

### Step-by-Step Thought Process
[Analyze each action the Agent took and explain its reasoning]

### Key Decision Points
[Identify critical moments where the Agent made important decisions]

### Failure Root Cause Analysis
[Explain why the Agent failed, considering both Agent-side and Environment-side factors]

### Potential Misalignments
[Identify any mismatches between Agent's understanding and environment rules]

### Environment Feedback Analysis
[Analyze whether the environment provided sufficient feedback for the Agent to understand its mistakes]

### Improvement Recommendations
[Suggest specific improvements for the environment or Agent's reasoning process]
</thought_chain>

Focus on providing a comprehensive analysis that will help identify the root causes of the Agent's failure and guide improvements to the environment or Agent's reasoning capabilities.
""" 