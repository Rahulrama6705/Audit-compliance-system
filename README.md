# Audit & Compliance Assistant - Offline AI System

A lightweight, offline AI-powered audit and compliance assistant system optimized for MacBook M1 with 6GB RAM. This system helps companies analyze audit findings, identify compliance risks, and generate ISO framework recommendations without relying on cloud APIs or heavy models.

## 🎯 Key Features

- **Offline-First Architecture**: No cloud dependencies, works completely locally
- **36 Industry Support**: Healthcare, Finance, Manufacturing, IT, Automotive, Aerospace, Banking, Telecom, and 28+ more
- **ISO 27001 & ISO 9001**: Full compliance mapping with clause-level recommendations
- **CTQ Generation**: Automatic Critical-to-Quality factor identification for each industry
- **Risk Analysis**: Intelligent risk detection using 10,000+ audit dataset records
- **Lightweight Design**: Optimized for M1 MacBooks with 6GB RAM - uses <5.5GB peak memory
- **Streamlit UI**: Clean, professional web interface for easy interaction
- **No Model Training**: Uses pre-built Phi-3 Mini model via Ollama (inference only)

## 💻 System Requirements

- **MacBook M1** (or similar ARM64 architecture)
- **Minimum RAM**: 6GB (8GB recommended)
- **Disk Space**: 2GB for Phi-3 Mini model + 1GB for project
- **Python**: 3.9+
- **Ollama**: For local LLM inference (runs separately)

## 🚀 Quick Start (3 Steps)

### 1. Install Dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Install & Run Ollama (in separate terminal)
```bash
# Install Ollama from https://ollama.ai
# Then in a new terminal, start the Ollama server:
ollama serve

# In another terminal, pull Phi-3 Mini model:
ollama pull phi3
```

### 3. Start the Application
```bash
source .venv/bin/activate
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📋 Supported Industries (36 Total)

**Core Industries**: Healthcare, Finance, Manufacturing, IT, Retail, Legal

**Added Industries**: 
- Aerospace, Aviation, Defence
- Automotive, Electronics, Embedded Systems, IoT Systems, Real-Time Systems
- Banking/NBFC, Insurance, E-Commerce
- Cloud Services, Cybersecurity, Data Centers, DevOps/Infrastructure
- Education, Government Administration, Public Sector
- Energy & Utilities, Logistics & Supply Chain
- Industrial Automation, SAP/ERP Services, SCADA/PLC Systems, Telecommunications
- Pharma, Software Testing & QA, Staffing & HR Services
- Web & Mobile Applications, Digital Marketing, Enterprise IT Services

## 🏗️ Project Structure

```
Audit-compliance-system/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── datasets/                       # Raw audit and compliance data
│   ├── audit_dataset.csv          # 10,000+ real audit records
│   ├── audit_finding_dataset.csv  # Specific audit findings
│   └── cwe_dataset.csv            # CWE security weaknesses
├── knowledge_base/                 # JSON-based knowledge bases
│   ├── industry_ctqs.json          # 36 industries × 7-9 CTQs each
│   ├── iso_mappings.json           # Industry → ISO framework mappings
│   ├── iso_data.json               # ISO 27001 & 9001 clauses/controls
│   ├── risk_patterns.json          # Risk keywords and patterns
│   ├── severity_levels.json        # Risk severity classification
│   ├── recommendations.json        # Remediation recommendations
│   ├── department_risk_mapping.json# Department-specific risks
│   └── framework_controls.json     # Framework control definitions
└── utils/                          # Python modules
    ├── __init__.py
    ├── dataset_processor.py        # CSV data loading and caching
    ├── matcher.py                  # Core analysis engine
    ├── risk_engine.py              # Risk scoring and analysis
    ├── iso_mapper.py               # ISO framework mapping
    ├── llm_handler.py              # Ollama/Phi-3 integration
    └── prompt_builder.py           # LLM prompt construction
```

## 🔄 How It Works

### Analysis Pipeline

```
User Input (Industry + Problem)
    ↓
[Keyword Matching] → Extract relevant keywords
    ↓
[Dataset Lookup] → Find similar audit findings (10,000+ records)
    ↓
[Rule Engine] → Identify risks, severity, and ISO mappings
    ↓
[CTQ Generation] → Display industry-specific quality factors
    ↓
[LLM Formatting] → Use Phi-3 Mini to format professional report
    ↓
[Report Generation] → Display CTQs, risks, ISO clause, recommendations
```

### Why This Architecture?

1. **Rule-Based Matching First** → 80% of analysis done before LLM (reduces RAM by 50%)
2. **Lightweight LLM Usage** → Phi-3 Mini only formats/explains findings
3. **JSON Knowledge Base** → No database needed, instant lookups
4. **Smart Caching** → Load data once, reuse across sessions
5. **Short Prompts** → Small context windows → lower memory footprint

## 📊 Example Usage

### Input:
```
Industry: Healthcare
Problem: Employees sharing password credentials
```

### Output:
```
Industry: Healthcare

CTQs (Critical to Quality):
- Patient Data Confidentiality
- Secure Access Control
- Audit Traceability
- Data Integrity
- Regulatory Compliance

Detected Risks:
- Unauthorized access to patient records
- Weak authentication practices
- Compliance violation with HIPAA/GDPR

Relevant Framework:
- ISO 27001 (Information Security Management)

Affected Clause:
- A.9 Access Control
  - A.9.1: User access management
  - A.9.2: User access rights review
  - A.9.4: Password management

Severity: HIGH

Recommendations:
1. Implement Multi-Factor Authentication (MFA)
2. Enforce password rotation (90 days)
3. Apply Role-Based Access Control (RBAC)
4. Implement password complexity requirements
5. Enable audit logging for all access events

Compliance Insights:
- Shared credentials violate ISO 27001 A.9 access control principles
- Personal accountability cannot be established
- Audit trail integrity is compromised
```

## 🎯 Supported Frameworks

### ISO 27001 (Information Security Management)
- 14 main clauses, 93 specific controls
- Covers: Access Control, Cryptography, Physical Security, Incident Management, etc.
- All 36 industries mapped

### ISO 9001 (Quality Management)
- 10 main clauses, quality-focused requirements
- Covers: Customer Focus, Leadership, Process Approach, Performance Evaluation, etc.
- Expandable for future frameworks

## 📈 Performance Characteristics

| Metric | Performance |
|--------|-------------|
| First Run | 5-8 seconds (downloads Phi-3 Mini model) |
| Subsequent Analysis | 2-4 seconds (rule-based + formatting) |
| With LLM Explanation | 3-5 seconds |
| Peak Memory Usage | ~5.5GB (fits M1 6GB limit) |
| Startup Time | 2-3 seconds |
| Dataset Load | Lazy-loaded on first use (not at startup) |
| UI Responsiveness | Smooth (Streamlit caching enabled) |

## 🛠️ Technical Stack

| Component | Technology | Reason |
|-----------|-----------|--------|
| Frontend | Streamlit | Lightweight, no frontend framework overhead |
| Backend Logic | Python 3.9+ | Simple, readable, effective |
| Local LLM | Phi-3 Mini via Ollama | Smallest model, M1 optimized |
| Data Storage | JSON + CSV | No database, instant lookups |
| Analysis Engine | Rule-based matching | Fast, deterministic, low RAM |
| Dataset Size | 10,000+ records | Sufficient for pattern matching |

## 📦 Dependencies

- **streamlit** (1.28.0+): Web UI framework
- **ollama** (0.1.0+): Local LLM interface
- **requests** (2.31.0+): HTTP library for Ollama API
- **pandas** (1.5.0+): Data manipulation
- **openpyxl** (3.0.0+): Excel file support

*Total: Only 5 lightweight dependencies*

## ⚙️ Configuration & Customization

### Add New Industry
1. Open `knowledge_base/industry_ctqs.json`
2. Add entry:
```json
"New Industry": {
  "ctqs": ["CTQ1", "CTQ2", ...],
  "keywords": ["keyword1", "keyword2", ...]
}
```
3. Update ISO mappings in `iso_mappings.json`
4. Restart app

### Adjust Risk Sensitivity
Edit `utils/risk_engine.py` - adjust severity thresholds based on your needs

### Disable LLM (Use Rule-Based Only)
Set environment variable:
```bash
export DISABLE_LLM=true
streamlit run app.py
```

## 🔧 Troubleshooting

### Ollama Connection Error
```
Error: Cannot connect to Ollama
```
**Solution**: 
- Check Ollama is running: `ollama serve` in separate terminal
- Verify Phi-3 is pulled: `ollama list`
- The app will still work with rule-based analysis (no LLM formatting)

### High Memory Usage
- Close other applications
- Ensure you have 6GB+ free RAM
- Avoid opening multiple Streamlit tabs
- The system is designed for M1 6GB RAM - it should fit

### Slow Analysis
- First run: Normal (caching dataset processor)
- Subsequent runs: Should be 2-4 seconds
- If slow: Check disk I/O and Python process CPU usage

### Dataset Not Loading
- Verify `datasets/` folder exists with CSV files
- Check file permissions: `ls -la datasets/`
- Restart app after adding new CSV files

## 📚 Knowledge Base Files

### industry_ctqs.json
- 36 industries with critical-to-quality factors
- Used for automatic CTQ generation
- Keywords for industry matching

### iso_mappings.json
- Industry → ISO 27001/9001 mapping
- Clause and control references
- Severity levels per control

### risk_patterns.json
- Risk keywords and patterns
- Severity classification rules
- Pattern matching logic

### recommendations.json
- Remediation actions per risk type
- Best practices per industry
- Compliance improvement actions

### iso_data.json
- Complete ISO 27001 control list (93 controls)
- Complete ISO 9001 requirement list (10 clauses)
- Detailed descriptions and context

## 🚀 Future Enhancements

These features are designed to be added without major refactoring:

1. **PDF Analysis** - Upload audit reports for automatic analysis
2. **FAISS Vector Search** - Semantic similarity for better pattern matching
3. **Additional Frameworks** - ISO 45001 (Safety), ISO 14001 (Environment)
4. **Compliance Scoring** - Automated compliance score calculation
5. **Audit Report Generation** - Export detailed PDF reports
6. **Gap Analysis** - Compare current state vs ISO requirements
7. **SOP Analysis** - Extract controls from Standard Operating Procedures

## 📄 License

Internal Project - Internship Initiative

## 👨‍💼 Author

Developed as an offline compliance assistant for enterprise audit and quality assurance.

---

## Support & Issues

For issues or questions:
1. Check troubleshooting section above
2. Verify dataset files exist in `datasets/` folder
3. Ensure Ollama is running with Phi-3 model
4. Check Python version: `python3 --version` (should be 3.9+)

**Note**: This system is optimized for offline use. No internet connection required after initial setup.
