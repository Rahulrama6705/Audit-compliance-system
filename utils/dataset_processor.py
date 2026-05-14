"""
dataset_processor.py - Process and load audit datasets
Purpose: Load and process audit finding and risk datasets into memory
This module handles the raw data from audit_dataset.csv and supplier_risk.csv
"""

import csv
import json
from typing import List, Dict, Tuple
from collections import Counter


class AuditDatasetProcessor:
    def __init__(self, audit_csv_path: str):
        """Initialize with path to audit dataset CSV"""
        self.audit_csv_path = audit_csv_path
        self.audit_data = []
        self.load_audit_data()

    def load_audit_data(self):
        """Load audit findings from CSV"""
        try:
            with open(self.audit_csv_path, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.audit_data.append({
                        'audit_id': row.get('Audit_ID'),
                        'department': row.get('Department', '').lower(),
                        'finding': row.get('Audit_Finding', '').lower(),
                        'risk_level': row.get('Risk_Level', 'Medium'),
                        'date': row.get('Audit_Date')
                    })
            print(f"✓ Loaded {len(self.audit_data)} audit records")
        except Exception as e:
            print(f"Error loading audit data: {e}")
            self.audit_data = []

    def find_similar_findings(self, problem_text: str, limit: int = 5) -> List[Dict]:
        """
        Find similar audit findings from historical data
        Uses keyword matching from problem description
        """
        problem_keywords = problem_text.lower().split()
        matches = []

        for record in self.audit_data:
            finding = record['finding']
            # Count matching keywords
            matching_count = sum(1 for keyword in problem_keywords 
                               if keyword in finding)
            
            if matching_count > 0:
                matches.append({
                    'finding': record['finding'],
                    'department': record['department'],
                    'risk_level': record['risk_level'],
                    'match_score': matching_count / len(problem_keywords),
                    'date': record['date']
                })

        # Sort by match score and return top results
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        return matches[:limit]

    def get_department_risks(self, department: str) -> Dict:
        """Get risk patterns for a specific department"""
        dept_data = [r for r in self.audit_data if r['department'] == department.lower()]
        
        if not dept_data:
            return {}

        # Count risk levels and findings
        risk_counts = Counter(r['risk_level'] for r in dept_data)
        finding_counts = Counter(r['finding'] for r in dept_data)

        return {
            'department': department,
            'total_findings': len(dept_data),
            'risk_distribution': dict(risk_counts),
            'top_findings': dict(finding_counts.most_common(5)),
            'high_risk_rate': risk_counts.get('High', 0) + risk_counts.get('Critical', 0)
        }

    def get_risk_statistics(self) -> Dict:
        """Get overall risk statistics from dataset"""
        risk_counts = Counter(r['risk_level'] for r in self.audit_data)
        finding_counts = Counter(r['finding'] for r in self.audit_data)
        dept_counts = Counter(r['department'] for r in self.audit_data)

        return {
            'total_audits': len(self.audit_data),
            'risk_distribution': dict(risk_counts),
            'top_findings': dict(finding_counts.most_common(10)),
            'departments': dict(dept_counts),
            'critical_count': risk_counts.get('Critical', 0),
            'high_count': risk_counts.get('High', 0)
        }

    def export_to_json(self, output_path: str):
        """Export loaded data to JSON for faster processing"""
        try:
            with open(output_path, 'w') as f:
                json.dump(self.audit_data, f, indent=2)
            print(f"✓ Exported audit data to {output_path}")
        except Exception as e:
            print(f"Error exporting data: {e}")


if __name__ == "__main__":
    # Quick test
    processor = AuditDatasetProcessor(
        '/Users/rahulrama/Desktop/Audit-compliance-system/datasets/audit_dataset.csv'
    )
    
    # Get statistics
    print("\nAudit Statistics:")
    stats = processor.get_risk_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Test finding similar items
    print("\nSimilar findings for 'password access':")
    matches = processor.find_similar_findings("password access control")
    for match in matches:
        print(f"  - {match['finding']} ({match['risk_level']})")
    
    # Get department risks
    print("\nOperations department risks:")
    ops_risks = processor.get_department_risks("Operations")
    print(f"  {ops_risks}")
