"""
matcher.py - Keyword matching and rule-based ISO mapping engine
Purpose: Find relevant controls WITHOUT calling LLM
This reduces memory usage and improves response time
Integrates with dataset processor, ISO mapper, and risk engine
"""

import json
import os
from typing import Dict, List, Tuple
from .iso_mapper import ISOMapper
from .risk_engine import RiskEngine
from .dataset_processor import AuditDatasetProcessor


class ComplianceMatcher:
    def __init__(self, kb_path: str = "knowledge_base"):
        """
        Initialize matcher with knowledge base and supporting modules
        """
        self.kb_path = kb_path
        self.kb = self._load_knowledge_base()
        self.iso_mapper = ISOMapper(kb_path)
        self.risk_engine = RiskEngine(kb_path)
        self.dataset_processor = None  # Lazy load on demand
        
        # Load industry data
        self.industry_ctqs = self._load_json('industry_ctqs.json')
        self.industries = list(self.industry_ctqs.get('industries', {}).keys())

    def _load_json(self, filename: str) -> Dict:
        """Load JSON knowledge base file"""
        try:
            path = os.path.join(self.kb_path, filename)
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {filename}: {e}")
            return {}

    def _load_knowledge_base(self) -> Dict:
        """Load main knowledge base"""
        return self._load_json('iso_data.json')

    def get_industry_ctqs(self, industry: str) -> List[str]:
        """Get CTQs for a specific industry"""
        industries = self.industry_ctqs.get('industries', {})
        if industry in industries:
            return industries[industry].get('ctqs', [])
        return []

    def get_available_industries(self) -> List[str]:
        """Get list of all available industries"""
        return self.industries

    def detect_severity(self, problem_text: str) -> str:
        """
        Detect severity level from problem description
        Delegates to risk engine
        """
        result = self.risk_engine.classify_severity(problem_text)
        return result.get('severity', 'Medium')

    def find_matching_risks(self, industry: str, problem_text: str) -> List[Dict]:
        """
        Find relevant risk mappings using keyword matching
        Returns list of matching risk mappings
        """
        # Try to find historical similar findings from dataset
        matches = []
        
        if self.dataset_processor is None:
            # Lazy load dataset processor
            try:
                csv_path = os.path.join(
                    os.path.dirname(os.path.dirname(self.kb_path)),
                    'datasets',
                    'audit_dataset.csv'
                )
                self.dataset_processor = AuditDatasetProcessor(csv_path)
            except Exception as e:
                print(f"Warning: Could not load dataset processor: {e}")
                self.dataset_processor = False  # Mark as failed

        # Get similar findings from dataset
        similar_findings = []
        if self.dataset_processor:
            similar_findings = self.dataset_processor.find_similar_findings(
                problem_text, limit=3
            )

        # Map to ISO frameworks
        for finding in similar_findings:
            iso_match = self.iso_mapper.map_finding_to_iso(finding['finding'])
            if iso_match:
                matches.append(iso_match)

        return matches

    def get_recommended_controls(self, iso_framework: str, iso_clause: str) -> List[str]:
        """Get recommended controls and actions"""
        return self.iso_mapper.get_relevant_recommendations(iso_clause)

    def generate_report_data(self, industry: str, problem: str) -> Dict:
        """
        Generate complete report data using rule-based matching
        This is the CORE function that runs WITHOUT LLM
        Returns: dict with all necessary report information
        """
        # Get industry CTQs
        ctqs = self.get_industry_ctqs(industry)
        
        # Detect severity
        severity = self.detect_severity(problem)
        
        # Get risk factors
        risk_factors = self.risk_engine.get_risk_factors(problem, industry)
        
        # Find matching risks
        matching_risks = self.find_matching_risks(industry, problem)
        
        # Find framework matches
        framework_match = self.iso_mapper.find_matching_framework(problem, industry)
        
        # Get recommendations
        recommendations = []
        if framework_match:
            recommendations = self.get_recommended_controls(
                framework_match.get('framework', ''),
                framework_match.get('clause', '')
            )
        
        return {
            'industry': industry,
            'problem': problem,
            'ctq': ctqs,
            'severity': severity,
            'risk_factors': risk_factors,
            'frameworks': {
                framework_match.get('framework', 'ISO 27001'): {
                    'clause': framework_match.get('clause', 'A.5'),
                    'title': framework_match.get('title', ''),
                    'category': framework_match.get('category', ''),
                    'controls': framework_match.get('controls', []),
                    'severity': severity
                }
            } if framework_match else {},
            'recommendations': recommendations[:5],  # Limit to top 5
            'matching_risks': matching_risks
        }


if __name__ == "__main__":
    # Quick test
    matcher = ComplianceMatcher()

    # Test industry CTQs
    print("Healthcare CTQs:", matcher.get_industry_ctqs("Healthcare"))

    # Test severity detection
    print("Severity (critical):", matcher.detect_severity("critical data breach"))
    print("Severity (medium):", matcher.detect_severity("missing documentation"))

    # Test full report generation
    report = matcher.generate_report_data(
        "Finance", "Employees sharing passwords for system access"
    )
    print("\nReport Data:")
    print(json.dumps(report, indent=2))



if __name__ == "__main__":
    # Quick test
    matcher = ComplianceMatcher()

    # Test industry CTQs
    print("Healthcare CTQs:", matcher.get_industry_ctqs("Healthcare"))

    # Test severity detection
    print("Severity (critical):", matcher.detect_severity("critical data breach"))
    print("Severity (medium):", matcher.detect_severity("missing documentation"))

    # Test risk matching
    risks = matcher.find_matching_risks(
        "Healthcare", "Employees sharing passwords for system access"
    )
    print(f"\nFound {len(risks)} matching risks")

    # Test full report generation
    report = matcher.generate_report_data(
        "Healthcare", "Employees sharing passwords for system access"
    )
    print("\nReport Data:")
    print(json.dumps(report, indent=2))
