#!/usr/bin/env python3
"""
我的第一个 AIOS 应用
功能：项目任务管理系统
"""

import requests
from datetime import datetime
from typing import List, Dict, Optional

class AIOSClient:
    """AIOS 知识图谱客户端"""
    
    def __init__(self, base_url: str = 'http://localhost:8000'):
        self.base_url = base_url
    
    def add_entity(self, name: str, entity_type: str, attributes: Dict = None) -> Dict:
        """添加实体"""
        response = requests.post(
            f'{self.base_url}/entities',
            json={
                'name': name,
                'type': entity_type,
                'attributes': attributes or {}
            }
        )
        response.raise_for_status()
        return response.json()
    
    def add_relation(self, subject_id: str, object_id: str, relation_type: str) -> Dict:
        """添加关系"""
        response = requests.post(
            f'{self.base_url}/relations',
            json={
                'subject_id': subject_id,
                'object_id': object_id,
                'relation_type': relation_type
            }
        )
        response.raise_for_status()
        return response.json()
    
    def get_entities(self, entity_type: str = None) -> List[Dict]:
        """获取实体列表"""
        params = {'type': entity_type} if entity_type else {}
        response = requests.get(f'{self.base_url}/entities', params=params)
        response.raise_for_status()
        return response.json()
    
    def search_entities(self, keyword: str) -> List[Dict]:
        """搜索实体"""
        entities = self.get_entities()
        return [e for e in entities if keyword.lower() in e['name'].lower()]
    
    def delete_entity(self, entity_id: str) -> bool:
        """删除实体"""
        response = requests.delete(f'{self.base_url}/entities/{entity_id}')
        return response.status_code == 200


class ProjectManager:
    """项目管理器"""
    
    def __init__(self, client: AIOSClient):
        self.client = client
    
    def create_project(self, name: str, description: str, deadline: str) -> Dict:
        """创建项目"""
        print(f"\n📁 创建项目: {name}")
        
        project = self.client.add_entity(
            name=name,
            entity_type='Project',
            attributes={
                'description': description,
                'deadline': deadline,
                'status': 'planning',
                'created_at': datetime.now().isoformat()
            }
        )
        
        print(f"   ✅ 项目 ID: {project['id']}")
        return project
    
    def add_team_member(self, project_id: str, name: str, role: str) -> Dict:
        """添加团队成员"""
        print(f"\n👤 添加成员: {name} ({role})")
        
        # 创建人员实体
        member = self.client.add_entity(
            name=name,
            entity_type='Person',
            attributes={
                'role': role,
                'joined_at': datetime.now().isoformat()
            }
        )
        
        # 建立工作关系
        self.client.add_relation(
            subject_id=member['id'],
            object_id=project_id,
            relation_type='WORKS_ON'
        )
        
        print(f"   ✅ 成员 ID: {member['id']}")
        return member
    
    def add_task(self, project_id: str, title: str, assignee_id: str, priority: str) -> Dict:
        """添加任务"""
        print(f"\n📋 创建任务: {title}")
        
        # 创建任务实体
        task = self.client.add_entity(
            name=title,
            entity_type='Task',
            attributes={
                'priority': priority,
                'status': 'todo',
                'created_at': datetime.now().isoformat()
            }
        )
        
        # 任务属于项目
        self.client.add_relation(
            subject_id=task['id'],
            object_id=project_id,
            relation_type='PART_OF'
        )
        
        # 分配给成员
        self.client.add_relation(
            subject_id=assignee_id,
            object_id=task['id'],
            relation_type='WORKS_ON'
        )
        
        print(f"   ✅ 任务 ID: {task['id']}")
        return task
    
    def add_technology(self, project_id: str, tech_name: str, version: str = None) -> Dict:
        """添加技术栈"""
        print(f"\n🔧 添加技术: {tech_name}")
        
        # 创建技术实体
        tech = self.client.add_entity(
            name=tech_name,
            entity_type='Technology',
            attributes={
                'version': version or 'latest',
                'added_at': datetime.now().isoformat()
            }
        )
        
        # 项目使用该技术
        self.client.add_relation(
            subject_id=project_id,
            object_id=tech['id'],
            relation_type='USES'
        )
        
        print(f"   ✅ 技术 ID: {tech['id']}")
        return tech
    
    def list_projects(self) -> List[Dict]:
        """列出所有项目"""
        projects = self.client.get_entities('Project')
        
        print(f"\n📊 项目列表 (共 {len(projects)} 个):")
        for i, project in enumerate(projects, 1):
            attrs = project.get('attributes', {})
            status = attrs.get('status', 'unknown')
            deadline = attrs.get('deadline', 'N/A')
            print(f"   {i}. {project['name']}")
            print(f"      状态: {status}, 截止: {deadline}")
        
        return projects
    
    def show_project_details(self, project_name: str):
        """显示项目详情"""
        projects = self.client.search_entities(project_name)
        
        if not projects:
            print(f"❌ 未找到项目: {project_name}")
            return
        
        project = projects[0]
        print(f"\n📁 项目详情: {project['name']}")
        print(f"   ID: {project['id']}")
        
        attrs = project.get('attributes', {})
        for key, value in attrs.items():
            print(f"   {key}: {value}")


def demo_project_management():
    """演示：项目管理"""
    print("="*60)
    print("  🚀 AIOS 项目管理系统演示")
    print("="*60)
    
    # 初始化客户端
    client = AIOSClient()
    manager = ProjectManager(client)
    
    # 1. 创建项目
    project = manager.create_project(
        name='电商网站开发',
        description='开发一个现代化的电商平台',
        deadline='2026-12-31'
    )
    
    # 2. 添加团队成员
    pm = manager.add_team_member(
        project_id=project['id'],
        name='张三',
        role='项目经理'
    )
    
    dev1 = manager.add_team_member(
        project_id=project['id'],
        name='李四',
        role='前端开发'
    )
    
    dev2 = manager.add_team_member(
        project_id=project['id'],
        name='王五',
        role='后端开发'
    )
    
    # 3. 添加任务
    manager.add_task(
        project_id=project['id'],
        title='设计数据库架构',
        assignee_id=dev2['id'],
        priority='high'
    )
    
    manager.add_task(
        project_id=project['id'],
        title='开发用户界面',
        assignee_id=dev1['id'],
        priority='medium'
    )
    
    manager.add_task(
        project_id=project['id'],
        title='编写API文档',
        assignee_id=pm['id'],
        priority='low'
    )
    
    # 4. 添加技术栈
    manager.add_technology(project['id'], 'React', '18.0')
    manager.add_technology(project['id'], 'Node.js', '20.0')
    manager.add_technology(project['id'], 'PostgreSQL', '15.0')
    
    # 5. 显示项目列表
    manager.list_projects()
    
    # 6. 显示项目详情
    manager.show_project_details('电商网站')
    
    print("\n" + "="*60)
    print("  ✅ 演示完成！")
    print("="*60)
    print("\n💡 访问可视化界面查看项目结构:")
    print("   http://localhost:8000/visualization")
    print()


def interactive_mode():
    """交互模式"""
    client = AIOSClient()
    manager = ProjectManager(client)
    
    print("\n" + "="*60)
    print("  🎮 AIOS 项目管理系统 - 交互模式")
    print("="*60)
    print("\n命令列表:")
    print("  1. create - 创建项目")
    print("  2. list   - 列出项目")
    print("  3. member - 添加成员")
    print("  4. task   - 添加任务")
    print("  5. tech   - 添加技术")
    print("  6. view   - 查看项目")
    print("  7. exit   - 退出")
    print()
    
    while True:
        try:
            cmd = input("请输入命令 > ").strip().lower()
            
            if cmd == 'exit':
                print("👋 再见！")
                break
            
            elif cmd == 'create':
                name = input("项目名称: ")
                desc = input("项目描述: ")
                deadline = input("截止日期 (YYYY-MM-DD): ")
                manager.create_project(name, desc, deadline)
            
            elif cmd == 'list':
                manager.list_projects()
            
            elif cmd == 'member':
                project_name = input("项目名称: ")
                projects = client.search_entities(project_name)
                if projects:
                    name = input("成员姓名: ")
                    role = input("成员角色: ")
                    manager.add_team_member(projects[0]['id'], name, role)
                else:
                    print("❌ 项目不存在")
            
            elif cmd == 'task':
                project_name = input("项目名称: ")
                projects = client.search_entities(project_name)
                if projects:
                    title = input("任务标题: ")
                    assignee = input("负责人姓名: ")
                    priority = input("优先级 (high/medium/low): ")
                    
                    members = client.search_entities(assignee)
                    if members:
                        manager.add_task(
                            projects[0]['id'],
                            title,
                            members[0]['id'],
                            priority
                        )
                    else:
                        print("❌ 成员不存在")
                else:
                    print("❌ 项目不存在")
            
            elif cmd == 'tech':
                project_name = input("项目名称: ")
                projects = client.search_entities(project_name)
                if projects:
                    tech_name = input("技术名称: ")
                    version = input("版本号 (可选): ")
                    manager.add_technology(
                        projects[0]['id'],
                        tech_name,
                        version or None
                    )
                else:
                    print("❌ 项目不存在")
            
            elif cmd == 'view':
                project_name = input("项目名称: ")
                manager.show_project_details(project_name)
            
            else:
                print("❌ 未知命令，请重试")
        
        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 错误: {e}")


if __name__ == '__main__':
    import sys
    
    # 检查服务是否运行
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
    
    # 运行模式选择
    if len(sys.argv) > 1 and sys.argv[1] == 'interactive':
        interactive_mode()
    else:
        demo_project_management()
