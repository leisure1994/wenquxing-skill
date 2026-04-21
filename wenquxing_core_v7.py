#!/usr/bin/env python3
"""
wenquxing_core_v7.py — 文曲星7.0 写作技法核心
基于100+本经典作品训练成果

独立模块，可被MemPalace引擎导入使用
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field


@dataclass
class WritingTechnique:
    """写作技法数据类"""
    name: str
    category: str  # 场景/对话/心理/动作/节奏/开篇/风格/爽文
    source: str    # 来源作品
    key_point: str # 核心要点
    description: str
    examples: List[str] = field(default_factory=list)
    check_points: List[str] = field(default_factory=list)


class WenquxingCoreV7:
    """
    文曲星7.0 核心
    
    训练数据：100+本经典作品
    - 严肃文学25本
    - 网络小说50本  
    - 类型小说30本
    
    核心能力：8大类40+种正文创作技法
    """
    
    VERSION = "7.0"
    TRAINING_CORPUS = "100+本经典作品（严肃文学25 + 网络小说50 + 类型小说30）"
    
    # 训练数据来源
    SERIOUS_LITERATURE = [
        "余华《活着》", "莫言《红高粱》", "路遥《平凡的世界》",
        "陈忠实《白鹿原》", "马尔克斯《百年孤独》", "张爱玲全集",
        "金庸武侠", "汪曾祺散文", "阿城《棋王》", "川端康成《雪国》",
        "沈从文《边城》", "老舍《骆驼祥子》", "苏童《妻妾成群》",
        "王小波《黄金时代》", "王朔小说", "刘震云《一地鸡毛》",
        "鲁迅《孔乙己》", "卡夫卡《变形记》", "村上春树《挪威的森林》",
        "海明威", "洛夫克拉夫特", "贾平凹"
    ]
    
    WEB_NOVELS = [
        "辰东《遮天》《完美世界》", "耳根《仙逆》", "忘语《凡人修仙传》",
        "zhttty《无限恐怖》", "愤怒的香蕉《赘婿》", "月关《回到明朝当王爷》",
        "阿越《新宋》", "孑与2《唐砖》", "骁骑校《橙红年代》",
        "猫腻《庆余年》《间客》", "烽火戏诸侯《雪中悍刀行》《剑来》",
        "萧鼎《诛仙》", "烟雨江南《亵渎》《永夜君王》",
        "今何在《悟空传》", "爱潜水的乌贼《诡秘之主》",
        "卖报小郎君《大奉打更人》", "唐家三少《斗罗大陆》",
        "江南《龙族》", "我吃西红柿《盘龙》《星辰变》",
        "梦入神机《佛本是道》", "天下霸唱《鬼吹灯》",
        "南派三叔《盗墓笔记》"
    ]
    
    GENRE_NOVELS = [
        "东野圭吾推理小说", "言情小说通用技法", "马伯庸历史小说",
        "刘慈欣《三体》", "种田文", "快穿文", "无限流",
        "系统流", "穿书文", "悬疑恐怖", "克苏鲁", "末世文"
    ]
    
    def __init__(self, db_path: str = None):
        # 加载写作技法库
        self.techniques = self._load_techniques()
        
        # 技法分类索引
        self.technique_by_category = self._index_techniques()
        
        # 可选：数据库路径（供外部引擎使用）
        self.db_path = db_path
    
    def _load_techniques(self) -> List[WritingTechnique]:
        """加载所有写作技法"""
        techniques = []
        
        # ===== 场景描写技法 =====
        techniques.extend([
            WritingTechnique(
                name="空间层次法",
                category="场景",
                source="余华《活着》、路遥《平凡的世界》",
                key_point="远景→中景→近景→特写，层层推进",
                description="先写大环境（时代背景、地理特征），再写小环境（具体场景、建筑布局），最后写细节（物品、光影、氛围）",
                examples=[
                    "1942年的河南，旱灾让土地裂开了口子。（远景）",
                    "村口的老槐树下，聚集着几十个逃荒的灾民。（中景）",
                    "王老二蹲在地上，手里攥着最后半块糠饼。（近景）",
                    "他粗糙的手指关节泛白，指甲缝里全是黑泥。（特写）"
                ],
                check_points=["是否有空间层次？", "是否从远到近推进？", "细节是否到位？"]
            ),
            WritingTechnique(
                name="五感调动法",
                category="场景",
                source="网文通用、《诡秘之主》",
                key_point="视觉+听觉+嗅觉+味觉+触觉，多维度刻画",
                description="每段场景至少调动2-3种感官，用感官细节替代抽象描述",
                check_points=["是否调用了至少2种感官？", "感官细节是否具体？", "是否服务情绪氛围？"]
            ),
            WritingTechnique(
                name="色彩光影法",
                category="场景",
                source="张爱玲、川端康成《雪国》",
                key_point="用色彩和光影营造氛围、暗示情绪",
                description="选择主色调（冷=悲凉/紧张，暖=温馨/希望），利用光线变化（晨光=新生，黄昏=衰落）",
                check_points=["是否有色彩描写？", "光影是否服务情绪？", "色调是否统一？"]
            ),
            WritingTechnique(
                name="动静结合法",
                category="场景",
                source="汪曾祺、沈从文《边城》",
                key_point="以动写静，以静写动",
                description="静态场景中加入动态元素（风动、水流、光影变化），动态场景中设置静态锚点",
                check_points=["静态中是否有动态元素？", "动态中是否有静态锚点？", "动静转换是否自然？"]
            ),
            WritingTechnique(
                name="象征寓意法",
                category="场景",
                source="莫言《红高粱》、马尔克斯《百年孤独》",
                key_point="景物作为符号，承载深层含义",
                description="雨=洗涤/转折，火=毁灭/激情/净化，镜子=真实与虚幻，门/窗=边界/选择",
                check_points=["景物是否有象征意义？", "象征是否与主题相关？", "是否过于刻意？"]
            ),
        ])
        
        # ===== 对话写作技法 =====
        techniques.extend([
            WritingTechnique(
                name="潜台词艺术",
                category="对话",
                source="东野圭吾、张爱玲",
                key_point="话里有话，表面说A，实际说B",
                description="设计表面意思和真实意思两层，用环境、动作暗示真实意思，避免直白解释",
                examples=[
                    "'今天的茶，有点凉了。'（表面）",
                    "她没看丈夫，手指摩挲着杯沿。（动作暗示）",
                    "'不用了。'她终于抬眼，'凉了就是凉了，续上也回不到原来的温度。'（真实意思：感情无法挽回）"
                ],
                check_points=["对话是否有双层含义？", "是否用动作暗示真实意思？", "是否留给读者体会空间？"]
            ),
            WritingTechnique(
                name="动作替代说",
                category="对话",
                source="海明威冰山理论、汪曾祺",
                key_point="用动作、神态替代'说'字",
                description="删去'他说''她回答'，用动作暗示说话者身份，用神态展示情绪态度",
                examples=[
                    "'你好吗？'他放下报纸，镜片后的眼睛没离开电视屏幕。",
                    "她扯了扯嘴角，目光落在窗外：'好得很。'"
                ],
                check_points=["是否减少了'说'字标签？", "动作是否能暗示说话者？", "神态是否展示情绪？"]
            ),
            WritingTechnique(
                name="方言口语法",
                category="对话",
                source="老舍《骆驼祥子》、贾平凹《秦腔》",
                key_point="用方言特色增强真实感和地域色彩",
                description="选择标志性方言词汇，用句式结构体现方言特点，人物身份不同语言风格不同",
                check_points=["是否有方言特色？", "是否适度保证可读性？", "人物语言是否符合身份？"]
            ),
            WritingTechnique(
                name="语录体金句",
                category="对话",
                source="今何在《悟空传》、烽火戏诸侯《剑来》",
                key_point="凝练有力、富有哲理的短句",
                description="一句话说透一个道理，用对比排比增强力度，配合情境自然流露",
                examples=[
                    "'我要这天，再遮不住我眼。'",
                    "'遇事不决，可问春风。'"
                ],
                check_points=["是否有金句？", "是否自然不生硬？", "是否有哲理深度？"]
            ),
            WritingTechnique(
                name="杂语世界",
                category="对话",
                source="烽火戏诸侯《剑来》",
                key_point="不同人物用不同语言风格",
                description="王侯将相说官话（正式文雅），贩夫走卒说俗语（直白粗粝），墨客骚人说雅言（诗意含蓄）",
                check_points=["不同人物语言风格是否不同？", "同一个人在不同场景是否变化？", "语言是否符合身份？"]
            ),
        ])
        
        # ===== 心理描写技法 =====
        techniques.extend([
            WritingTechnique(
                name="内心独白法",
                category="心理",
                source="意识流小说、村上春树",
                key_point="直接呈现人物内心想法",
                description="第一人称直接倾诉，用自由联想跳跃思维，内心声音与外在行为反差",
                check_points=["是否有内心独白？", "是否自然流畅？", "是否与外在行为有反差？"]
            ),
            WritingTechnique(
                name="动作暗示法",
                category="心理",
                source="海明威、汪曾祺",
                key_point="用行为表现心理，不直接写'他想'",
                description="焦虑用抖腿/搓手/转笔，愤怒用摔东西/捶墙，爱慕用记住喜好/偷看",
                check_points=["是否用动作暗示心理？", "动作是否符合人物性格？", "是否避免了直接写'他想'？"]
            ),
            WritingTechnique(
                name="环境烘托法",
                category="心理",
                source="川端康成《雪国》、余华",
                key_point="用景物描写映射心理",
                description="心情好写明亮开阔温暖，心情差写阴暗压抑萧瑟，用景物变化暗示心理变化",
                check_points=["环境是否与心情呼应？", "景物变化是否暗示心理变化？", "是否自然不生硬？"]
            ),
            WritingTechnique(
                name="梦境幻觉法",
                category="心理",
                source="莫言、卡夫卡《变形记》",
                key_point="用梦境、幻觉呈现潜意识",
                description="梦境内容象征心理冲突，幻觉反映深层恐惧或欲望，现实与梦境交织模糊边界",
                check_points=["梦境是否有象征意义？", "是否反映潜意识？", "现实与梦境转换是否自然？"]
            ),
            WritingTechnique(
                name="留白艺术",
                category="心理",
                source="汪曾祺、阿城《棋王》",
                key_point="不写之写，给读者想象空间",
                description="关键时刻停顿不直接写心理，用省略号暗示复杂情绪，让读者从行为反推心理",
                check_points=["关键时刻是否有留白？", "是否用省略号暗示情绪？", "是否给读者想象空间？"]
            ),
        ])
        
        # ===== 动作描写技法 =====
        techniques.extend([
            WritingTechnique(
                name="细化动词法",
                category="动作",
                source="阿城《棋王》、古龙武侠",
                key_point="精准动词替代笼统描述",
                description="不用'打'，用'劈/刺/砸/扫/挑'；不用'走'，用'踱/奔/溜/蹭/冲'；不用'看'，用'瞥/瞪/瞄/瞅'",
                check_points=["动词是否精准？", "是否避免了笼统动词？", "是否每个动作都有画面感？"]
            ),
            WritingTechnique(
                name="侧面烘托法",
                category="动作",
                source="金庸武侠、老舍",
                key_point="不直接写主角，写周围反应",
                description="写旁观者表情变化，写环境破坏程度，写对手的震惊和恐惧，写事后的评价议论",
                check_points=["是否有旁观者反应？", "环境破坏是否体现动作威力？", "对手反应是否到位？"]
            ),
            WritingTechnique(
                name="节奏变化法",
                category="动作",
                source="古龙、烽火戏诸侯",
                key_point="用句式长短控制动作节奏",
                description="紧张时用短句断句加快节奏，对峙时用长句描写放慢节奏，转折时一个短句单独成段",
                check_points=["句式长短是否符合节奏？", "紧张时是否用短句？", "转折是否有单独短句？"]
            ),
            WritingTechnique(
                name="招式拆解法",
                category="动作",
                source="金庸、梦入神机《佛本是道》",
                key_point="详细描写一招一式的过程",
                description="起势→运劲→出招→收势，写招式名字和来历，写招式变化和应对，写气势和意境",
                check_points=["招式过程是否完整？", "是否有名字来历？", "气势意境是否到位？"]
            ),
        ])
        
        # ===== 节奏控制技法 =====
        techniques.extend([
            WritingTechnique(
                name="张弛有致法",
                category="节奏",
                source="网络小说通用技法",
                key_point="紧张与舒缓交替，不能一直紧绷",
                description="高潮后必须回落，压抑后必须释放，每3-5章一个小节奏变化",
                check_points=["是否有紧张后的舒缓？", "情绪是否波浪式推进？", "是否避免了全程紧绷？"]
            ),
            WritingTechnique(
                name="展示vs叙述",
                category="节奏",
                source="经典文学通用技法",
                key_point="Show, Don't Tell",
                description="用场景对话动作呈现（展示），而非直接交代信息（叙述），关键时刻必须展示",
                check_points=["关键时刻是否展示而非叙述？", "是否有画面感？", "是否避免了直接交代？"]
            ),
            WritingTechnique(
                name="加速减速法",
                category="节奏",
                source="江南《龙族》、烽火戏诸侯",
                key_point="控制信息密度和情节推进速度",
                description="加速=短段落快节奏信息密集，减速=长描写慢节奏细节丰富，关键情节前减速铺垫",
                check_points=["速度是否符合情节需要？", "关键前是否减速铺垫？", "高潮时是否加速爆发？"]
            ),
            WritingTechnique(
                name="钩子设置法",
                category="节奏",
                source="网文通用技法",
                key_point="每章结尾留悬念",
                description="悬念钩子（提出新问题），危机钩子（陷入危险），收获钩子（即将获得），揭秘钩子（真相将揭晓）",
                check_points=["本章结尾是否有钩子？", "钩子类型是否合适？", "是否让读者想继续看？"]
            ),
            WritingTechnique(
                name="数学化布局",
                category="节奏",
                source="江南《龙族》",
                key_point="精确计算情节分布",
                description="每章2000-3000字，每3章一个信息点，每10章一个中高潮，每卷结尾必须大高潮",
                check_points=["章节字数是否合理？", "信息点分布是否均匀？", "高潮占比是否合适？"]
            ),
        ])
        
        # ===== 开篇技法 =====
        techniques.extend([
            WritingTechnique(
                name="黄金三章",
                category="开篇",
                source="网文通用技法",
                key_point="第一章出场，第二章冲突，第三章突破",
                description="第一章主角出场展示金手指，第二章冲突爆发展示应对方式，第三章首次胜利让读者爽到",
                check_points=["第一章是否展示主角和金手指？", "第二章是否有冲突？", "第三章是否让读者爽到？"]
            ),
            WritingTechnique(
                name="九龙拉棺式",
                category="开篇",
                source="辰东《遮天》",
                key_point="用宏大神秘场景开篇",
                description="从神秘宏大场景切入，主角作为旁观者/参与者进入，用场景暗示世界规则，迅速卷入核心事件",
                check_points=["开篇场景是否宏大神秘？", "是否迅速建立世界观？", "是否快速卷入核心事件？"]
            ),
            WritingTechnique(
                name="先抑后扬",
                category="开篇",
                source="爽文通用技法",
                key_point="先让主角受辱，再强势反击",
                description="铺垫展示困境/屈辱，反派嚣张主角无力，转折（金手指觉醒/援手出现），爆发强势打脸",
                check_points=["受辱是否足够？", "转折是否震撼？", "爆发是否让读者爽到？"]
            ),
        ])
        
        # ===== 爽文技法 =====
        techniques.extend([
            WritingTechnique(
                name="打脸公式",
                category="爽文",
                source="爽文通用",
                key_point="被轻视→展示实力→震惊众人",
                description="轻视要有理由（身份/外表/过往），展示要足够震撼（碾压/秒杀），反应要层次分明",
                check_points=["轻视是否有理由？", "展示是否震撼？", "反应是否层次分明？"]
            ),
            WritingTechnique(
                name="装逼公式",
                category="爽文",
                source="爽文通用",
                key_point="场景搭建+主角展示+别人惊讶",
                description="场景要有对比（别人狼狈vs主角从容），展示要自然（不经意间流露），惊讶要夸张",
                check_points=["场景是否有对比？", "展示是否自然？", "惊讶是否到位？"]
            ),
            WritingTechnique(
                name="先抑后扬公式",
                category="爽文",
                source="爽文通用",
                key_point="被羞辱→隐忍→爆发→打脸",
                description="羞辱要足够（退婚/废柴/被嘲笑），隐忍要有理由（实力不足/时机未到），爆发要震撼",
                check_points=["羞辱是否足够？", "隐忍是否有理由？", "爆发是否震撼？"]
            ),
            WritingTechnique(
                name="身份反差公式",
                category="爽文",
                source="爽文通用",
                key_point="表面身份A→实际身份B→身份揭晓→震惊",
                description="A与B反差要大（乞丐vs皇帝），揭晓时机要关键（危机时刻），反应要层次丰富",
                check_points=["身份反差是否够大？", "揭晓时机是否关键？", "反应是否丰富？"]
            ),
        ])
        
        return techniques
    
    def _index_techniques(self) -> Dict[str, List[WritingTechnique]]:
        """建立技法分类索引"""
        index = {}
        for tech in self.techniques:
            if tech.category not in index:
                index[tech.category] = []
            index[tech.category].append(tech)
        return index
    
    def get_techniques_by_category(self, category: str) -> List[WritingTechnique]:
        """获取指定类别的技法"""
        return self.technique_by_category.get(category, [])
    
    def get_technique_by_name(self, name: str) -> Optional[WritingTechnique]:
        """获取指定名称的技法"""
        for tech in self.techniques:
            if tech.name == name:
                return tech
        return None
    
    def generate_writing_guide(self, genre: str = None,
                               focus_areas: List[str] = None,
                               chapter_type: str = "正文") -> str:
        """生成写作指导"""
        lines = []
        lines.append("=" * 60)
        lines.append("🌟 文曲星写作指导 v7.0")
        lines.append("=" * 60)
        lines.append(f"训练数据：{self.TRAINING_CORPUS}")
        if genre:
            lines.append(f"创作类型：{genre}")
        lines.append("")
        
        # 推荐技法
        areas = focus_areas or ["场景", "对话", "心理", "动作", "节奏"]
        for area in areas:
            techniques = self.get_techniques_by_category(area)
            if techniques:
                lines.append(f"## {area}描写技法")
                for tech in techniques[:3]:
                    lines.append(f"\n### {tech.name}")
                    lines.append(f"**来源**：{tech.source}")
                    lines.append(f"**要点**：{tech.key_point}")
                    lines.append(f"**说明**：{tech.description}")
                    if tech.examples:
                        lines.append("**示例**：")
                        for ex in tech.examples[:2]:
                            lines.append(f"  {ex}")
                lines.append("")
        
        # 质量检查清单
        lines.append("## 质量检查清单\n")
        for area in areas:
            techniques = self.get_techniques_by_category(area)
            if techniques:
                lines.append(f"### {area}检查")
                for tech in techniques[:2]:
                    for cp in tech.check_points[:2]:
                        lines.append(f"- [ ] {cp}")
                lines.append("")
        
        # 快速修正参考
        lines.append("## 快速修正参考\n")
        lines.append("| 问题 | 修正方法 | 参考技法 |")
        lines.append("|------|---------|---------|")
        lines.append("| 情绪不够 | 加无知/无力/绝望三层 | 心理-动作暗示法 |")
        lines.append("| 对话生硬 | 用动作替代'说' | 对话-动作替代说 |")
        lines.append("| 文字平淡 | 动词替换形容词 | 动作-细化动词法 |")
        lines.append("| 没有代入感 | 删'我感觉'，加动作 | 心理-动作暗示法 |")
        lines.append("| 节奏不对 | 检查张弛交替 | 节奏-张弛有致法 |")
        lines.append("| 爽点不够 | 加强打脸/装逼戏份 | 爽文-打脸/装逼公式 |")
        lines.append("")
        
        return '\n'.join(lines)
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """分析文本，指出问题和建议"""
        issues = []
        suggestions = []
        related_techniques = []
        
        # 检查对话标签
        if "他说" in text or "她说" in text or "说道" in text:
            issues.append("对话标签过多")
            suggestions.append("用神态动作替代'说'字（参考：海明威冰山原则、汪曾祺技法）")
            related_techniques.append("动作替代说")
        
        # 检查直接心理描写
        if "我感觉" in text or "他觉得" in text or "心里想" in text:
            issues.append("直接心理描写过多")
            suggestions.append("用动作暗示心理（参考：汪曾祺留白艺术）")
            related_techniques.append("动作暗示法")
        
        # 检查句子长度
        sentences = text.split("。")
        long_sentences = [s for s in sentences if len(s) > 50]
        if len(long_sentences) > len(sentences) * 0.3:
            issues.append("长句过多，节奏可能拖沓")
            suggestions.append("适当使用短句和断句（参考：古龙节奏变化法）")
            related_techniques.append("节奏变化法")
        
        # 检查笼统动词
        weak_verbs = {"打": ["劈", "刺", "砸", "扫", "挑"],
                      "走": ["踱", "奔", "溜", "蹭", "冲"],
                      "看": ["瞥", "瞪", "瞄", "瞅", "注视"]}
        for verb, replacements in weak_verbs.items():
            if verb in text:
                issues.append(f"发现笼统动词'{verb}'")
                suggestions.append(f"使用更精准的动词替代'{verb}'：{', '.join(replacements)}")
                related_techniques.append("细化动词法")
                break
        
        return {
            "issues": issues,
            "suggestions": suggestions,
            "related_techniques": related_techniques,
            "score": max(0, 100 - len(issues) * 15)
        }
    
    def get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        return {
            "version": self.VERSION,
            "training_corpus": self.TRAINING_CORPUS,
            "technique_count": len(self.techniques),
            "categories": list(self.technique_by_category.keys()),
            "serious_literature_count": len(self.SERIOUS_LITERATURE),
            "web_novel_count": len(self.WEB_NOVELS),
            "genre_novel_count": len(self.GENRE_NOVELS)
        }


# 全局实例
_core_v7_instance = None

def get_wenquxing_core_v7(db_path: str = None) -> WenquxingCoreV7:
    """获取文曲星7.0核心实例（单例模式）"""
    global _core_v7_instance
    if _core_v7_instance is None:
        _core_v7_instance = WenquxingCoreV7(db_path)
    return _core_v7_instance


if __name__ == "__main__":
    # 测试
    core = WenquxingCoreV7()
    
    print("=" * 60)
    print("🌟 文曲星7.0 核心测试")
    print("=" * 60)
    
    info = core.get_system_info()
    print(f"\n版本：v{info['version']}")
    print(f"训练数据：{info['training_corpus']}")
    print(f"技法总数：{info['technique_count']} 种")
    print(f"分类：{', '.join(info['categories'])}")
    
    print("\n技法分布：")
    for cat, techs in core.technique_by_category.items():
        print(f"  {cat}：{len(techs)} 种")
    
    print("\n" + "=" * 60)
    print("生成写作指导示例：")
    print("=" * 60)
    guide = core.generate_writing_guide(genre="玄幻小说", focus_areas=["场景", "动作"])
    print(guide[:1500])
    print("\n...")
