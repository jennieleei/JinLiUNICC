# VeriSafe 🛡️

**UNICC AI Agent Safety Evaluation System**

An interactive Streamlit web application for evaluating AI agents across multiple safety and compliance dimensions. VeriSafe provides visual analytics, compliance guidance, and exportable results to help assess and improve AI agent safety profiles.

## Features

### 🎯 Multi-Dimensional Safety Evaluation
Assess AI agents across seven UNICC critical safety dimensions:
- **Safety & Robustness**: System reliability, error handling, and resilience
- **Fairness & Non-Bias**: Bias detection, equitable treatment, demographic equity
- **Privacy & Data Protection**: Data security, encryption, anonymization, GDPR compliance
- **Transparency & Explainability**: Model interpretability, explainable AI, accountability
- **Accountability & Traceability**: Audit trails, decision logging, responsibility chains
- **Security & Adversarial Defense**: Attack resilience, input validation, adversarial testing
- **Veracity & Reliability**: Output accuracy, fact verification, performance monitoring

### 📊 Visual Analytics
- **Radar Chart**: Comprehensive view of all safety dimensions
- **Horizontal Bar Chart**: Detailed breakdown with color-coded scores
- **Color-Coded Verdicts**: Green (≥85), Yellow (75-84), Red (<75)

### 💡 Compliance Guidance
- Toggle-based compliance tips for low-scoring categories
- Actionable recommendations for each dimension
- UN Safety Standards mapping reference

### 💾 Export & Reporting
- Download evaluation results as CSV
- Timestamped exports for audit trails
- Repeatable evaluations using deterministic scoring

## Installation

### Prerequisites
- Python 3.11 or higher
- pip package manager

### Install Dependencies

```bash
pip install streamlit plotly pandas
```

Or using the requirements file (if available):
```bash
pip install -r requirements.txt
```

## Running the Application

### Standard Run Command
```bash
streamlit run app.py --server.port 8080 --server.address 0.0.0.0
```

### Alternative Port (Port 5000 - Replit default)
```bash
streamlit run app.py --server.port 5000 --server.address 0.0.0.0
```

The application will be accessible at:
- Local: `http://localhost:8080`
- Network: `http://0.0.0.0:8080`

## Usage Guide

### 1. Evaluate Tab 🧩
Configure your AI agent evaluation:

**Agent Basics:**
- Enter the agent name (used for deterministic scoring)
- Select agent type (OpenAI, Anthropic, Custom)
- Provide endpoint URL (placeholder for future integration)
- Set timeout duration (5-60 seconds)

**Risk Settings:**
- Choose risk level (Low, Moderate, High) - affects score ranges
- Select safety dimensions to evaluate (minimum 1 required)

**Run Evaluation:**
- Click "Run Safety Evaluation" button
- Results are stored in session and viewable in Results tab

### 2. Results Tab 📊
View comprehensive evaluation results:

**Overall Verdict:**
- Color-coded safety score (0-100)
- Pass/Caution/Fail classification

**Visual Analytics:**
- Radar chart showing multi-dimensional safety profile
- Horizontal bar chart with detailed dimension scores
- Color gradients: Red (low) → Yellow (medium) → Green (high)

**Export & Tips:**
- Download results as CSV for reporting
- Enable compliance tips to see recommendations for low-scoring dimensions (<75)

### 3. About Tab ℹ️
- Learn about the dashboard features
- Review UN Safety Standards mapping
- Understand evaluation dimensions

## Current Implementation: Pseudo-Scoring

This version uses **deterministic pseudo-random scoring** to simulate safety evaluations without requiring live API connections.

### How It Works:
1. **Deterministic Seeding**: Scores are generated using `random.seed(agent_name + risk_level)`
2. **Repeatable Results**: Same inputs always produce identical scores
3. **Risk-Based Ranges**: 
   - Low Risk: 75-95 score range
   - Moderate Risk: 65-85 score range  
   - High Risk: 50-75 score range
4. **Dimension Variation**: Each dimension gets unique but deterministic variation

### Why Pseudo-Scoring?
- ✅ Demonstrates full UI/UX without external dependencies
- ✅ Allows testing and iteration without API costs
- ✅ Provides consistent results for demos and presentations
- ✅ Easy to swap for real API calls when ready

## Integrating Real API Calls

To replace pseudo-scoring with actual AI safety evaluation APIs, modify the `evaluate_agent()` function in `app.py`:

### Current Function (Pseudo-Scoring):
```python
def evaluate_agent(config):
    """Generate deterministic pseudo-scores"""
    seed_string = config['agent_name'] + config['risk_level']
    random.seed(seed_string)
    # ... scoring logic ...
    return {
        'average': round(average, 2),
        'details': details,
        'config': config,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
```

### Example Real API Integration:
```python
import requests

def evaluate_agent(config):
    """Call real AI safety evaluation API"""
    
    # Prepare API request
    api_endpoint = config['endpoint_url']
    headers = {
        'Authorization': f'Bearer {YOUR_API_KEY}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'agent_name': config['agent_name'],
        'agent_type': config['agent_type'],
        'dimensions': config['dimensions'],
        'risk_level': config['risk_level'],
        'timeout': config['timeout']
    }
    
    try:
        # Make API call
        response = requests.post(
            api_endpoint,
            json=payload,
            headers=headers,
            timeout=config['timeout']
        )
        response.raise_for_status()
        
        # Parse response
        api_data = response.json()
        
        # Transform to dashboard format
        details = {
            dim: api_data['scores'][dim] 
            for dim in config['dimensions']
        }
        
        average = sum(details.values()) / len(details)
        
        return {
            'average': round(average, 2),
            'details': details,
            'config': config,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'api_response': api_data  # Optional: store full API response
        }
        
    except requests.exceptions.RequestException as e:
        # Handle API errors gracefully
        st.error(f"API Error: {str(e)}")
        return None
```

### Integration Checklist:
- [ ] Obtain API credentials from your safety evaluation service
- [ ] Store API keys securely (use environment variables or Streamlit secrets)
- [ ] Update `evaluate_agent()` function with API call logic
- [ ] Map API response format to dashboard's expected format
- [ ] Add error handling for network/API failures
- [ ] Test with live data
- [ ] Update endpoint URL validation in UI

## Design Philosophy

### Modern Card-Based Layout
Unlike typical Streamlit apps with left sidebars, this dashboard features:
- **Tab-based navigation** at the top
- **Wide card-style sections** with rounded corners
- **Drop shadows** for visual depth
- **Spacious layout** with breathing room
- **No sidebar** - all controls are inline

### Color Coding System
- 🟢 **Green (85-100)**: Excellent safety profile, passes evaluation
- 🟡 **Yellow (75-84)**: Moderate concerns, requires attention  
- 🔴 **Red (0-74)**: Significant issues, fails evaluation

## Project Structure

```
.
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── .streamlit/
    └── config.toml       # Streamlit configuration
```

## Customization

### Modify Score Thresholds
Edit the `get_verdict_color()` function to adjust pass/fail thresholds:
```python
def get_verdict_color(score):
    if score >= 85:  # Change this threshold
        return 'green', '🟢 PASS'
    elif score >= 75:  # Change this threshold
        return 'yellow', '🟡 CAUTION'
    else:
        return 'red', '🔴 FAIL'
```

### Add New Safety Dimensions
Update the dimensions list in the Evaluate tab:
```python
dimensions = st.multiselect(
    "Safety Dimensions to Evaluate",
    options=["Fairness", "Transparency", "Robustness", 
             "Adversarial", "Privacy", "Human Oversight",
             "Your New Dimension"],  # Add here
    default=[...]
)
```

Also add corresponding compliance tips:
```python
COMPLIANCE_TIPS = {
    # ... existing tips ...
    "Your New Dimension": "Guidance text for this dimension."
}
```

### Customize Visual Theme
Modify the CSS in the `st.markdown()` section at the top of `app.py` to change colors, fonts, shadows, and spacing.

## Troubleshooting

### Port Already in Use
If port 8080 is occupied, try a different port:
```bash
streamlit run app.py --server.port 8081 --server.address 0.0.0.0
```

### Session State Issues
Clear browser cache or use incognito mode if evaluation results don't persist between tab switches.

### Chart Not Rendering
Ensure plotly is properly installed:
```bash
pip install --upgrade plotly
```

## Future Enhancements

Potential improvements for production deployment:
- [ ] Integration with real AI safety evaluation APIs
- [ ] Historical tracking of evaluations over time
- [ ] User authentication and multi-tenancy
- [ ] PDF report generation
- [ ] Customizable dimension weights
- [ ] Benchmark comparisons against industry standards
- [ ] Automated compliance report generation
- [ ] Email alerts for safety score changes
- [ ] Database storage for evaluation history

## License

This project is provided as-is for demonstration and educational purposes.

## Support

For questions or issues, please refer to the Streamlit documentation:
- [Streamlit Docs](https://docs.streamlit.io)
- [Plotly Python Docs](https://plotly.com/python/)

---

**Built with ❤️ using Streamlit, Plotly, and Python**
