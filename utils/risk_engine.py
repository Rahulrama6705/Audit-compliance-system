"""
risk_engine.py - Analyze and classify risk severity
Purpose: Determine risk severity based on keywords and patterns
"""

import json
import os
from typing import Dict, List, Tuple


class RiskEngine:
    def __init__(self, kb_path: str = "knowledge_base"):
        """Initialize risk engine with severity levels"""
        self.kb_path = kb_path
        self.severity_levels = self._load_json('severity_levels.json')
        self.severity_keywords = self.severity_levels.get('severity_keywords', {})

    def _load_json(self, filename: str) -> Dict:
        """Load JSON knowledge base file"""
        try:
            path = os.path.join(self.kb_path, filename)
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {filename}: {e}")
            return {}

    def classify_severity(self, problem_text: str, finding_type: str = "") -> Dict:
        """
        Classify risk severity based on keywords and patterns
        Returns severity level and reasoning
        """
        problem_lower = problem_text.lower()
        severity_scores = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}

        # Score based on keywords
        for severity, keywords in self.severity_keywords.items():
            for keyword in keywords:
                if keyword.lower() in problem_lower:
                    severity_scores[severity] += 1

        # Determine primary severity
        if severity_scores['Critical'] > 0:
            primary_severity = 'Critical'
        elif severity_scores['High'] > 0:
            primary_severity = 'High'
        elif severity_scores['Medium'] > 0:
            primary_severity = 'Medium'
        else:
            primary_severity = 'Low'

        # Get severity details
        severity_data = self.severity_levels.get('severity_levels', {}).get(primary_severity, {})

        return {
            'severity': primary_severity,
            'level': severity_data.get('level', 4),
            'score': severity_data.get('score', 3.0),
            'description': severity_data.get('description', ''),
            'response_time': severity_data.get('response_time', ''),
            'indicators': severity_data.get('indicators', []),
            'color': severity_data.get('color', '#FFCC00'),
            'keyword_matches': severity_scores
        }

    def get_risk_factors(self, problem_text: str, department: str = "") -> List[str]:
        """Identify specific risk factors"""
        factors = []
        problem_lower = problem_text.lower()

        # Map keywords to risk factors
        risk_factor_mapping = {
            'password': 'Weak authentication',
            'encrypt': 'Encryption missing',
            'backup': 'Insufficient backup/recovery',
            'monitor': 'Inadequate monitoring',
            'access': 'Access control issues',
            'fraud': 'Fraudulent activity',
            'compliance': 'Non-compliance',
            'vendor': 'Supplier risk',
            'training': 'Insufficient training',
            'incident': 'Incident handling gap',
            'change': 'Change management weakness',
            'documentation': 'Poor documentation',
            'key management': 'Cryptography key issues'
        }

        for keyword, factor in risk_factor_mapping.items():
            if keyword in problem_lower:
                factors.append(factor)

        return factors if factors else ['General control weakness']

    def calculate_risk_score(self, severity: str, impact: int = 5, 
                            likelihood: int = 5) -> float:
        """
        Calculate overall risk score
        Risk Score = Severity Level * (Impact * Likelihood / 25)
        """
        severity_scores = {
            'Critical': 9.0,
            'High': 7.0,
            'Medium': 5.0,
            'Low': 3.0
        }

        base_score = severity_scores.get(severity, 5.0)
        adjusted_score = base_score * (impact * likelihood / 25)
        
        return min(10.0, max(1.0, adjusted_score))  # Clamp between 1-10

    def recommend_control_priority(self, severity: str, finding_type: str = "") -> str:
        """Recommend remediation priority"""
        priority_map = {
            'Critical': 'IMMEDIATE (0-4 hours)',
            'High': 'URGENT (within 24 hours)',
            'Medium': 'SCHEDULED (1-2 weeks)',
            'Low': 'PLANNED (within 1 month)'
        }
        return priority_map.get(severity, 'SCHEDULED (1-2 weeks)')

    def get_risk_metrics(self) -> Dict:
        """Get current risk metrics"""
        return {
            'severity_levels': list(self.severity_levels.get('severity_levels', {}).keys()),
            'risk_factors': [
                'Weak authentication',
                'Encryption missing',
                'Insufficient backup',
                'Inadequate monitoring',
                'Access control issues',
                'Fraudulent activity',
                'Non-compliance',
                'Supplier risk',
                'Insufficient training',
                'Incident handling gap'
            ],
            'severity_scale': {
                'Critical': 'Immediate risk to operations',
                'High': 'Significant risk requiring urgent attention',
                'Medium': 'Moderate risk needing attention',
                'Low': 'Minor risk, can be addressed in routine maintenance'
            }
        }


if __name__ == "__main__":
    # Test the risk engine
    engine = RiskEngine()
    
    # Test severity classification
    print("=== Severity Classification ===")
    result = engine.classify_severity(
        "Employees sharing passwords without MFA for database access"
    )
    print(f"Severity: {result['severity']}")
    print(f"Description: {result['description']}")
    print(f"Response Time: {result['response_time']}\n")
    
    # Test risk factors
    print("=== Risk Factors ===")
    factors = engine.get_risk_factors("Missing encryption on sensitive data")
    for factor in factors:
        print(f"  - {factor}\n")
    
    # Test risk score
    print("=== Risk Score ===")
    score = engine.calculate_risk_score('High', impact=8, likelihood=7)
    print(f"Risk Score: {score:.2f}/10\n")
    
    # Test priority
    print("=== Remediation Priority ===")
    priority = engine.recommend_control_priority('Critical')
    print(f"Priority: {priority}")
