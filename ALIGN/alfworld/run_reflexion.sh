#!/bin/bash

# Reflexion 迭代优化系统启动脚本

# 设置默认环境变量
export ALFWORLD_DATA="alfworld/data"
export TEMPLATE="vanilla"

# 模型配置
export AGENTIC_SYSTEM_DEFAULT_MODEL=${AGENTIC_SYSTEM_DEFAULT_MODEL:-"deepseek-chat"}
export ANALYSIS_AGENT_MODEL=${ANALYSIS_AGENT_MODEL:-"deepseek-chat"}
export OPTIMIZATION_AGENT_MODEL_CODE=${OPTIMIZATION_AGENT_MODEL_CODE:-"deepseek-chat"}
export OPTIMIZATION_AGENT_MODEL_VALID=${OPTIMIZATION_AGENT_MODEL_VALID:-"deepseek-chat"}
export REFLEXION_AGENT_MODEL=${REFLEXION_AGENT_MODEL:-"deepseek-chat"}

# 实验参数
export EXPERIMENT_NAME=${EXPERIMENT_NAME:-"reflexion_experiment"}
export slice=${slice:-2}
export train_task_list=${train_task_list:-"[0, 1]"}
export INTERFACE_MODULE_NAME=${INTERFACE_MODULE_NAME:-"interface_ini"}

# 迭代优化参数
export max_iterations=${max_iterations:-8}
export success_threshold=${success_threshold:-0.8}

# 检查参数
echo "Reflexion 迭代优化系统启动配置："
echo "=================================="
echo "实验名称: $EXPERIMENT_NAME"
echo "模板: $TEMPLATE"
echo "任务数量: $slice"
echo "任务类型: $train_task_list"
echo "最大迭代次数: $max_iterations"
echo "成功阈值: $success_threshold"
echo "初始接口: $INTERFACE_MODULE_NAME"
echo ""
echo "模型配置:"
echo "- 主模型: $AGENTIC_SYSTEM_DEFAULT_MODEL"
echo "- 分析模型: $ANALYSIS_AGENT_MODEL"
echo "- 代码生成模型: $OPTIMIZATION_AGENT_MODEL_CODE"
echo "- 代码验证模型: $OPTIMIZATION_AGENT_MODEL_VALID"
echo "- Reflexion模型: $REFLEXION_AGENT_MODEL"
echo ""

# 检查是否继续历史实验
if [ ! -z "$past" ]; then
    echo "继续历史实验: $past"
    export past="$past"
fi

# 检查必要文件
if [ ! -f "alfworld/interface_ini.py" ]; then
    echo "错误: 找不到 alfworld/interface_ini.py 文件"
    exit 1
fi

if [ ! -f "alfworld/run_reflexion_experiment.py" ]; then
    echo "错误: 找不到 alfworld/run_reflexion_experiment.py 文件"
    exit 1
fi

# 运行实验
echo "开始运行 Reflexion 迭代优化实验..."
echo "=================================="

cd alfworld
python run_reflexion_experiment.py

echo ""
echo "实验完成！"
echo "结果保存在: alfworld/logs/${EXPERIMENT_NAME}_*" 