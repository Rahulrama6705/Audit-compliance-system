"""
prompt_builder.py - Build short, focused prompts for LLM
Purpose: Generate professional explanations and recommendations
Keep prompts minimal to reduce token usage and memory
"""

from typing import Dict, List


class PromptBuilder:
    def __init__(self):
        """Initialize prompt builder with templates"""
        pass

    def build_recommendation_prompt(
        self,
        industry: str,
        problem: str,
        ctq_list: List[str],
        frameworks: Dict,
        severity: str,
    ) -> str:
        """
        Build a focused prompt for generating professional recommendations
        Keep it short: ~200 tokens max
        LLM should only explain and elaborate, not do all the reasoning
        """
        framework_str = ", ".join(frameworks.keys()) if frameworks else "ISO 27001"
        ctq_str = ", ".join(ctq_list[:3])  # Limit to top 3 CTQs

        prompt = f"""You are a compliance expert. Provide a brief professional summary.

Industry: {industry}
Issue: {problem}
Severity: {severity}
Frameworks: {framework_str}
Critical Factors: {ctq_str}

Provide ONLY:
1. One-line issue summary
2. Why this matters (1-2 sentences)
3. Key business impact

Be concise and professional. No explanations needed."""

        return prompt

    def build_remediation_prompt(
        self, frameworks: Dict, severity: str, industry: str
    ) -> str:
        """
        Build prompt for detailed remediation guidance
        LLM elaborates on pre-defined recommendations
        """
        framework_list = "\n".join(
            [
                f"  - {fw}: {frameworks[fw].get('clause', 'N/A')}"
                for fw in frameworks.keys()
            ]
        )

        prompt = f"""You are a compliance expert. Provide implementation guidance.

Severity Level: {severity}
Industry: {industry}
Applicable Frameworks:
{framework_list}

Your task:
1. Explain why this severity level matters
2. Suggest priority order for fixes
3. Note any quick wins (easy/fast to implement)

Keep response concise (200 words max). Use bullet points."""

        return prompt

    def build_summary_prompt(
        self, industry: str, problem: str, severity: str
    ) -> str:
        """
        Build prompt for executive summary
        """
        prompt = f"""You are a compliance expert. Write an executive summary.

Industry: {industry}
Issue: {problem}
Severity: {severity}

Provide:
1. Issue overview (1 sentence)
2. Risk if not addressed (1 sentence)
3. Recommended action (1 sentence)

Be precise and professional."""

        return prompt

    def format_report_output(
        self,
        industry: str,
        problem: str,
        ctq_list: List[str],
        severity: str,
        frameworks: Dict,
        recommendations: List[str],
        llm_summary: str = "",
    ) -> str:
        """
        Format the complete report output for display
        Combines rule-based data with LLM elaboration
        """
        output = f"""
╔════════════════════════════════════════════════════════════════╗
║           COMPLIANCE AUDIT REPORT - ISO FRAMEWORK              ║
╚════════════════════════════════════════════════════════════════╝

AUDIT DETAILS
─────────────────────────────────────────────────────────────────
Industry:        {industry}
Problem/Risk:    {problem}
Severity:        {severity}

CRITICAL TO QUALITY (CTQ) FACTORS
─────────────────────────────────────────────────────────────────
"""
        for i, ctq in enumerate(ctq_list[:5], 1):
            output += f"{i}. {ctq}\n"

        output += "\nAPPLICABLE FRAMEWORKS & CLAUSES\n"
        output += "─────────────────────────────────────────────────────────────────\n"

        for framework_name, details in frameworks.items():
            output += f"\n{framework_name}\n"
            output += f"  Clause: {details.get('clause', 'N/A')}\n"
            if details.get("subclauses"):
                for subclause in details["subclauses"][:3]:  # Limit to 3
                    output += f"    • {subclause}\n"

        output += "\nKEY RECOMMENDATIONS\n"
        output += "─────────────────────────────────────────────────────────────────\n"

        # Use provided recommendations or generate from frameworks
        recs = recommendations
        if not recs and frameworks:
            first_fw = list(frameworks.values())[0]
            recs = first_fw.get("recommendations", [])[:5]

        for i, rec in enumerate(recs[:5], 1):
            output += f"{i}. {rec}\n"

        if llm_summary:
            output += "\nADDITIONAL PROFESSIONAL GUIDANCE\n"
            output += "─────────────────────────────────────────────────────────────────\n"
            output += llm_summary + "\n"

        output += "\n" + "═" * 65 + "\n"
        output += "Report generated using offline AI compliance system\n"
        output += "For detailed implementation: Consult your compliance officer\n"
        output += "═" * 65 + "\n"

        return output


if __name__ == "__main__":
    # Quick test
    builder = PromptBuilder()

    # Test prompt generation
    prompt1 = builder.build_recommendation_prompt(
        industry="Healthcare",
        problem="Password sharing among employees",
        ctq_list=["Secure Access Control", "Audit Traceability"],
        frameworks={"ISO 27001": {"clause": "A.9"}},
        severity="High",
    )
    print("Recommendation Prompt:")
    print(prompt1)
    print("\n" + "=" * 50 + "\n")

    # Test report formatting
    report = builder.format_report_output(
        industry="Healthcare",
        problem="Password sharing",
        ctq_list=["Secure Access Control", "Data Protection"],
        severity="High",
        frameworks={
            "ISO 27001": {
                "clause": "A.9 Access Control",
                "subclauses": ["A.9.1", "A.9.2"],
                "recommendations": ["Implement MFA", "Enforce password rotation"],
            }
        },
        recommendations=["Implement MFA", "Use password manager"],
        llm_summary="This is a critical security risk that needs immediate attention.",
    )
    print("Formatted Report:")
    print(report)
