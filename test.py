"""
智能法律文档审核助手 - 使用示例
模拟多 Agent 协作完成合同审查、风险识别、语言优化与报告生成。
"""

import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum

# ------------------- 数据结构定义 -------------------
class RiskLevel(Enum):
    HIGH = "高"
    MEDIUM = "中"
    LOW = "低"

@dataclass
class Issue:
    """审查发现的问题"""
    clause_ref: str          # 条款引用
    description: str         # 问题描述
    risk_level: RiskLevel    # 风险等级
    suggestion: str          # 修改建议
    agent_source: str        # 发现问题的 Agent

@dataclass
class AuditReport:
    """审查报告"""
    document_name: str
    overall_risk: RiskLevel
    issues: List[Issue] = field(default_factory=list)
    summary: str = ""

# ------------------- 模拟文档解析模块 -------------------
class DocumentParser:
    """利用 NLP 技术解析法律文档，提取条款和关键要素"""

    @staticmethod
    def parse(text: str) -> Dict:
        """简单按条款序号分割，真实场景可使用 NLP 模型"""
        # 假设条款以 "第X条" 或数字标题开头
        clauses_raw = re.split(r'\n(?=第[一二三四五六七八九十\d]+条|\d+[\.\、])', text)
        clauses = {}
        for idx, clause in enumerate(clauses_raw, start=1):
            clause_title = f"条款{idx}"
            # 提取其中可能的时间、金额、责任主体等（简例）
            dates = re.findall(r'\d{4}年\d{1,2}月\d{1,2}日', clause)
            amounts = re.findall(r'\d+\.?\d*万元?', clause)
            parties = re.findall(r'[甲乙丙丁]方', clause)
            clauses[clause_title] = {
                "content": clause.strip(),
                "entities": {
                    "dates": dates,
                    "amounts": amounts,
                    "parties": list(set(parties))
                }
            }
        return clauses

# ------------------- 多 Agent 协同模块 -------------------
class ComplianceAgent:
    """合规性 Agent：检查法律条款是否符合地区/行业法规"""

    @staticmethod
    def review(clauses: Dict) -> List[Issue]:
        issues = []
        # 示例：检查数据隐私条款（假设必须有“个人信息保护”相关内容）
        privacy_keywords = ['个人信息', '隐私', '数据保护', '信息安全']
        found_privacy = False
        for clause_name, info in clauses.items():
            if any(kw in info["content"] for kw in privacy_keywords):
                found_privacy = True
                break
        if not found_privacy:
            issues.append(Issue(
                clause_ref="通用",
                description="合同中缺少个人信息保护/隐私条款，可能违反《个人信息保护法》。",
                risk_level=RiskLevel.HIGH,
                suggestion="增补专门的“数据保护与隐私”章节，明确数据收集、使用及第三方共享规范。",
                agent_source="合规性Agent"
            ))
        # 检查违约金是否超过法定上限（示例）
        for name, info in clauses.items():
            if '违约金' in info["content"]:
                # 简单正则匹配比例数值
                penalty_ratio = re.findall(r'(\d+)%', info["content"])
                for ratio in penalty_ratio:
                    if int(ratio) > 30:
                        issues.append(Issue(
                            clause_ref=name,
                            description=f"违约金比例高达{ratio}%，可能被法院认定为过高（通常以实际损失30%为限）。",
                            risk_level=RiskLevel.MEDIUM,
                            suggestion=f"建议将违约金比例调整至不超过实际损失的30%，当前可修改为适当固定金额。",
                            agent_source="合规性Agent"
                        ))
        return issues

class RiskAssessmentAgent:
    """风险评估 Agent：分析商业/法律风险"""

    @staticmethod
    def review(clauses: Dict) -> List[Issue]:
        issues = []
        for name, info in clauses.items():
            content = info["content"]
            # 检查责任豁免/无限责任条款
            if re.search(r'(不承担.*责任|免除.*责任|无限责任)', content):
                issues.append(Issue(
                    clause_ref=name,
                    description="检出可能显失公平的责任豁免或无限责任条款，存在履约争议风险。",
                    risk_level=RiskLevel.HIGH,
                    suggestion="明确责任限制范围，平衡双方权利义务，可引入“除故意或重大过失外”的除外项。",
                    agent_source="风险评估Agent"
                ))
            # 检查知识产权归属模糊
            if re.search(r'(知识产权|著作权|专利|商标)', content):
                if '归属' not in content and '归' not in content:
                    issues.append(Issue(
                        clause_ref=name,
                        description="涉及知识产权但未明确权利归属，可能引发后续产权纠纷。",
                        risk_level=RiskLevel.MEDIUM,
                        suggestion="明确约定知识产权归属及使用许可方式，避免默示许可争议。",
                        agent_source="风险评估Agent"
                    ))
            # 检测争议解决地点是否空白或对己方不利
            if '争议' in content and '解决' in content:
                if '管辖' not in content and '仲裁' not in content:
                    issues.append(Issue(
                        clause_ref=name,
                        description="争议解决条款未指定管辖法院或仲裁机构，导致维权路径不清晰。",
                        risk_level=RiskLevel.MEDIUM,
                        suggestion="补充约定由己方所在地法院管辖，或选择对己方便利的仲裁机构。",
                        agent_source="风险评估Agent"
                    ))
        return issues

class LanguageOptimizationAgent:
    """语言优化 Agent：提出更清晰、无歧义的表达建议"""

    @staticmethod
    def review(clauses: Dict) -> List[Issue]:
        issues = []
        vague_words = ['合理', '及时', '适当', '必要', '重大', '严重']
        for name, info in clauses.items():
            content = info["content"]
            for word in vague_words:
                # 查找模糊词汇并给出提示
                for m in re.finditer(word, content):
                    start = max(0, m.start()-5)
                    end = min(len(content), m.end()+10)
                    context = content[start:end].replace('\n', ' ')
                    issues.append(Issue(
                        clause_ref=name,
                        description=f"使用模糊词汇“{word}”，可能引发解释分歧。上下文：...{context}...",
                        risk_level=RiskLevel.LOW,
                        suggestion=f"将“{word}”具体化，例如明确时间、数量或可衡量的标准。",
                        agent_source="语言优化Agent"
                    ))
        return issues

# ------------------- 主流程：长链推理与协同 -------------------
class LegalDocAuditor:
    """法律文档审核助手总控"""

    def __init__(self, document_text: str, doc_name: str = "待审合同"):
        self.raw_text = document_text
        self.doc_name = doc_name
        self.parser = DocumentParser()
        self.clauses = {}
        self.agents = [
            ComplianceAgent(),
            RiskAssessmentAgent(),
            LanguageOptimizationAgent()
        ]

    def process(self) -> AuditReport:
        """执行完整审核流程"""
        # 1. 文档解析
        self.clauses = self.parser.parse(self.raw_text)
        # 2. 多 Agent 协同审查（依次执行，实际可并行）
        all_issues = []
        for agent in self.agents:
            all_issues.extend(agent.review(self.clauses))
        # 3. 长链推理：按条款聚合问题，去重与交叉验证（省略复杂推理，此处仅排序）
        all_issues.sort(key=lambda x: x.risk_level.value, reverse=True)
        # 4. 综合风险评估
        if any(i.risk_level == RiskLevel.HIGH for i in all_issues):
            overall = RiskLevel.HIGH
        elif any(i.risk_level == RiskLevel.MEDIUM for i in all_issues):
            overall = RiskLevel.MEDIUM
        else:
            overall = RiskLevel.LOW
        # 5. 生成报告摘要
        summary = (
            f"文档《{self.doc_name}》审核完毕，共发现{len(all_issues)}个问题。"
            f"高风险{sum(1 for i in all_issues if i.risk_level==RiskLevel.HIGH)}项，"
            f"中风险{sum(1 for i in all_issues if i.risk_level==RiskLevel.MEDIUM)}项，"
            f"低风险{sum(1 for i in all_issues if i.risk_level==RiskLevel.LOW)}项。"
            f"总体风险等级：{overall.value}。"
        )
        report = AuditReport(
            document_name=self.doc_name,
            overall_risk=overall,
            issues=all_issues,
            summary=summary
        )
        return report
