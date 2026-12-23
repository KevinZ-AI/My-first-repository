# 方法依据与适用边界

以下是 2026-12-23 对公开社区、学术指导和开源工程资料的定向调研。它们是形成工作流的参考，不是对所有论坛的穷尽检索，也不代表所有用户的意见。不要将社区经验包装成严格实验结论。

## 社区实践

- Reddit /r/powerpoint：讨论制作难度及实操方法，强调先理顺故事、单页聚焦、标题表达观点。https://www.reddit.com/r/powerpoint/comments/1sadhef
- Reddit /r/consulting：咨询人员强调先拼接每页核心标题，检验整个故事，再去设计版式。https://www.reddit.com/r/consulting/comments/1p5o6jj/what_are_your_top_3_tips_for_creating_an/
- Reddit /r/FPandA：财务汇报侧重领导关切、对数据的分析与解释，而不是在旁边重复报表数值。https://www.reddit.com/r/FPandA/comments/1cpnyiq
- Reddit /r/powerpoint：区分供人阅读的报告与现场讲述型幻灯片，信息密度要与用途一致。https://www.reddit.com/r/powerpoint/comments/1n89qco/making_slides_with_too_much_information/
- V2EX：开发者反馈生成快并不意味着易修改，强调灵活排版与持续编辑；帖子为开发者自述，不是独立性能测试。https://www.v2ex.com/t/1208615

## 学术/专业方法

- Penn State Assertion-Evidence：以明确的主张组织信息、用视觉证据支撑主张，并把次要细节放在备注；适合技术/科学演示，按商业和独立阅读场景适配，而非机械禁止所有项目符号。https://writing.engr.psu.edu/assertion_evidence_EA.html
- Penn State Slide Research：站点摘要所述对技术幻灯片设计的研究表明，主张–证据结构在该研究中改善了理解和记忆；不能推出对所有演示和所有受众的普遍因果结论。https://writing.engr.psu.edu/research.html

## 工程实践

- Anthropic 公开 PPTX Skill：在首轮渲染后逐页审视并修复裁切、重叠、脚注碰撞、模板残留等。https://github.com/anthropics/skills/blob/main/skills/pptx/SKILL.md
- JetBrains 公开 slides Skill：编辑性、明确字体、稳定布局、渲染与验证工具。https://github.com/JetBrains/skills/blob/main/slides/SKILL.md
- Letta 工具参考：使用重叠/越界检查、字体检查与全稿 montage 辅助人工审视。https://github.com/letta-ai/skills/blob/main/tools/slides/references/pptxgenjs-helpers.md

本技能将上述原则综合为平台无关的策划–设计–构建–验收流程。实际文件制作以当前环境原生演示技能规定为准，不盲目照搬任何第三方工具链。
