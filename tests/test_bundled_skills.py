"""
AIOS v2 内置技能测试

测试所有内置技能是否可以正常导入。
"""

import sys
from pathlib import Path

# 添加 bundled_skills 目录到路径
bundled_skills_path = Path(__file__).parent / "bundled_skills"
sys.path.insert(0, str(bundled_skills_path))

def test_bundled_skills():
    """测试所有内置技能导入"""
    
    results = []
    
    # bash 技能
    print("测试 bash 技能...")
    try:
        from bash.bash import skill, METADATA
        assert callable(skill), "skill 必须是可调用的"
        assert isinstance(METADATA, dict), "METADATA 必须是字典"
        assert "name" in METADATA, "METADATA 必须包含 name"
        results.append(("✅", f"bash (v{METADATA.get('version', 'unknown')})"))
    except Exception as e:
        results.append(("❌", f"bash: {e}"))
    
    # file_system 技能
    print("测试 file_system 技能...")
    try:
        from file_system.file_system import skill, METADATA
        assert callable(skill), "skill 必须是可调用的"
        assert isinstance(METADATA, dict), "METADATA 必须是字典"
        assert "name" in METADATA, "METADATA 必须包含 name"
        results.append(("✅", f"file_system (v{METADATA.get('version', 'unknown')})"))
    except Exception as e:
        results.append(("❌", f"file_system: {e}"))
    
    # web_search 技能
    print("测试 web_search 技能...")
    try:
        from web_search.web_search import skill, METADATA
        assert callable(skill), "skill 必须是可调用的"
        assert isinstance(METADATA, dict), "METADATA 必须是字典"
        assert "name" in METADATA, "METADATA 必须包含 name"
        results.append(("✅", f"web_search (v{METADATA.get('version', 'unknown')})"))
    except Exception as e:
        results.append(("❌", f"web_search: {e}"))
    
    # code_analysis 技能
    print("测试 code_analysis 技能...")
    try:
        from code_analysis.code_analysis import skill, METADATA
        assert callable(skill), "skill 必须是可调用的"
        assert isinstance(METADATA, dict), "METADATA 必须是字典"
        assert "name" in METADATA, "METADATA 必须包含 name"
        results.append(("✅", f"code_analysis (v{METADATA.get('version', 'unknown')})"))
    except Exception as e:
        results.append(("❌", f"code_analysis: {e}"))
    
    # git 技能
    print("测试 git 技能...")
    try:
        from git.git import skill, METADATA
        assert callable(skill), "skill 必须是可调用的"
        assert isinstance(METADATA, dict), "METADATA 必须是字典"
        assert "name" in METADATA, "METADATA 必须包含 name"
        results.append(("✅", f"git (v{METADATA.get('version', 'unknown')})"))
    except Exception as e:
        results.append(("❌", f"git: {e}"))
    
    # 打印结果
    print("\n" + "="*60)
    print("内置技能测试结果")
    print("="*60)
    
    for status, skill_name in results:
        print(f"{status} {skill_name}")
    
    # 统计
    success = sum(1 for s, _ in results if s == "✅")
    total = len(results)
    
    print("="*60)
    print(f"总计: {success}/{total} 技能导入成功")
    print("="*60)
    
    return success == total


if __name__ == "__main__":
    success = test_bundled_skills()
    sys.exit(0 if success else 1)
