#!/usr/bin/env python3
"""
wenquxing_knowledge_graph.py — 文曲星知识图谱
基于MemPalace改装，专为小说创作设计

核心功能：
- 角色灵魂存储（完整人格建模）
- 认知状态时序管理（信息边界）
- 故事线追踪（感情线、剧情线等）
- 实体时序状态（位置、健康、情感等）
- 事件记录与传播

改装自：knowledge_graph.py (MemPalace)
"""

import hashlib
import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum


class LineType(Enum):
    """故事线类型"""
    RELATIONSHIP = "relationship"
    PLOT = "plot"
    FACTION = "faction"
    ITEM = "item"
    EVENT = "event"
    GROWTH = "growth"


class SourceType(Enum):
    """信息来源"""
    DIRECT = "direct"       # 直接目击
    HEARD = "heard"         # 听说
    INFERRED = "inferred"   # 推测
    UNKNOWN = "unknown"     # 来源不明


@dataclass
class CharacterSoul:
    """角色灵魂 - 完整人格建模"""
    entity_id: str
    name: str
    
    # 心理维度
    drive: str = ""                    # 核心驱动力
    desire_surface: List[str] = field(default_factory=list)
    desire_deep: List[str] = field(default_factory=list)
    fear_surface: List[str] = field(default_factory=list)
    fear_deep: List[str] = field(default_factory=list)
    fear_primal: str = ""
    treasure: List[str] = field(default_factory=list)
    
    # 能力维度
    iq: float = 0.5  # 0-1
    eq: float = 0.5
    aq: float = 0.5  # 逆商
    age: int = 25
    mental_age: int = 25
    
    # 原则维度
    core_values: List[str] = field(default_factory=list)
    absolute_lines: List[str] = field(default_factory=list)  # 绝对底线
    lines_crossed: List[str] = field(default_factory=list)   # 已违背的原则
    
    # 时序记录（每章更新）
    timeline: Dict[int, Dict] = field(default_factory=dict)
    
    # 创建时间
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CharacterSoul':
        return cls(**data)
    
    def update_at_chapter(self, chapter: int, updates: Dict):
        """更新某章状态"""
        self.timeline[chapter] = updates
        # 同时更新当前属性
        for key, value in updates.items():
            if hasattr(self, key):
                setattr(self, key, value)


@dataclass
class CognitiveState:
    """认知状态 - 某角色在某章的知识边界"""
    entity_id: str
    chapter: int
    
    # 知识边界
    known_facts: Set[str] = field(default_factory=set)
    known_entities: Set[str] = field(default_factory=set)
    
    # 信息来源追踪
    fact_sources: Dict[str, str] = field(default_factory=dict)  # fact -> source
    
    # 置信度
    confidence: Dict[str, float] = field(default_factory=dict)
    
    # 当前状态
    current_location: Optional[str] = None
    current_skills: Dict[str, int] = field(default_factory=dict)
    
    def can_know(self, fact_id: str) -> bool:
        """检查是否知道某事实"""
        return fact_id in self.known_facts
    
    def add_knowledge(self, fact_id: str, source: str, confidence: float = 1.0):
        """添加知识"""
        self.known_facts.add(fact_id)
        self.fact_sources[fact_id] = source
        self.confidence[fact_id] = confidence
    
    def get_knowledge_source(self, fact_id: str) -> Optional[str]:
        """获取知识来源"""
        return self.fact_sources.get(fact_id)
    
    def to_dict(self) -> Dict:
        """序列化（转换Set为List）"""
        return {
            "entity_id": self.entity_id,
            "chapter": self.chapter,
            "known_facts": list(self.known_facts),
            "known_entities": list(self.known_entities),
            "fact_sources": self.fact_sources,
            "confidence": self.confidence,
            "current_location": self.current_location,
            "current_skills": self.current_skills,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CognitiveState':
        """反序列化"""
        state = cls(
            entity_id=data["entity_id"],
            chapter=data["chapter"]
        )
        state.known_facts = set(data.get("known_facts", []))
        state.known_entities = set(data.get("known_entities", []))
        state.fact_sources = data.get("fact_sources", {})
        state.confidence = data.get("confidence", {})
        state.current_location = data.get("current_location")
        state.current_skills = data.get("current_skills", {})
        return state


@dataclass
class StoryLine:
    """故事线"""
    id: str
    name: str
    line_type: LineType
    description: str = ""
    participants: List[str] = field(default_factory=list)  # 实体ID列表
    
    # 关键节点
    milestones: List[Dict] = field(default_factory=list)
    # [{"chapter": 5, "title": "发现真相", "description": "...", "state_changes": {}}]
    
    current_stage: int = 0
    progress: float = 0.0  # 0-100
    status: str = "active"  # active/paused/completed/dropped
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def add_milestone(self, chapter: int, title: str, description: str = "",
                      state_changes: Dict = None):
        """添加关键节点"""
        milestone = {
            "chapter": chapter,
            "title": title,
            "description": description,
            "state_changes": state_changes or {}
        }
        self.milestones.append(milestone)
        self.milestones.sort(key=lambda m: m["chapter"])
        self.current_stage = chapter
        
        # 更新进度
        if self.milestones:
            self.progress = min(100, len(self.milestones) * 10)
        
        self.updated_at = datetime.now().isoformat()
    
    def get_next_milestone(self, after_chapter: int) -> Optional[Dict]:
        """获取下一节点"""
        for m in self.milestones:
            if m["chapter"] > after_chapter:
                return m
        return None
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'StoryLine':
        return cls(**data)


@dataclass
class EntityState:
    """实体时序状态"""
    entity_id: str
    chapter: int
    
    # 基础状态
    location: Optional[str] = None
    health: str = "healthy"  # healthy/injured/sick/dead
    emotion: str = "neutral"
    status: str = ""
    
    # 资产
    money: float = 0.0
    items: List[str] = field(default_factory=list)
    
    # 技能
    skills: Dict[str, int] = field(default_factory=dict)
    
    # 关系（当前章节有效）
    active_relations: List[Dict] = field(default_factory=list)
    
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'EntityState':
        return cls(**data)


@dataclass
class Event:
    """事件"""
    id: str
    chapter: int
    title: str
    description: str = ""
    
    # 参与者
    participants: List[str] = field(default_factory=list)
    witnesses: List[str] = field(default_factory=list)
    
    # 地点
    location: Optional[str] = None
    
    # 产生的事实
    generated_facts: List[str] = field(default_factory=list)
    
    # 影响的线
    affected_lines: List[str] = field(default_factory=list)
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        return asdict(self)


class WenquxingKnowledgeGraph:
    """文曲星知识图谱"""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.expanduser("~/.mempalace/palace/wenquxing_graph.sqlite3")
        
        self.db_path = db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        
        # 项目表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                current_chapter INTEGER DEFAULT 0,
                config TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 角色灵魂表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS character_souls (
                entity_id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)
        
        # 认知状态表（时序）
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cognitive_states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_id TEXT NOT NULL,
                project_id TEXT NOT NULL,
                chapter INTEGER NOT NULL,
                data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)
        
        # 故事线表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS story_lines (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                name TEXT NOT NULL,
                line_type TEXT NOT NULL,
                data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)
        
        # 实体状态表（时序）
        conn.execute("""
            CREATE TABLE IF NOT EXISTS entity_states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_id TEXT NOT NULL,
                project_id TEXT NOT NULL,
                chapter INTEGER NOT NULL,
                data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)
        
        # 事件表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                chapter INTEGER NOT NULL,
                title TEXT NOT NULL,
                data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)
        
        # 关系表（角色之间的关系）
        conn.execute("""
            CREATE TABLE IF NOT EXISTS relationships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                entity1_id TEXT NOT NULL,
                entity2_id TEXT NOT NULL,
                relation_type TEXT NOT NULL,
                strength REAL DEFAULT 0.5,
                description TEXT,
                since_chapter INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)
        
        # 创建索引
        conn.execute("CREATE INDEX IF NOT EXISTS idx_souls_project ON character_souls(project_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_cognitive ON cognitive_states(entity_id, chapter)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_lines_project ON story_lines(project_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_states ON entity_states(entity_id, chapter)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_events ON events(project_id, chapter)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_relations ON relationships(project_id, entity1_id)")
        
        conn.commit()
        conn.close()
    
    # ===== 项目管理 =====
    
    def create_project(self, project_id: str, name: str, config: Dict = None) -> bool:
        """创建项目"""
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                "INSERT INTO projects (id, name, config) VALUES (?, ?, ?)",
                (project_id, name, json.dumps(config or {}))
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()
    
    def get_project(self, project_id: str) -> Optional[Dict]:
        """获取项目"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "id": row[0],
                "name": row[1],
                "current_chapter": row[2],
                "config": json.loads(row[3]) if row[3] else {}
            }
        return None
    
    def update_project_chapter(self, project_id: str, chapter: int):
        """更新项目当前章节"""
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "UPDATE projects SET current_chapter = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (chapter, project_id)
        )
        conn.commit()
        conn.close()
    
    # ===== 角色灵魂 =====
    
    def save_character_soul(self, project_id: str, soul: CharacterSoul):
        """保存角色灵魂"""
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """INSERT OR REPLACE INTO character_souls 
               (entity_id, project_id, data, updated_at) VALUES (?, ?, ?, CURRENT_TIMESTAMP)""",
            (soul.entity_id, project_id, json.dumps(soul.to_dict(), ensure_ascii=False))
        )
        conn.commit()
        conn.close()
    
    def get_character_soul(self, entity_id: str) -> Optional[CharacterSoul]:
        """获取角色灵魂"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "SELECT data FROM character_souls WHERE entity_id = ?", (entity_id,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return CharacterSoul.from_dict(json.loads(row[0]))
        return None
    
    def get_project_souls(self, project_id: str) -> List[CharacterSoul]:
        """获取项目所有角色灵魂"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "SELECT data FROM character_souls WHERE project_id = ?", (project_id,)
        )
        souls = [CharacterSoul.from_dict(json.loads(row[0])) for row in cursor.fetchall()]
        conn.close()
        return souls
    
    # ===== 认知状态 =====
    
    def save_cognitive_state(self, project_id: str, state: CognitiveState):
        """保存认知状态"""
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO cognitive_states (entity_id, project_id, chapter, data) VALUES (?, ?, ?, ?)",
            (state.entity_id, project_id, state.chapter, 
             json.dumps(state.to_dict(), ensure_ascii=False))
        )
        conn.commit()
        conn.close()
    
    def get_cognitive_state(self, project_id: str, entity_id: str,
                            chapter: int) -> Optional[CognitiveState]:
        """获取认知状态（获取小于等于目标章节的最新状态）"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            """SELECT data FROM cognitive_states 
               WHERE project_id = ? AND entity_id = ? AND chapter <= ?
               ORDER BY chapter DESC LIMIT 1""",
            (project_id, entity_id, chapter)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return CognitiveState.from_dict(json.loads(row[0]))
        return None
    
    def update_cognition_after_event(self, project_id: str, chapter: int, event: Event):
        """事件后更新认知"""
        # 参与者获得直接知识
        for entity_id in event.participants:
            state = self.get_cognitive_state(project_id, entity_id, chapter - 1)
            if state is None:
                state = CognitiveState(entity_id=entity_id, chapter=chapter)
            
            for fact in event.generated_facts:
                state.add_knowledge(fact, SourceType.DIRECT.value, 1.0)
            
            self.save_cognitive_state(project_id, state)
        
        # TODO: 目击者、听说者
    
    # ===== 故事线 =====
    
    def create_line(self, project_id: str, line_id: str, name: str,
                    line_type: LineType, description: str = "",
                    participants: List[str] = None) -> StoryLine:
        """创建故事线"""
        line = StoryLine(
            id=line_id,
            name=name,
            line_type=line_type,
            description=description,
            participants=participants or []
        )
        
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """INSERT OR REPLACE INTO story_lines 
               (id, project_id, name, line_type, data, updated_at) 
               VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)""",
            (line_id, project_id, name, line_type.value,
             json.dumps(line.to_dict(), ensure_ascii=False))
        )
        conn.commit()
        conn.close()
        
        return line
    
    def get_line(self, line_id: str) -> Optional[StoryLine]:
        """获取故事线"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("SELECT data FROM story_lines WHERE id = ?", (line_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return StoryLine.from_dict(json.loads(row[0]))
        return None
    
    def get_project_lines(self, project_id: str) -> List[StoryLine]:
        """获取项目所有故事线"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "SELECT data FROM story_lines WHERE project_id = ?", (project_id,)
        )
        lines = [StoryLine.from_dict(json.loads(row[0])) for row in cursor.fetchall()]
        conn.close()
        return lines
    
    def update_line(self, line: StoryLine):
        """更新故事线"""
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """UPDATE story_lines SET data = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?""",
            (json.dumps(line.to_dict(), ensure_ascii=False), line.id)
        )
        conn.commit()
        conn.close()
    
    # ===== 实体状态 =====
    
    def save_entity_state(self, project_id: str, state: EntityState):
        """保存实体状态"""
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO entity_states (entity_id, project_id, chapter, data) VALUES (?, ?, ?, ?)",
            (state.entity_id, project_id, state.chapter,
             json.dumps(state.to_dict(), ensure_ascii=False))
        )
        conn.commit()
        conn.close()
    
    def get_entity_state(self, project_id: str, entity_id: str,
                         chapter: int) -> Optional[EntityState]:
        """获取实体状态"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            """SELECT data FROM entity_states 
               WHERE project_id = ? AND entity_id = ? AND chapter <= ?
               ORDER BY chapter DESC LIMIT 1""",
            (project_id, entity_id, chapter)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return EntityState.from_dict(json.loads(row[0]))
        return None
    
    # ===== 事件 =====
    
    def record_event(self, project_id: str, event: Event):
        """记录事件"""
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT OR REPLACE INTO events (id, project_id, chapter, title, data) VALUES (?, ?, ?, ?, ?)",
            (event.id, project_id, event.chapter, event.title,
             json.dumps(event.to_dict(), ensure_ascii=False))
        )
        conn.commit()
        conn.close()
        
        # 同时更新认知状态
        self.update_cognition_after_event(project_id, event.chapter, event)
    
    def get_events_in_chapter(self, project_id: str, chapter: int) -> List[Event]:
        """获取某章的所有事件"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "SELECT data FROM events WHERE project_id = ? AND chapter = ?",
            (project_id, chapter)
        )
        events = [Event(**json.loads(row[0])) for row in cursor.fetchall()]
        conn.close()
        return events
    
    # ===== 关系 =====
    
    def add_relationship(self, project_id: str, entity1_id: str, entity2_id: str,
                         relation_type: str, strength: float = 0.5,
                         description: str = "", since_chapter: int = 1):
        """添加角色关系"""
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """INSERT INTO relationships 
               (project_id, entity1_id, entity2_id, relation_type, strength, description, since_chapter)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (project_id, entity1_id, entity2_id, relation_type, strength, description, since_chapter)
        )
        conn.commit()
        conn.close()
    
    def get_relationships(self, project_id: str, entity_id: str) -> List[Dict]:
        """获取角色的所有关系"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            """SELECT entity2_id, relation_type, strength, description, since_chapter 
               FROM relationships WHERE project_id = ? AND entity1_id = ?
               UNION
               SELECT entity1_id, relation_type, strength, description, since_chapter 
               FROM relationships WHERE project_id = ? AND entity2_id = ?""",
            (project_id, entity_id, project_id, entity_id)
        )
        relations = [
            {
                "entity_id": row[0],
                "type": row[1],
                "strength": row[2],
                "description": row[3],
                "since_chapter": row[4]
            }
            for row in cursor.fetchall()
        ]
        conn.close()
        return relations
    
    # ===== 创作上下文 =====
    
    def prepare_creation_context(self, project_id: str, chapter: int) -> Dict:
        """
        准备创作上下文
        返回写这一章需要的所有信息
        """
        context = {
            "project_id": project_id,
            "chapter": chapter,
            "lines": [],
            "entities": [],
            "cognitive_states": {},
            "souls": {},
            "relationships": {}
        }
        
        # 获取所有故事线
        lines = self.get_project_lines(project_id)
        context["lines"] = [l.to_dict() for l in lines]
        
        # 获取所有角色灵魂
        souls = self.get_project_souls(project_id)
        for soul in souls:
            context["souls"][soul.entity_id] = soul.to_dict()
            
            # 获取认知状态
            cog = self.get_cognitive_state(project_id, soul.entity_id, chapter - 1)
            if cog:
                context["cognitive_states"][soul.entity_id] = cog.to_dict()
            
            # 获取实体状态
            state = self.get_entity_state(project_id, soul.entity_id, chapter - 1)
            if state:
                context["entities"].append({
                    "id": soul.entity_id,
                    "state": state.to_dict()
                })
            
            # 获取关系
            relations = self.get_relationships(project_id, soul.entity_id)
            if relations:
                context["relationships"][soul.entity_id] = relations
        
        return context


# 便捷函数
def create_wenquxing_graph(db_path: str = None) -> WenquxingKnowledgeGraph:
    """创建文曲星知识图谱实例"""
    return WenquxingKnowledgeGraph(db_path)
