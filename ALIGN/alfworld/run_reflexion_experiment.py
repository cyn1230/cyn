#!/usr/bin/env python3
"""
Reflexion 迭代优化系统实验运行脚本

这个脚本实现了基于 Reflexion 的迭代优化流程：
1. Agent 执行任务 → 失败
2. 记录失败轨迹 trajectory
3. 调用 Reflexion 模块，生成思考链 thought_chain
4. 传入 AnalysisAgent → 提取 misalignment + 环境规则
5. 传入 OptimizationAgent → 生成新的 InferRules 和 WrapStep 接口代码
6. 重新运行 Agent，判断是否成功
7. 若失败，继续循环
"""

import os
import sys
import json
import datetime
import logging
from tqdm import tqdm
import glob
import shutil
import traceback
import random

# 设置环境变量
os.environ["ALFWORLD_DATA"] = "data"
TEMPLATE = os.getenv("TEMPLATE", "vanilla")

# 模型配置
AGENTIC_SYSTEM_DEFAULT_MODEL = os.getenv("AGENTIC_SYSTEM_DEFAULT_MODEL", "deepseek-chat")
ANALYSIS_AGENT_MODEL = os.getenv("ANALYSIS_AGENT_MODEL", "deepseek-chat")
OPTIMIZATION_AGENT_MODEL_CODE = os.getenv("OPTIMIZATION_AGENT_MODEL_CODE", "deepseek-chat")
OPTIMIZATION_AGENT_MODEL_VALID = os.getenv("OPTIMIZATION_AGENT_MODEL_VALID", "deepseek-chat")
REFLEXION_AGENT_MODEL = os.getenv("REFLEXION_AGENT_MODEL", "deepseek-chat")
EXPERIMENT_NAME = os.getenv("EXPERIMENT_NAME", "reflexion_experiment")

# 实验参数
date_time = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
base_dir = f"logs/{EXPERIMENT_NAME}_{date_time}"
_slice = int(os.getenv("slice", 2))
train_task_list = eval(os.getenv("train_task_list", "[0, 1]"))
initial_interface_module_name = os.getenv("INTERFACE_MODULE_NAME", "interface_ini")
interface_module_name = initial_interface_module_name

# 迭代优化参数
max_iterations = int(os.getenv("max_iterations", 8))
success_threshold = float(os.getenv("success_threshold", 0.8))
environment_logics = "No Analysis Currently"
initial_turn = 0

# 处理历史实验
if os.getenv("past") is not None:
    base_dir = os.getenv("past")
    with open(f"{base_dir}/config.json", "r") as f:
        config = json.load(f)
    AGENTIC_SYSTEM_DEFAULT_MODEL = config["AGENTIC_SYSTEM_DEFAULT_MODEL"]
    ANALYSIS_AGENT_MODEL = config["ANALYSIS_AGENT_MODEL"]
    OPTIMIZATION_AGENT_MODEL_CODE = config["OPTIMIZATION_AGENT_MODEL_CODE"]
    OPTIMIZATION_AGENT_MODEL_VALID = config["OPTIMIZATION_AGENT_MODEL_VALID"]
    REFLEXION_AGENT_MODEL = config.get("REFLEXION_AGENT_MODEL", "deepseek-chat")
    EXPERIMENT_NAME = config["EXPERIMENT_NAME"]
    TEMPLATE = config["TEMPLATE"]
    os.environ["TEMPLATE"] = TEMPLATE
    date_time = config["date_time"]
    base_dir = config["base_dir"]
    _slice = config["slice"]
    train_task_list = config["train_task_list"]
    initial_interface_module_name = config["INTERFACE_MODULE_NAME"]
    max_iterations = config.get("max_iterations", 8)
    success_threshold = config.get("success_threshold", 0.8)

    initial_turn = 1
    if not os.path.exists(f"{base_dir}/turn_{initial_turn}/{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{initial_turn}.py"):
        raise Exception(f"Please run the first turn of the experiment first. The file {base_dir}/turn_{initial_turn}/{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{initial_turn}.py does not exist.")
    while True:
        if not os.path.exists(f"{base_dir}/turn_{initial_turn+1}/{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{initial_turn+1}.py"):
            break
        initial_turn += 1
    interface_module_name = f"{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{initial_turn}"
    with open(f"{base_dir}/turn_{initial_turn-1}/environment_logics.txt", "r") as f:
        environment_logics = f.read()
    shutil.move(
        f"{base_dir}/turn_{initial_turn}/{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{initial_turn}.py",
        f"{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{initial_turn}.py"
    )
    # 递归删除文件夹内的所有文件
    def remove_all_files_in_directory(directory):
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isdir(file_path):
                remove_all_files_in_directory(file_path)
                os.rmdir(file_path)
            else:
                os.remove(file_path)
    if not os.path.exists(f"{base_dir}/turn_{initial_turn}/exp_logger.log"):
        remove_all_files_in_directory(f"{base_dir}/turn_{initial_turn}")

# 创建实验目录
os.makedirs(base_dir, exist_ok=True)

# 确保初始接口文件存在并复制到 turn_0 目录
if not os.path.exists(f"{initial_interface_module_name}.py"):
    raise FileNotFoundError(f"Initial interface file {initial_interface_module_name}.py not found!")

# 创建 turn_0 目录并复制初始接口文件
turn_0_dir = f"{base_dir}/turn_0"
os.makedirs(turn_0_dir, exist_ok=True)
initial_interface_file = f"{turn_0_dir}/{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_0.py"
shutil.copy(f"{initial_interface_module_name}.py", initial_interface_file)
print(f"Initial interface copied to: {initial_interface_file}")

# 保存配置
with open(f"{base_dir}/config.json", "w") as f:
    json.dump({
        "AGENTIC_SYSTEM_DEFAULT_MODEL": AGENTIC_SYSTEM_DEFAULT_MODEL,
        "ANALYSIS_AGENT_MODEL": ANALYSIS_AGENT_MODEL,
        "OPTIMIZATION_AGENT_MODEL_CODE": OPTIMIZATION_AGENT_MODEL_CODE,
        "OPTIMIZATION_AGENT_MODEL_VALID": OPTIMIZATION_AGENT_MODEL_VALID,
        "REFLEXION_AGENT_MODEL": REFLEXION_AGENT_MODEL,
        "EXPERIMENT_NAME": EXPERIMENT_NAME,
        "date_time": date_time,
        "base_dir": base_dir,
        "slice": _slice,
        "train_task_list": train_task_list,
        "INTERFACE_MODULE_NAME": initial_interface_module_name,
        "TEMPLATE": TEMPLATE,
        "max_iterations": max_iterations,
        "success_threshold": success_threshold,
    }, f, indent=2)

# 导入实验模块
if TEMPLATE=="vanilla":
    from experiment_vanilla import run_experiment_parallel
elif TEMPLATE=="react":
    from experiment_react import run_experiment_parallel
elif TEMPLATE=="sc":
    from experiment_sc import run_experiment_parallel
elif TEMPLATE=="refine":
    from experiment_refine import run_experiment_parallel
elif TEMPLATE=="planning":
    from experiment_planning import run_experiment_parallel
else:
    raise Exception(f"Unknown template: {TEMPLATE}")

# 设置日志
exp_logger = logging.getLogger(f"{EXPERIMENT_NAME}_{date_time}_experiment")
exp_logger.setLevel(logging.INFO)
exp_logger.propagate = False

agent_logger = logging.getLogger(f"{EXPERIMENT_NAME}_{date_time}_agent")
agent_logger.setLevel(logging.INFO)
agent_logger.propagate = False

# 导入 Agent 模块
from analysis_agent import AnalysisAgent
from optimization_agent import OptimizationAgent
from reflexion_agent import ReflexionAgent

analysis_agent = AnalysisAgent()
optimization_agent = OptimizationAgent()
reflexion_agent = ReflexionAgent()

# 复制黄金动作观察数据
if not os.path.exists(f"{base_dir}/golden_action_obs.json"):
    with open("/home/s24cyn/workspace/ALIGN/alfworld/golden_action_obs.json", "r", encoding="utf-8") as f:
        golden_action_obs = json.load(f)
    with open(f"{base_dir}/golden_action_obs.json", "w", encoding="utf-8") as f:
        json.dump(golden_action_obs, f, indent=2)

def run_reflexion_iteration():
    """运行 Reflexion 迭代优化流程"""
    global interface_module_name, environment_logics
    
    try:
        for turn in tqdm(range(initial_turn, initial_turn + max_iterations)):
            os.makedirs(f"{base_dir}/turn_{turn}", exist_ok=True)
            exp_logger_file = f"{base_dir}/turn_{turn}/exp_logger.log"
            
            # 设置当前轮次的接口文件名和模块名
            if turn == 0:
                # 第一轮使用初始接口文件
                current_interface_file = f"{initial_interface_module_name}.py"
                interface_module_name = initial_interface_module_name
            else:
                # 其他轮次使用生成的接口文件
                current_interface_file = f"{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{turn}.py"
                interface_module_name = f"{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{turn}"

            # 设置日志
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            agent_logger_file = f"{base_dir}/turn_{turn}/agent_logger.log"
            for handler in agent_logger.handlers[:]:
                agent_logger.removeHandler(handler)
            file_handler = logging.FileHandler(agent_logger_file)
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(formatter)
            agent_logger.addHandler(file_handler)

            # 步骤 1: Agent 执行任务并记录轨迹
            agent_logger.info(f"[ReflexionExperiment] Starting iteration {turn}")
            if not os.path.exists(exp_logger_file):
                results = run_experiment_parallel(
                    split="train",
                    interface_module_name=interface_module_name,
                    logger_base_dir=f"{base_dir}/turn_{turn}",
                    _slice=_slice,
                    random_choice=True,
                    task_type_list=train_task_list,
                    base_dir=base_dir,
                )
                # 合并日志文件
                task_log_files = sorted(glob.glob(os.path.join(f"{base_dir}/turn_{turn}", "task_*.log")))
                with open(exp_logger_file, 'a', encoding='utf-8') as out_f:
                    for task_file in task_log_files:
                        with open(task_file, 'r', encoding='utf-8') as in_f:
                            for line in in_f:
                                out_f.write(line)
                        out_f.write("\n")
            
            # 步骤 2: 分析实验结果
            with open(f"{base_dir}/golden_action_obs.json", "r", encoding="utf-8") as f:
                gold_action_obs = json.load(f)
            
            # 读取当前轮次的环境规则
            with open(current_interface_file, "r") as f:
                cur_env_rule = f.read()
            
            with open(exp_logger_file, "r") as f:
                all_logging = f.readlines()
            
            # 解析日志，提取失败轨迹
            env_logging = []
            nothing_happens_num = []
            slice_len = -1
            for line in all_logging:
                if line.strip() == "":
                    continue
                if "INFO - ==========" in line:
                    if slice_len != -1 and len(env_logging) > 0:
                        env_logging[-1]["logging"] = env_logging[-1]["logging"][:slice_len].strip()
                    env_logging.append({"score": 0, "logging": ""})
                    task_id = line.split("Task ID: ")[1].split(" ========")[0].strip()
                    env_logging[-1]["task_id"] = task_id
                    if task_id in gold_action_obs:
                        env_logging[-1]["gold_action_obs_sequence"] = gold_action_obs[task_id]
                    else:
                        # 如果任务ID不存在，使用默认的空序列
                        env_logging[-1]["gold_action_obs_sequence"] = ["We can't give you the gold action sequence for this task."]
                    nothing_happens_num = []
                    slice_len = -1
                elif "INFO - Reward:" in line:
                    env_logging[-1]["score"] = int(eval(line.split("Reward: ")[1].strip()))
                elif "INFO - Observation:" in line:
                    if line.split("Observation: ")[1].strip() == "Nothing happens.":
                        nothing_happens_num.append(1)
                    else:
                        nothing_happens_num.append(0)
                    if len(nothing_happens_num) > 6:
                        nothing_happens_num = nothing_happens_num[-6:]
                env_logging[-1]["logging"] += line
                if len(nothing_happens_num) == 6 and sum(nothing_happens_num) > 4 and "INFO - Done:" in line and slice_len == -1:
                    slice_len = len(env_logging[-1]["logging"])
            
            # 计算成功率
            total_tasks = len(env_logging)
            successful_tasks = sum(1 for log in env_logging if log["score"] == 1)
            success_rate = successful_tasks / total_tasks if total_tasks > 0 else 0
            
            agent_logger.info(f"[ReflexionExperiment] Iteration {turn} - Success rate: {success_rate:.2f} ({successful_tasks}/{total_tasks})")
            
            # 检查是否达到成功阈值
            if success_rate >= success_threshold:
                agent_logger.info(f"[ReflexionExperiment] Success threshold reached! Stopping optimization.")
                break
            
            # 随机打乱失败轨迹
            random.shuffle(env_logging)

            # 步骤 3: 使用 Reflexion + AnalysisAgent 分析失败原因
            last_environment_logics = environment_logics
            cur_new_environment_logics = ""
            if not os.path.exists(f"{base_dir}/turn_{turn}/environment_logics.txt"):
                new_environment_logics = analysis_agent.analyze_logging(
                    cur_env_rule=cur_env_rule,
                    env_logging=env_logging,
                    model=ANALYSIS_AGENT_MODEL,
                    agent_logger=agent_logger,
                    environment_logics=environment_logics
                )
                
                if new_environment_logics is None:
                    agent_logger.warning(f"[ReflexionExperiment] No new environment logics found in iteration {turn}")
                    continue
                    
                new_environment_logics_count = len(new_environment_logics.split("### Analysis Result")) - 1
                if environment_logics == "No Analysis Currently":
                    environment_logics = new_environment_logics
                    cur_new_environment_logics = new_environment_logics
                else:
                    cur_num = len(environment_logics.split("### Analysis Result")) - 1
                    new_environment_logics = new_environment_logics.strip().split("\n")
                    for line in new_environment_logics:
                        if line.strip() == "": continue
                        if line.startswith("### Analysis Result"):
                            cur_num += 1
                            line = f"### Analysis Result {cur_num}:"
                            environment_logics += "\n\n" + line
                            cur_new_environment_logics += "\n\n" + line
                        else:
                            environment_logics += "\n" + line.strip()
                            cur_new_environment_logics += "\n" + line.strip()
                cur_new_environment_logics = cur_new_environment_logics.strip()
                
                with open(f"{base_dir}/turn_{turn}/environment_logics.txt", "w") as f:
                    f.write(environment_logics)
            else:
                with open(f"{base_dir}/turn_{turn}/environment_logics.txt", "r") as f:
                    environment_logics = f.read()
            
            # 步骤 4: 使用 OptimizationAgent 生成新的接口代码
            agent_logger.info(f"[ReflexionExperiment] Optimizing environment rules...")
            cur_env_rule = optimization_agent.optimize_patch(
                cur_env_rule=cur_env_rule,
                model_code=OPTIMIZATION_AGENT_MODEL_CODE,
                model_valid=OPTIMIZATION_AGENT_MODEL_VALID,
                agent_logger=agent_logger,
                last_environment_logics=last_environment_logics,
                new_environment_logics=cur_new_environment_logics,
            )

            # 保存新的接口代码
            new_interface_file = f"{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{turn+1}.py"
            with open(new_interface_file, "w") as f:
                f.write(cur_env_rule)
            interface_module_name = f"{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{turn+1}"
            
            agent_logger.info(f"[ReflexionExperiment] Iteration {turn} completed. New interface saved: {new_interface_file}")
            
    except Exception as e:
        print(f"Error in Reflexion experiment: {e}")
        exc_type, exc_value, exc_traceback = sys.exc_info()
        error_details = ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))
        print(error_details)
    finally:
        # 清理文件 - 将每一轮的接口文件移动到对应的 turn_X 目录
        for turn in range(initial_turn, initial_turn + max_iterations + 1):
            system_file = f"{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{turn}.py"
            if os.path.exists(system_file):
                turn_dir = f"{base_dir}/turn_{turn}"
                if not os.path.exists(turn_dir):
                    os.makedirs(turn_dir, exist_ok=True)
                target_path = f"{turn_dir}/{initial_interface_module_name}_{EXPERIMENT_NAME}_{date_time}_turn_{turn}.py"
                shutil.move(system_file, target_path)
                print(f"Moved {system_file} to {target_path}")
        
        # 保存黄金动作观察数据
        with open(f"golden_action_obs.json", "r", encoding="utf-8") as f:
            golden_action_obs = json.load(f)
        with open(f"golden_action_obs.json", "w", encoding="utf-8") as f:
            json.dump(golden_action_obs, f, indent=2)

if __name__ == "__main__":
    print(f"Starting Reflexion experiment: {EXPERIMENT_NAME}")
    print(f"Base directory: {base_dir}")
    print(f"Max iterations: {max_iterations}")
    print(f"Success threshold: {success_threshold}")
    print(f"Template: {TEMPLATE}")
    
    run_reflexion_iteration()
    
    print("Reflexion experiment completed!") 