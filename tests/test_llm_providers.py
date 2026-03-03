"""
AIOS v2 LLM 提供商测试

测试 LLM 工厂是否能正确列出所有提供商。
"""

import sys
from pathlib import Path

# 添加 src 目录到路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def test_llm_providers():
    """测试 LLM 提供商"""
    
    print("测试 LLM 提供商...")
    
    try:
        from aios.llm import LLMFactory
        
        # 获取提供商列表
        providers = LLMFactory.list_providers()
        
        print("\n" + "="*60)
        print("LLM 提供商列表")
        print("="*60)
        
        for provider in providers:
            print(f"✅ {provider}")
        
        print("="*60)
        print(f"总计: {len(providers)} 个提供商")
        print("="*60)
        
        # 验证预期的提供商
        expected = ['openai', 'anthropic', 'zhipu', 'deepseek', 'qwen']
        
        if set(providers) == set(expected):
            print("\n✅ 所有预期的提供商都已注册")
            return True
        else:
            missing = set(expected) - set(providers)
            extra = set(providers) - set(expected)
            
            if missing:
                print(f"\n❌ 缺少提供商: {missing}")
            if extra:
                print(f"\n⚠️ 额外提供商: {extra}")
            
            return False
            
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_llm_providers()
    sys.exit(0 if success else 1)
