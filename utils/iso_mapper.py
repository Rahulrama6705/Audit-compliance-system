"""
iso_mapper.py - Map audit findings to ISO frameworks
Purpose: Match findings to ISO 27001 and ISO 9001 clauses
"""

import json
import os
from typing import Dict, List, Tuple


class ISOMapper:
    def __init__(self, kb_path: str = "knowledge_base"):
        """Initialize with knowledge base path"""
        self.kb_path = kb_path
        self.iso_mappings = self._load_json('iso_mappings.json')
        self.risk_patterns = self._load_json('risk_patterns.json')
        self.recommendations = self._load_json('recommendations.json')
        self.dept_mappings = self._load_json('department_risk_mapping.json')

    def _load_json(self, filename: str) -> Dict:
        """Load JSON knowledge base file"""
        try:
            path = os.path.join(self.kb_path, filename)
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {filename}: {e}")
            return {}

    def find_matching_framework(self, problem_text: str, department: str = "") -> Dict:
        """
        Find the most relevant ISO framework for a problem
        Uses keyword matching against ISO control keywords
        """
        problem_lower = problem_text.lower()
        matches = []

        # Get all ISO frameworks
        for framework_name, framework_data in self.iso_mappings.get('iso_frameworks', {}).items():
            for category_name, category_data in framework_data.get('categories', {}).items():
                keywords = category_data.get('keywords', [])
                clause = category_data.get('clause', '')
                
                # Count keyword matches
                matched_keywords = sum(1 for kw in keywords if kw in problem_lower)
                
                if matched_keywords > 0:
                    matches.append({
                        'framework': framework_name,
                        'category': category_name,
                        'clause': clause,
                        'title': category_data.get('title', ''),
                        'controls': category_data.get('controls', []),
                        'match_score': matched_keywords / len(keywords)
                    })

        # Sort by match score
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        return matches[0] if matches else {}

    def get_relevant_recommendations(self, iso_clause: str) -> List[str]:
        """Get recommendations for a specific ISO clause"""
        for rec_key, rec_data in self.recommendations.get('recommendations', {}).items():
            if iso_clause in rec_data.get('iso_clause', ''):
                return rec_data.get('recommendations', [])
        return []

    def map_finding_to_iso(self, finding_type: str) -> Dict:
        """
        Map audit finding type to ISO framework
        Example: "Non-compliance" -> ISO 27001, A.5
        """
        risk_patterns = self.risk_patterns.get('audit_findings', {})
        
        if finding_type in risk_patterns:
            pattern = risk_patterns[finding_type]
            iso_mapping = pattern.get('iso_mapping', {})
            
            return {
                'finding_type': finding_type,
                'description': pattern.get('description', ''),
                'frameworks': iso_mapping.get('frameworks', []),
                'clauses': iso_mapping.get('clauses', []),
                'severity': iso_mapping.get('severity', 'Medium'),
                'keywords': iso_mapping.get('keywords', []),
                'common_causes': pattern.get('common_causes', []),
                'recommendations': pattern.get('recommendations', [])
            }
        
        return {}

    def get_control_details(self, framework: str, clause: str) -> Dict:
        """Get detailed information about a specific ISO control"""
        frameworks = self.iso_mappings.get('iso_frameworks', {})
        
        if framework in frameworks:
            framework_data = frameworks[framework]
            
            # Find category with matching clause
            for category_name, category_data in framework_data.get('categories', {}).items():
                if category_data.get('clause') == clause:
                    return {
                        'framework': framework,
                        'clause': clause,
                        'category': category_name,
                        'title': category_data.get('title', ''),
                        'controls': category_data.get('controls', []),
                        'keywords': category_data.get('keywords', [])
                    }
        
        return {}

    def find_related_controls(self, primary_clause: str) -> List[Dict]:
        """Find related controls to strengthen compliance"""
        related = []
        
        for framework_name, framework_data in self.iso_mappings.get('iso_frameworks', {}).items():
            for category_name, category_data in framework_data.get('categories', {}).items():
                clause = category_data.get('clause', '')
                
                # Include related controls
                if clause != primary_clause and clause.startswith(primary_clause.split()[0]):
                    related.append({
                        'framework': framework_name,
                        'clause': clause,
                        'title': category_data.get('title', ''),
                        'controls': category_data.get('controls', [])
                    })
        
        return related


if __name__ == "__main__":
    # Test the mapper
    mapper = ISOMapper()
    
    # Test framework matching
    print("=== Framework Matching ===")
    framework = mapper.find_matching_framework("password authentication control")
    print(f"Framework: {framework}")
    
    # Test finding mapping
    print("\n=== Finding Mapping ===")
    finding = mapper.map_finding_to_iso("Non-compliance")
    print(f"Finding: {finding}")
    
    # Test recommendations
    print("\n=== Recommendations ===")
    recs = mapper.get_relevant_recommendations("A.9")
    for rec in recs[:3]:
        print(f"  - {rec}")
