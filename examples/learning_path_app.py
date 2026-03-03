#!/usr/bin/env python3
"""
学习路径规划器
功能：管理技术学习路径和依赖关系
"""

import requests
from typing import List, Dict
from datetime import datetime

class LearningPathPlanner:
    """学习路径规划器"""
    
    def __init__(self, base_url: str = 'http://localhost:8000'):
        self.base_url = base_url
    
    def add_concept(self, name: str, level: str, description: str = '') -> Dict:
        """添加学习概念"""
        response = requests.post(
            f'{self.base_url}/entities',
            json={
                'name': name,
                'type': 'Concept',
                'attributes': {
                    'level': level,  # beginner, intermediate, advanced
                    'description': description,
                    'added_at': datetime.now().isoformat()
                }
            }
        )
        return response.json()
    
    def add_dependency(self, concept_id: str, prerequisite_id: str) -> Dict:
        """添加学习依赖"""
        response = requests.post(
            f'{self.base_url}/relations',
            json={
                'subject_id': concept_id,
                'object_id': prerequisite_id,
                'relation_type': 'DEPENDS_ON'
            }
        )
        return response.json()
    
    def add_resource(self, concept_id: str, title: str, url: str, resource_type: str) -> Dict:
        """添加学习资源"""
        resource = requests.post(
            f'{self.base_url}/entities',
            json={
                'name': title,
                'type': 'File',
                'attributes': {
                    'url': url,
                    'resource_type': resource_type,  # book, video, course, article
                    'added_at': datetime.now().isoformat()
                }
            }
        ).json()
        
        # 关联到概念
        requests.post(
            f'{self.base_url}/relations',
            json={
                'subject_id': resource['id'],
                'object_id': concept_id,
                'relation_type': 'RELATED_TO'
            }
        )
        
        return resource
    
    def create_learning_path(self, path_name: str, concepts: List[Dict]) -> Dict:
        """创建学习路径"""
        print(f"\n📚 创建学习路径: {path_name}")
        
        # 创建路径实体
        path = requests.post(
            f'{self.base_url}/entities',
            json={
                'name': path_name,
                'type': 'Project',
                'attributes': {
                    'type': 'learning_path',
                    'created_at': datetime.now().isoformat()
                }
            }
        ).json()
        
        # 添加概念并建立依赖
        concept_entities = []
        for i, concept_data in enumerate(concepts):
            print(f"   {i+1}. 添加概念: {concept_data['name']}")
            
            concept = self.add_concept(
                name=concept_data['name'],
                level=concept_data['level'],
                description=concept_data.get('description', '')
            )
            concept_entities.append(concept)
            
            # 关联到学习路径
            requests.post(
                f'{self.base_url}/relations',
                json={
                    'subject_id': concept['id'],
                    'object_id': path['id'],
                    'relation_type': 'PART_OF'
                }
            )
            
            # 建立依赖关系
            if i > 0:
                self.add_dependency(concept['id'], concept_entities[i-1]['id'])
                print(f"      ↳ 依赖: {concept_entities[i-1]['name']}")
        
        print(f"\n   ✅ 学习路径创建完成！")
        return path
    
    def get_learning_paths(self) -> List[Dict]:
        """获取所有学习路径"""
        response = requests.get(f'{self.base_url}/entities')
        entities = response.json()
        
        paths = [
            e for e in entities 
            if e.get('type') == 'Project' 
            and e.get('attributes', {}).get('type') == 'learning_path'
        ]
        
        return paths
    
    def show_learning_path(self, path_name: str):
        """显示学习路径详情"""
        response = requests.get(f'{self.base_url}/entities')
        entities = response.json()
        
        # 查找路径
        paths = [e for e in entities if path_name.lower() in e['name'].lower()]
        if not paths:
            print(f"❌ 未找到学习路径: {path_name}")
            return
        
        path = paths[0]
        print(f"\n📚 学习路径: {path['name']}")
        print(f"   ID: {path['id']}")
        print(f"   创建时间: {path.get('attributes', {}).get('created_at', 'N/A')}")


def demo_web_development_path():
    """演示：Web 开发学习路径"""
    print("="*60)
    print("  🎓 Web 开发学习路径规划")
    print("="*60)
    
    planner = LearningPathPlanner()
    
    # 创建 Web 开发学习路径
    web_path = planner.create_learning_path(
        'Web 全栈开发',
        [
            {
                'name': 'HTML & CSS 基础',
                'level': 'beginner',
                'description': '学习网页结构和样式'
            },
            {
                'name': 'JavaScript 基础',
                'level': 'beginner',
                'description': '学习 JavaScript 编程'
            },
            {
                'name': 'React 框架',
                'level': 'intermediate',
                'description': '学习现代前端框架'
            },
            {
                'name': 'Node.js 后端',
                'level': 'intermediate',
                'description': '学习服务器端开发'
            },
            {
                'name': '数据库设计',
                'level': 'intermediate',
                'description': '学习 SQL 和 NoSQL'
            },
            {
                'name': '全栈项目实战',
                'level': 'advanced',
                'description': '完整项目开发'
            }
        ]
    )
    
    # 添加学习资源
    print("\n📖 添加学习资源:")
    
    # 获取概念
    response = requests.get(f'{planner.base_url}/entities')
    concepts = [e for e in response.json() if e['type'] == 'Concept']
    
    if concepts:
        # 为第一个概念添加资源
        concept = concepts[0]
        print(f"   为 '{concept['name']}' 添加资源:")
        
        planner.add_resource(
            concept['id'],
            'MDN Web Docs',
            'https://developer.mozilla.org',
            'documentation'
        )
        print(f"      ✅ MDN Web Docs")
        
        planner.add_resource(
            concept['id'],
            'HTML & CSS 教程',
            'https://www.w3schools.com',
            'tutorial'
        )
        print(f"      ✅ HTML & CSS 教程")
    
    print("\n" + "="*60)
    print("  ✅ 学习路径创建完成！")
    print("="*60)
    print("\n💡 访问可视化界面查看学习路径:")
    print("   http://localhost:8000/visualization")
    print()


def demo_ai_learning_path():
    """演示：AI 学习路径"""
    print("="*60)
    print("  🤖 AI/机器学习 学习路径规划")
    print("="*60)
    
    planner = LearningPathPlanner()
    
    # 创建 AI 学习路径
    ai_path = planner.create_learning_path(
        'AI 机器学习入门',
        [
            {
                'name': 'Python 编程基础',
                'level': 'beginner',
                'description': 'Python 语法和基础库'
            },
            {
                'name': '数学基础',
                'level': 'beginner',
                'description': '线性代数、概率论、微积分'
            },
            {
                'name': 'NumPy & Pandas',
                'level': 'intermediate',
                'description': '数据处理和分析'
            },
            {
                'name': '机器学习算法',
                'level': 'intermediate',
                'description': '监督学习、非监督学习'
            },
            {
                'name': '深度学习',
                'level': 'advanced',
                'description': '神经网络、CNN、RNN'
            },
            {
                'name': 'AI 项目实战',
                'level': 'advanced',
                'description': '实际项目开发'
            }
        ]
    )
    
    print("\n" + "="*60)
    print("  ✅ AI 学习路径创建完成！")
    print("="*60)
    print()


if __name__ == '__main__':
    import sys
    
    # 检查服务
    try:
        response = requests.get('http://localhost:8000/health', timeout=2)
        if response.status_code != 200:
            print("❌ AIOS 服务未运行!")
            print("请先运行: python start_visualization.py")
            sys.exit(1)
    except Exception as e:
        print(f"❌ 无法连接到 AIOS 服务: {e}")
        print("请先运行: python start_visualization.py")
        sys.exit(1)
    
    # 运行演示
    if len(sys.argv) > 1 and sys.argv[1] == 'ai':
        demo_ai_learning_path()
    else:
        demo_web_development_path()
