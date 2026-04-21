#!/usr/bin/env python3
"""
wenquxing_entity_detector.py — 文曲星实体检测器
"""

import re
from collections import defaultdict
from typing import Dict, List, Set, Optional
from dataclasses import dataclass, field
from enum import Enum


class EntityType(Enum):
    CHARACTER = "character"
    ITEM = "item"
    LOCATION = "location"
    FACTION = "faction"
    LINE = "line"
    EVENT = "event"


@dataclass
class DetectedEntity:
    name: str
    entity_type: EntityType
    confidence: float = 0.0
    signals: List[str] = field(default_factory=list)
    first_chapter: int = 0
    mentions: List[int] = field(default_factory=list)
    is_protagonist: bool = False


# 常用姓氏
SURNAMES = {
    "李", "王", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴",
    "徐", "孙", "胡", "朱", "高", "何", "郭", "马", "罗", "梁",
    "宋", "郑", "谢", "韩", "唐", "冯", "于", "董", "萧", "程",
    "曹", "袁", "邓", "许", "傅", "曾", "彭", "吕", "卢", "蒋",
    "蔡", "贾", "丁", "魏", "薛", "叶", "阎", "余", "潘", "杜",
    "戴", "夏", "钟", "汪", "田", "任", "姜", "范", "方", "石",
    "姚", "谭", "廖", "邹", "熊", "金", "陆", "郝", "孔", "白",
    "崔", "康", "毛", "邱", "秦", "江", "史", "顾", "侯", "邵",
    "孟", "龙", "万", "段", "雷", "钱", "汤", "尹", "黎", "易",
    "常", "武", "乔", "贺", "赖", "龚", "文", "庞", "樊", "兰",
    "殷", "施", "陶", "洪", "翟", "安", "颜", "倪", "严", "牛",
    "温", "季", "俞", "章", "鲁", "伍", "韦", "申", "尤", "毕",
    "聂", "丛", "焦", "向", "柳", "邢", "路", "岳", "齐", "梅",
    "司徒", "司空", "司马", "上官", "欧阳", "东方", "慕容", "宇文",
    "长孙", "令狐", "轩辕", "南宫", "独孤", "诸葛", "尉迟", "公孙",
    "皇甫", "夏侯",
}

# 角色行为信号词
ACTION_VERBS = ["道", "说", "喊", "问", "答", "叫", "想", "看", "望", "盯",
                "转", "回", "抬", "点", "摇", "伸", "挥", "站", "坐", "走",
                "跑", "跳", "追", "笑", "怒", "急", "接", "拿", "给", "递"]

# 停用词
STOP_WORDS = {
    "街道", "客栈", "门口", "房间", "山上", "城里", "村庄", "大厅",
    "广场", "森林", "天空", "街道", "手中", "怀里", "背后", "面前",
    "看着", "想着", "走来", "坐下", "回头", "转身", "伸手", "脸上",
    "心中", "身上", "眼中", "师父", "师兄", "师弟", "师姐", "师妹",
    "师父发现", "喃喃自语", "急切地", "点了点头", "江湖", "武学",
    "章节", "章测试", "测试章",
}


class WenquxingEntityDetector:
    def __init__(self):
        self.chapter_content: Dict[int, str] = {}
    
    def load_chapter(self, content: str, chapter_num: int = 1):
        self.chapter_content[chapter_num] = content
    
    def detect_characters(self, chapter_num: int = 1) -> List[DetectedEntity]:
        content = self.chapter_content.get(chapter_num, "")
        if not content:
            return []
        
        # 第一步：找到所有候选名字
        candidates = self._find_candidates(content)
        
        # 第二步：只保留有角色行为的
        characters = []
        for name, positions in candidates.items():
            # 检查是否有角色行为信号
            has_action = self._has_action_signal(name, content)
            count = len(positions)
            
            # 有行为信号 或 出现3次以上
            if has_action or count >= 3:
                signals = self._get_signals(name, content)
                confidence = min(0.6 + count * 0.08 + (0.2 if has_action else 0), 1.0)
                
                entity = DetectedEntity(
                    name=name,
                    entity_type=EntityType.CHARACTER,
                    confidence=confidence,
                    signals=signals,
                    first_chapter=chapter_num,
                    mentions=[chapter_num] * count,
                    is_protagonist=count >= 4
                )
                characters.append(entity)
        
        return sorted(characters, key=lambda x: x.confidence, reverse=True)
    
    def _find_candidates(self, content: str) -> Dict[str, List[int]]:
        """找到所有以姓氏开头的候选位置"""
        candidates = defaultdict(list)
        
        # 遍历查找姓氏
        for surname in sorted(SURNAMES, key=len, reverse=True):
            for match in re.finditer(re.escape(surname), content):
                pos = match.start()
                
                # 尝试取1-2个字作为名
                after_surname = content[pos + len(surname):pos + len(surname) + 2]
                
                # 检查接下来的字符
                name_part = ""
                for i, char in enumerate(after_surname):
                    # 如果是标点或空格，停止
                    if char in "，。！？；：\"\"''\n\t 、":
                        break
                    # 如果是动词，不包含在名字中（单字名情况）
                    if i == 0 and char in ACTION_VERBS:
                        # 姓+动词，如"李喊道" -> 名字是"李"？不行，至少2字
                        # 所以这种情况没有有效名字
                        name_part = ""
                        break
                    # 如果是动词且已有名字，截断
                    if i == 1 and char in ACTION_VERBS:
                        break
                    # 如果第二个字是"地"或"然"（副词），截断为单字名
                    if i == 1 and char in "地然":
                        break
                    # 如果第二个字是常见动词/形容词开头，截断
                    if i == 1 and char in "压走跑跳说问道喊静冷突忽黯":
                        break
                    name_part += char
                
                # 构建名字
                if name_part:
                    name = surname + name_part
                    if self._is_valid_name(name):
                        candidates[name].append(pos)
        
        return candidates
    
    def _is_valid_name(self, name: str) -> bool:
        """检查名字格式是否有效"""
        if len(name) < 2 or len(name) > 3:
            return False
        if name in STOP_WORDS:
            return False
        # 排除包含标点、虚词的
        if any(c in name for c in "的了是在和与"):
            return False
        # 排除副词
        if name.endswith("地") or name.endswith("然"):
            return False
        # 排除重复字
        if len(name) == 2 and name[0] == name[1]:
            return False
        # 排除以形容词/副词结尾的（如"韩立静"、"冷冷"）
        if name[-1] in "静冷突忽黯然地":
            return False
        return True
    
    def _has_action_signal(self, name: str, content: str) -> bool:
        """检查名字附近是否有角色行为信号"""
        for match in re.finditer(re.escape(name), content):
            # 检查名字后面紧跟着动词
            end = match.end()
            if end < len(content) and content[end] in ACTION_VERBS:
                return True
            # 检查上下文
            context = content[max(0, match.start()-3):min(len(content), end+8)]
            action_words = ["说道", "问道", "喊道", "回答", "看着", "转身", "点头", "接过", 
                          "站在", "坐在", "走在", "跑向", "笑着", "怒道", "急道", "低声", "静静地"]
            for word in action_words:
                if word in context:
                    return True
        return False
    
    def _get_signals(self, name: str, content: str) -> List[str]:
        """获取详细信号"""
        signals = set()
        for match in re.finditer(re.escape(name), content):
            end = match.end()
            # 紧跟动词
            if end < len(content) and content[end] in ACTION_VERBS:
                signals.add(f"verb:{content[end]}")
            # 上下文
            context = content[max(0, match.start()-5):min(len(content), end+8)]
            for word in ["说道", "问道", "喊道", "看着", "转身", "接过"]:
                if word in context:
                    signals.add(word)
        return list(signals)[:3]
    
    def detect_locations(self, chapter_num: int = 1) -> List[DetectedEntity]:
        content = self.chapter_content.get(chapter_num, "")
        locations = []
        found = set()
        
        # 地点后缀
        suffixes = ["城", "镇", "村", "街", "路", "山", "河", "湖", "楼", "阁", "府", "院", 
                   "门", "口", "店", "客栈", "坡", "林", "森", "外", "中", "上", "内", "旁", "边",
                   "道", "巷", "头", "尾", "底", "顶", "面", "侧"]
        
        # 地点标记模式
        patterns = [
            rf"在([一-龥]{{2,6}})(?:里|中|上|内|外|旁|边|面)?",
            rf"到([一-龥]{{2,6}})(?:里|中|上|内|外|旁|边|面)?",
            rf"从([一-龥]{{2,6}})(?:里|中|上|内|外)?",
            rf"去([一-龥]{{2,6}})(?:里|中|上|内|外)?",
            rf"走[进出入向]([一-龥]{{2,6}})",
            rf"来[到自]([一-龥]{{2,6}})",
            rf"城[东西南北]([一-龥]{{2,6}})",
            rf"望[着向]([一-龥]{{2,6}})",
            rf"([一-龥]{{2,6}})中",
            rf"([一-龥]{{2,6}})上",
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, content):
                name = match.group(1)
                if name in found or name in STOP_WORDS:
                    continue
                # 排除包含非地点词的
                if any(bad in name for bad in ["的", "了", "来", "着", "望着", "看着", "听着"]):
                    continue
                # 排除过长（超过4字）
                if len(name) > 4:
                    continue
                # 检查后缀
                if any(name.endswith(s) for s in suffixes):
                    found.add(name)
                    locations.append(DetectedEntity(
                        name=name, entity_type=EntityType.LOCATION,
                        confidence=0.7, signals=["location"],
                        first_chapter=chapter_num, mentions=[chapter_num]
                    ))
        return locations
    
    def detect_all(self, chapter_num: int = 1):
        return {
            EntityType.CHARACTER: self.detect_characters(chapter_num),
            EntityType.ITEM: [],
            EntityType.LOCATION: self.detect_locations(chapter_num),
            EntityType.LINE: [],
        }


def detect_entities_in_chapter(content: str, chapter_num: int = 1):
    detector = WenquxingEntityDetector()
    detector.load_chapter(content, chapter_num)
    return detector.detect_all(chapter_num)
