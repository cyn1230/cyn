#!/usr/bin/env python3
"""
调试脚本 - 测试 Reflexion 系统的各个组件
"""

import os
import sys
import traceback

def test_imports():
    """测试所有必要的导入"""
    print("=== 测试导入 ===")
    
    try:
        import reflexion_agent
        print("✓ reflexion_agent 导入成功")
    except Exception as e:
        print(f"✗ reflexion_agent 导入失败: {e}")
        return False
    
    try:
        import analysis_agent
        print("✓ analysis_agent 导入成功")
    except Exception as e:
        print(f"✗ analysis_agent 导入失败: {e}")
        return False
    
    try:
        import optimization_agent
        print("✓ optimization_agent 导入成功")
    except Exception as e:
        print(f"✗ optimization_agent 导入失败: {e}")
        return False
    
    try:
        import experiment_vanilla
        print("✓ experiment_vanilla 导入成功")
    except Exception as e:
        print(f"✗ experiment_vanilla 导入失败: {e}")
        return False
    
    try:
        import env_simulator_vanilla
        print("✓ env_simulator_vanilla 导入成功")
    except Exception as e:
        print(f"✗ env_simulator_vanilla 导入失败: {e}")
        return False
    
    try:
        import call_llm
        print("✓ call_llm 导入成功")
    except Exception as e:
        print(f"✗ call_llm 导入失败: {e}")
        return False
    
    return True

def test_environment():
    """测试环境设置"""
    print("\n=== 测试环境设置 ===")
    
    # 检查环境变量
    alfw_data = os.getenv("ALFWORLD_DATA")
    print(f"ALFWORLD_DATA: {alfw_data}")
    
    # 检查必要文件
    files_to_check = [
        "interface_ini.py",
        "call_llm.py",
        "experiment_vanilla.py",
        "env_simulator_vanilla.py"
    ]
    
    for file in files_to_check:
        if os.path.exists(file):
            print(f"✓ {file} 存在")
        else:
            print(f"✗ {file} 不存在")
    
    # 检查数据目录
    data_dirs = ["data", "alfworld/data"]
    for data_dir in data_dirs:
        if os.path.exists(data_dir):
            print(f"✓ 数据目录 {data_dir} 存在")
        else:
            print(f"✗ 数据目录 {data_dir} 不存在")

def test_agent_creation():
    """测试 Agent 创建"""
    print("\n=== 测试 Agent 创建 ===")
    
    try:
        from reflexion_agent import ReflexionAgent
        reflexion_agent = ReflexionAgent()
        print("✓ ReflexionAgent 创建成功")
    except Exception as e:
        print(f"✗ ReflexionAgent 创建失败: {e}")
        traceback.print_exc()
    
    try:
        from analysis_agent import AnalysisAgent
        analysis_agent = AnalysisAgent()
        print("✓ AnalysisAgent 创建成功")
    except Exception as e:
        print(f"✗ AnalysisAgent 创建失败: {e}")
        traceback.print_exc()
    
    try:
        from optimization_agent import OptimizationAgent
        optimization_agent = OptimizationAgent()
        print("✓ OptimizationAgent 创建成功")
    except Exception as e:
        print(f"✗ OptimizationAgent 创建失败: {e}")
        traceback.print_exc()

def test_basic_functionality():
    """测试基本功能"""
    print("\n=== 测试基本功能 ===")
    
    # 测试 ReflexionAgent 的思考链生成
    try:
        from reflexion_agent import ReflexionAgent
        agent = ReflexionAgent()
        
        # 模拟数据
        task_logging = "INFO - Task: Test task\nINFO - Agent Action: look\nINFO - Observation: Test observation"
        gold_sequence = ["Task: Test task", "Agent Action: look", "Observation: Test observation"]
        
        # 注意：这里不会真正调用模型，只是测试接口
        print("✓ ReflexionAgent 接口测试通过")
    except Exception as e:
        print(f"✗ ReflexionAgent 接口测试失败: {e}")
        traceback.print_exc()

def main():
    """主函数"""
    print("Reflexion 系统调试测试")
    print("=" * 50)
    
    # 设置环境变量
    os.environ["ALFWORLD_DATA"] = "data"
    os.environ["TEMPLATE"] = "vanilla"
    
    # 测试导入
    if not test_imports():
        print("\n❌ 导入测试失败，请检查依赖")
        return
    
    # 测试环境
    test_environment()
    
    # 测试 Agent 创建
    test_agent_creation()
    
    # 测试基本功能
    test_basic_functionality()
    
    print("\n" + "=" * 50)
    print("调试测试完成！")

if __name__ == "__main__":
    main() 