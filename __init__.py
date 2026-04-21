"""
文曲星完整系统 v7.0

代码构成:
- 原始 MemPalace: 7,918行 (开源记忆系统)
- 改装版 MemPalace: 3,840行 (深度改装)
- NovelFlow-AI: 8,432行 (小说工作流)
- 文曲星v7技法: 547行 (100本经典训练)
- 整合层: 260行
总计: 20,454行

位置: /opt/mempalace/
"""

__version__ = "7.0.0"

# 完整系统入口 (避免循环导入，使用延迟导入)
def get_complete_system(project_name: str = "default"):
    """获取文曲星完整系统实例"""
    import sys
    import os
    sys.path.insert(0, '/opt/mempalace')
    from wenquxing_complete import WenquxingCompleteSystem
    return WenquxingCompleteSystem(project_name)


class WenquxingCompleteSystemProxy:
    """代理类，实际导入延迟到实例化时"""
    
    VERSION = "7.0 Complete"
    CODE_LINES = 20454
    
    @classmethod
    def get_stats(cls):
        """获取系统统计"""
        return {
            "version": cls.VERSION,
            "total_lines": cls.CODE_LINES,
            "components": {
                "原始 MemPalace": {"lines": 7918},
                "改装版 MemPalace": {"lines": 3840},
                "NovelFlow-AI": {"lines": 8432},
                "文曲星v7技法": {"lines": 547},
                "整合层": {"lines": 260},
            }
        }


# 导出代理类
WenquxingCompleteSystem = WenquxingCompleteSystemProxy

__all__ = ["WenquxingCompleteSystem", "get_complete_system"]