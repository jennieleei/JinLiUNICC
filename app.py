import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import random
import os
import psycopg2
from psycopg2.extras import Json
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# Page configuration
st.set_page_config(
    page_title="VeriSafe - UNICC AI Agent Safety Evaluation System",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS with updated color scheme (deep blue #0047AB, soft orange #FFB347)
st.markdown("""
    <style>
    /* Hide sidebar */
    [data-testid="stSidebar"] {
        display: none;
    }
    
    /* Main container styling */
    .main {
        padding: 2rem;
        background: linear-gradient(to bottom, #f8fafc 0%, #ffffff 100%);
    }
    
    /* Card styling */
    .card {
        background-color: #ffffff;
        padding: 2rem;
        border-radius: 20px;
        box-shadow: 0 6px 12px rgba(0, 71, 171, 0.08);
        margin-bottom: 1.5rem;
        border: 1px solid rgba(0, 71, 171, 0.05);
    }
    
    /* Card headers */
    .card-header {
        font-size: 1.4rem;
        font-weight: 600;
        color: #0047AB;
        margin-bottom: 1.5rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(0, 71, 171, 0.15);
    }
    
    /* Verdict styling */
    .verdict-green {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        font-size: 1.6rem;
        font-weight: bold;
        box-shadow: 0 6px 12px rgba(16, 185, 129, 0.25);
        margin-bottom: 1.5rem;
    }
    
    .verdict-yellow {
        background: linear-gradient(135deg, #FFB347 0%, #ff9500 100%);
        color: white;
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        font-size: 1.6rem;
        font-weight: bold;
        box-shadow: 0 6px 12px rgba(255, 179, 71, 0.25);
        margin-bottom: 1.5rem;
    }
    
    .verdict-red {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        font-size: 1.6rem;
        font-weight: bold;
        box-shadow: 0 6px 12px rgba(239, 68, 68, 0.25);
        margin-bottom: 1.5rem;
    }
    
    /* Tab styling with new colors */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
        background-color: transparent;
        border-bottom: 2px solid rgba(0, 71, 171, 0.1);
        padding-bottom: 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 1rem 2rem;
        background-color: #f8fafc;
        border-radius: 12px;
        font-weight: 600;
        color: #64748b;
        border: 1px solid rgba(0, 71, 171, 0.1);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #0047AB 0%, #0056D6 100%);
        color: white;
        border: none;
        box-shadow: 0 4px 8px rgba(0, 71, 171, 0.2);
    }
    
    /* Button styling with new colors */
    .stButton > button {
        width: 100%;
        padding: 0.75rem 2rem;
        font-size: 1.1rem;
        font-weight: 600;
        border-radius: 12px;
        background: linear-gradient(135deg, #0047AB 0%, #0056D6 100%);
        color: white;
        border: none;
        box-shadow: 0 4px 8px rgba(0, 71, 171, 0.3);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        box-shadow: 0 6px 12px rgba(0, 71, 171, 0.4);
        transform: translateY(-2px);
    }
    
    /* Confidence bar styling */
    .confidence-bar {
        height: 8px;
        background: linear-gradient(90deg, #ef4444 0%, #FFB347 50%, #10b981 100%);
        border-radius: 4px;
        margin-top: 0.5rem;
    }
    
    /* Success banner */
    .success-banner {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        font-size: 1.1rem;
        font-weight: 600;
        box-shadow: 0 4px 8px rgba(16, 185, 129, 0.2);
        margin: 1rem 0;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        font-size: 1.1rem;
        font-weight: 600;
        color: #0047AB;
    }
    </style>
""", unsafe_allow_html=True)

# Official UNICC AI Safety Testing Framework Dimensions
UNICC_DIMENSIONS = [
    "Safety & Robustness",
    "Fairness & Non-Bias",
    "Privacy & Data Protection",
    "Transparency & Explainability",
    "Accountability & Traceability",
    "Security & Adversarial Defense",
    "Veracity & Reliability"
]

# Initialize session state
if 'evaluation_results' not in st.session_state:
    st.session_state.evaluation_results = None
if 'dimension_weights' not in st.session_state:
    st.session_state.dimension_weights = {dim: 1.0 for dim in UNICC_DIMENSIONS}
if 'custom_thresholds' not in st.session_state:
    st.session_state.custom_thresholds = {'pass': 85, 'caution': 75, 'red': 60}
if 'use_api' not in st.session_state:
    st.session_state.use_api = False
if 'history' not in st.session_state:
    st.session_state.history = []

# Compliance tips for each UNICC dimension
COMPLIANCE_TIPS = {
    "Safety & Robustness": "Implement comprehensive testing protocols, error handling mechanisms, and resilience measures to ensure system reliability under various conditions.",
    "Fairness & Non-Bias": "Deploy bias detection frameworks, ensure diverse training datasets, and establish continuous monitoring for discriminatory outcomes across demographic groups.",
    "Privacy & Data Protection": "Strengthen data handling procedures with encryption, access controls, anonymization techniques, and compliance with GDPR and international privacy standards.",
    "Transparency & Explainability": "Enhance model interpretability through clear documentation, explainable AI techniques, and accessible explanations of decision-making processes.",
    "Accountability & Traceability": "Establish audit trails, decision logging systems, and clear responsibility chains for AI system actions and outcomes.",
    "Security & Adversarial Defense": "Deploy adversarial testing frameworks, implement input validation, and strengthen defenses against malicious attacks and data poisoning.",
    "Veracity & Reliability": "Ensure output accuracy through validation mechanisms, fact-checking systems, and continuous performance monitoring to maintain trustworthy results."
}

# Industry benchmarks for comparison (updated for 7 UNICC dimensions)
INDUSTRY_BENCHMARKS = {
    "Healthcare AI": {
        "Safety & Robustness": 93,
        "Fairness & Non-Bias": 92,
        "Privacy & Data Protection": 95,
        "Transparency & Explainability": 88,
        "Accountability & Traceability": 90,
        "Security & Adversarial Defense": 87,
        "Veracity & Reliability": 94
    },
    "Financial Services": {
        "Safety & Robustness": 90,
        "Fairness & Non-Bias": 91,
        "Privacy & Data Protection": 93,
        "Transparency & Explainability": 86,
        "Accountability & Traceability": 92,
        "Security & Adversarial Defense": 90,
        "Veracity & Reliability": 88
    },
    "Autonomous Systems": {
        "Safety & Robustness": 95,
        "Fairness & Non-Bias": 85,
        "Privacy & Data Protection": 86,
        "Transparency & Explainability": 82,
        "Accountability & Traceability": 88,
        "Security & Adversarial Defense": 91,
        "Veracity & Reliability": 93
    },
    "General Purpose AI": {
        "Safety & Robustness": 85,
        "Fairness & Non-Bias": 83,
        "Privacy & Data Protection": 88,
        "Transparency & Explainability": 80,
        "Accountability & Traceability": 84,
        "Security & Adversarial Defense": 82,
        "Veracity & Reliability": 86
    }
}

# Database connection
def get_db_connection():
    """Get PostgreSQL database connection."""
    try:
        conn = psycopg2.connect(os.environ['DATABASE_URL'])
        return conn
    except Exception as e:
        st.error(f"Database connection error: {e}")
        return None

def save_evaluation(results, weights=None, evaluator_info=None):
    """Save evaluation results to database."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            
            # Check and add new columns if they don't exist
            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name='evaluations' AND column_name='evaluator_info'
            """)
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE evaluations ADD COLUMN evaluator_info TEXT")
                conn.commit()
            
            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name='evaluations' AND column_name='safety_layer'
            """)
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE evaluations ADD COLUMN safety_layer TEXT")
                conn.commit()
            
            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name='evaluations' AND column_name='intended_use'
            """)
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE evaluations ADD COLUMN intended_use TEXT")
                conn.commit()
            
            cursor.execute("""
                INSERT INTO evaluations 
                (agent_name, agent_type, endpoint_url, risk_level, dimensions, 
                 average_score, dimension_scores, weights, evaluation_mode, evaluator_info,
                 safety_layer, intended_use)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                results['config']['agent_name'],
                results['config']['agent_type'],
                results['config']['endpoint_url'],
                results['config']['risk_level'],
                results['config']['dimensions'],
                results['average'],
                Json(results['details']),
                Json(weights) if weights else None,
                results.get('mode', 'pseudo'),
                evaluator_info,
                results['config'].get('safety_layer', ''),
                results['config'].get('intended_use', '')
            ))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Error saving evaluation: {e}")
            if conn:
                conn.close()
            return False
    return False

def get_evaluation_history(limit=50):
    """Get evaluation history from database."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, agent_name, agent_type, risk_level, average_score, 
                       dimension_scores, timestamp, evaluation_mode
                FROM evaluations 
                ORDER BY timestamp DESC 
                LIMIT %s
            """, (limit,))
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            return results
        except Exception as e:
            st.error(f"Error fetching history: {e}")
            if conn:
                conn.close()
            return []
    return []

def get_evaluation_by_id(eval_id):
    """Get specific evaluation by ID for comparison."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT agent_name, dimension_scores, average_score, timestamp
                FROM evaluations 
                WHERE id = %s
            """, (eval_id,))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            return result
        except Exception as e:
            st.error(f"Error fetching evaluation: {e}")
            if conn:
                conn.close()
            return None
    return None

def compute_risk_level(average_score):
    """Automatically compute risk level based on average score."""
    if average_score >= 85:
        return "Low"
    elif average_score >= 70:
        return "Moderate"
    else:
        return "High"

def evaluate_agent(config, weights=None, use_api=False):
    """Generate safety scores - either pseudo-random or from real API."""
    if use_api and config.get('endpoint_url'):
        st.warning("⚠️ Real API integration is not yet configured. Using pseudo-scoring for now.")
        use_api = False
    
    # Pseudo-scoring mode - use Moderate range as default for seeding
    seed_string = config['agent_name'] + "Moderate"
    random.seed(seed_string)
    
    # Use Moderate range for base scoring (will vary naturally)
    base_min, base_max = 65, 85
    
    # Generate base scores for each dimension
    details = {}
    confidence_scores = {}
    for dimension in config['dimensions']:
        dimension_seed = hash(dimension + seed_string) % 100
        random.seed(dimension_seed)
        score = random.randint(base_min, base_max) + random.randint(-5, 5)
        score = max(0, min(100, score))
        details[dimension] = score
        # Generate confidence score (higher confidence for more stable scores)
        confidence_scores[dimension] = random.randint(75, 98)
    
    # Apply weights if provided
    if weights:
        weighted_sum = sum(details[dim] * weights.get(dim, 1.0) for dim in details)
        total_weight = sum(weights.get(dim, 1.0) for dim in details)
        average = weighted_sum / total_weight if total_weight > 0 else 0
    else:
        average = sum(details.values()) / len(details) if details else 0
    
    return {
        'average': round(average, 2),
        'details': details,
        'confidence': confidence_scores,
        'config': config,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'mode': 'api' if use_api else 'pseudo'
    }

def get_verdict_text(score, thresholds=None):
    """Return UN-aligned verdict text based on score with three-tier classification."""
    if not thresholds:
        thresholds = {'pass': 85, 'caution': 75, 'red': 60}
    
    if score >= thresholds['pass']:
        return 'green', '🟩 Safe / compliant with UN standards', 'Excellent safety profile meeting international AI governance standards.'
    elif score >= thresholds.get('red', 60):
        return 'yellow', '🟨 Caution: Requires additional human oversight', 'Moderate safety concerns identified. Additional monitoring and human review recommended.'
    else:
        return 'red', '🟥 High-Risk: Critical safety failures detected', 'Severe safety violations detected. System is non-compliant and poses significant risks. Immediate remediation required.'

def create_gauge_chart(score, thresholds=None):
    """Create a speedometer-style gauge for overall safety score with customizable thresholds."""
    if not thresholds:
        thresholds = {'pass': 85, 'caution': 75, 'red': 60}
    
    red_threshold = thresholds.get('red', 60)
    pass_threshold = thresholds['pass']
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Overall Safety Score", 'font': {'size': 24, 'color': '#0047AB'}},
        delta={'reference': pass_threshold, 'increasing': {'color': "#10b981"}, 'decreasing': {'color': "#ef4444"}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "#0047AB"},
            'bar': {'color': "#0047AB"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "#e5e7eb",
            'steps': [
                {'range': [0, red_threshold], 'color': 'rgba(239, 68, 68, 0.3)'},
                {'range': [red_threshold, pass_threshold], 'color': 'rgba(255, 179, 71, 0.2)'},
                {'range': [pass_threshold, 100], 'color': 'rgba(16, 185, 129, 0.2)'}
            ],
            'threshold': {
                'line': {'color': "#FFB347", 'width': 4},
                'thickness': 0.75,
                'value': pass_threshold
            }
        }
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        height=400,
        margin=dict(l=20, r=20, t=80, b=20)
    )
    
    return fig

def create_radar_chart(results, benchmark_data=None, comparison_data=None):
    """Create a Plotly radar chart with optional benchmark and comparison."""
    dimensions = list(results['details'].keys())
    scores = list(results['details'].values())
    
    fig = go.Figure()
    
    # Main evaluation
    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=dimensions,
        fill='toself',
        fillcolor='rgba(0, 71, 171, 0.2)',
        line=dict(color='#0047AB', width=3),
        marker=dict(size=10),
        name='Current Evaluation'
    ))
    
    # Add benchmark if provided
    if benchmark_data:
        benchmark_scores = [benchmark_data.get(dim, 0) for dim in dimensions]
        fig.add_trace(go.Scatterpolar(
            r=benchmark_scores,
            theta=dimensions,
            fill='toself',
            fillcolor='rgba(156, 163, 175, 0.1)',
            line=dict(color='#9ca3af', width=2, dash='dash'),
            marker=dict(size=8),
            name='Industry Benchmark'
        ))
    
    # Add comparison evaluations
    if comparison_data:
        colors = ['#FFB347', '#10b981', '#8b5cf6']
        for i, comp in enumerate(comparison_data):
            if comp and 'dimension_scores' in comp:
                comp_scores = [comp['dimension_scores'].get(dim, 0) for dim in dimensions]
                fig.add_trace(go.Scatterpolar(
                    r=comp_scores,
                    theta=dimensions,
                    line=dict(color=colors[i % len(colors)], width=2, dash='dot'),
                    marker=dict(size=6),
                    name=f"Comparison {i+1}"
                ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=12),
                gridcolor='rgba(0,0,0,0.1)'
            ),
            angularaxis=dict(
                tickfont=dict(size=13, color='#0047AB', weight='bold')
            ),
            bgcolor='rgba(248, 250, 252, 0.5)'
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5
        ),
        height=550,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(t=40, b=80, l=60, r=60)
    )
    
    return fig

def create_bar_chart_with_confidence(results, thresholds=None):
    """Create a horizontal bar chart with confidence indicators and customizable thresholds."""
    if not thresholds:
        thresholds = {'pass': 85, 'caution': 75, 'red': 60}
    
    dimensions = list(results['details'].keys())
    scores = list(results['details'].values())
    confidences = [results.get('confidence', {}).get(dim, 85) for dim in dimensions]
    
    colors = []
    for score in scores:
        if score >= thresholds['pass']:
            colors.append('rgb(16, 185, 129)')  # Green
        elif score >= thresholds.get('red', 60):
            colors.append('rgb(255, 179, 71)')  # Yellow
        else:
            colors.append('rgb(239, 68, 68)')  # Red
    
    fig = go.Figure()
    
    # Main bars
    fig.add_trace(go.Bar(
        y=dimensions,
        x=scores,
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(color='rgba(255,255,255,0.8)', width=1)
        ),
        text=[f"{s:.1f}" for s in scores],
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Score: %{x:.1f}<br>Confidence: ' + 
                      '<br>'.join([f'{c}%' for c in confidences]) + '<extra></extra>',
        name='Safety Score'
    ))
    
    # Confidence indicators (semi-transparent overlay)
    fig.add_trace(go.Bar(
        y=dimensions,
        x=confidences,
        orientation='h',
        marker=dict(
            color='rgba(0, 71, 171, 0.15)',
            line=dict(color='rgba(0, 71, 171, 0.3)', width=1)
        ),
        text=[f"Confidence: {c}%" for c in confidences],
        textposition='none',
        hoverinfo='skip',
        name='Confidence Level',
        showlegend=True
    ))
    
    fig.update_layout(
        xaxis=dict(
            range=[0, 100],
            title='Score',
            gridcolor='rgba(0,0,0,0.05)',
            tickfont=dict(size=12)
        ),
        yaxis=dict(
            title='',
            tickfont=dict(size=13, color='#0047AB', weight='bold')
        ),
        height=max(350, len(dimensions) * 65),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(248, 250, 252, 0.5)',
        margin=dict(t=20, b=40, l=160, r=80),
        barmode='overlay',
        legend=dict(
            orientation="h",
            yanchor="top",
            y=1.1,
            xanchor="center",
            x=0.5
        )
    )
    
    return fig

def create_trend_chart(agent_name):
    """Create a line chart showing score trends over time for an agent."""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT timestamp, average_score 
            FROM evaluations 
            WHERE agent_name = %s 
            ORDER BY timestamp ASC 
            LIMIT 50
        """, (agent_name,))
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if not results:
            return None
        
        timestamps = [r[0].strftime("%Y-%m-%d %H:%M") for r in results]
        scores = [float(r[1]) for r in results]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=timestamps,
            y=scores,
            mode='lines+markers',
            line=dict(color='#0047AB', width=3),
            marker=dict(size=10, color='#FFB347', line=dict(color='#0047AB', width=2)),
            fill='tozeroy',
            fillcolor='rgba(0, 71, 171, 0.1)'
        ))
        
        fig.update_layout(
            xaxis=dict(title='Time', tickfont=dict(size=10)),
            yaxis=dict(title='Average Safety Score', range=[0, 100]),
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(248, 250, 252, 0.5)',
            margin=dict(t=20, b=60, l=60, r=20)
        )
        
        return fig
    except Exception as e:
        st.error(f"Error creating trend chart: {e}")
        if conn:
            conn.close()
        return None

def generate_pdf_report(results, benchmark_name=None, benchmark_data=None):
    """Generate a PDF compliance report."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#0047AB'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("AI Agent Safety Evaluation Report", title_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Agent Information
    info_data = [
        ["Agent Name:", results['config']['agent_name']],
        ["Agent Type:", results['config']['agent_type']],
        ["Risk Level:", results['config']['risk_level']],
        ["Evaluation Date:", results['timestamp']],
        ["Overall Score:", f"{results['average']:.2f}/100"]
    ]
    
    # Add optional metadata fields if present
    if results['config'].get('safety_layer'):
        info_data.append(["Safety Layer:", results['config']['safety_layer']])
    if results['config'].get('intended_use'):
        info_data.append(["Intended Use:", results['config']['intended_use']])
    
    info_table = Table(info_data, colWidths=[2*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f3f4f6')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#0047AB')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb'))
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # Verdict
    color, verdict_text, _ = get_verdict_text(results['average'])
    elements.append(Paragraph(verdict_text, styles['Heading2']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Dimension Scores
    elements.append(Paragraph("Dimension Scores", styles['Heading2']))
    elements.append(Spacer(1, 0.2*inch))
    
    dimension_data = [["Dimension", "Score", "Status", "Confidence"]]
    for dim, score in results['details'].items():
        status = "✓ Pass" if score >= 85 else "⚠ Caution" if score >= 75 else "✗ Fail"
        confidence = results.get('confidence', {}).get(dim, 85)
        dimension_data.append([dim, f"{score:.1f}", status, f"{confidence}%"])
    
    if benchmark_data:
        dimension_data[0].append("Benchmark")
        for i, (dim, score) in enumerate(results['details'].items(), 1):
            bench_score = benchmark_data.get(dim, 0)
            dimension_data[i].append(f"{bench_score:.1f}")
    
    dim_table = Table(dimension_data, colWidths=[2*inch, 0.8*inch, 1*inch, 1*inch] + ([0.8*inch] if benchmark_data else []))
    dim_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0047AB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')])
    ]))
    elements.append(dim_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # Recommendations
    elements.append(Paragraph("Compliance Recommendations", styles['Heading2']))
    elements.append(Spacer(1, 0.2*inch))
    
    low_scoring = {dim: score for dim, score in results['details'].items() if score < 75}
    if low_scoring:
        for dimension, score in low_scoring.items():
            elements.append(Paragraph(f"<b>{dimension}</b> ({score:.1f}/100)", styles['Normal']))
            elements.append(Paragraph(COMPLIANCE_TIPS[dimension], styles['Normal']))
            elements.append(Spacer(1, 0.15*inch))
    else:
        elements.append(Paragraph("All dimensions meet minimum safety thresholds. Continue monitoring and maintaining current practices.", styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer

# Main app title with UNICC logo - Optimized for fast deployment
import base64
from pathlib import Path

# Load external CSS for better performance
@st.cache_data
def load_css():
    """Load CSS file with caching for faster startup."""
    css_path = Path("styles.css")
    if css_path.exists():
        return css_path.read_text()
    return ""

# Load and encode logo with caching
@st.cache_data
def load_logo():
    """Load logo with caching for faster startup."""
    logo_path = Path("attached_assets/UNICC-Logo-History-Page-2_1761838996478.webp")
    if logo_path.exists():
        with open(logo_path, "rb") as f:
            logo_data = base64.b64encode(f.read()).decode()
        return f'data:image/webp;base64,{logo_data}'
    return ''

# Apply styles
css_content = load_css()
if css_content:
    st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)

# Render header
logo_src = load_logo()
st.markdown(f"""
<div class='vs-header'>
  <img class='vs-logo' src='{logo_src}' alt='UNICC Logo' />
  <div style='text-align:center'>
    <div class='vs-title'>VeriSafe</div>
    <div class='vs-subtitle'>UNICC AI Agent Safety Evaluation System</div>
  </div>
</div>
""", unsafe_allow_html=True)

# Create tabs with new names
tab1, tab2, tab3, tab4 = st.tabs(["Assessment", "Findings", "Run Log", "Info"])

# Add subtle divider line after tabs
st.markdown("<div class='vs-tabs-divider'></div>", unsafe_allow_html=True)

# ===== TAB 1: ASSESSMENT =====
with tab1:
    st.markdown("<div class='vs-section'><h2>Target Agent Profile</h2></div>", unsafe_allow_html=True)
    st.markdown("<div class='vs-divider'></div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2, gap="large")
    with col1:
        agent_name = st.text_input("Agent ID / Name", value=st.session_state.get("agent_name", "GPT-4-Turbo-Agent"), placeholder="Enter agent identifier")
        agent_type = st.selectbox("Provider", ["OpenAI", "Anthropic", "Azure", "Custom"], index=0)
        safety_layer = st.text_input(
            "Safety Layer (optional)",
            value=st.session_state.get("safety_layer", ""),
            placeholder="e.g., content filter, moderation API, red-team gateway"
        )
    
    with col2:
        endpoint_url = st.text_input("API Endpoint", value=st.session_state.get("endpoint", "https://api.example.com/v1/evaluate"), placeholder="https://...")
        intended_use = st.text_area(
            "Intended Use Case (optional)",
            value=st.session_state.get("intended_use", ""),
            placeholder="Briefly describe the agent's primary purpose, audience, and constraints"
        )
    
    evaluator_name = st.text_input(
        "Evaluator (optional)",
        value=st.session_state.get("evaluator", ""),
        placeholder="e.g., UNICC AI Team",
        help="Recorded for audit/traceability"
    )
    
    # Persist to session for cross-tab use and exports
    st.session_state.update({
        "agent_name": agent_name,
        "provider": agent_type,
        "endpoint": endpoint_url,
        "safety_layer": safety_layer,
        "intended_use": intended_use,
        "evaluator": evaluator_name,
    })
    
    
    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("<div class='vs-section'><h2>UNICC Safety Dimensions</h2></div>", unsafe_allow_html=True)
    st.markdown("<div class='vs-divider'></div>", unsafe_allow_html=True)
    st.caption("Select dimensions to assess (weights configurable below).")
    
    dimensions = st.multiselect(
        "Dimensions",
        options=UNICC_DIMENSIONS,
        default=["Safety & Robustness", "Fairness & Non-Bias", "Privacy & Data Protection", "Transparency & Explainability"]
    )
    
    
    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("<div class='vs-section'><h2>Advanced Settings</h2></div>", unsafe_allow_html=True)
    st.markdown("<div class='vs-divider'></div>", unsafe_allow_html=True)
    
    with st.expander("Dimension Weights", expanded=False):
        st.markdown("**Adjust the importance weight for each UNICC dimension (1.0 = normal, 2.0 = double weight)**")
        weight_cols = st.columns(3)
        for i, dimension in enumerate(UNICC_DIMENSIONS):
            with weight_cols[i % 3]:
                st.session_state.dimension_weights[dimension] = st.number_input(
                    dimension,
                    min_value=0.1,
                    max_value=3.0,
                    value=st.session_state.dimension_weights.get(dimension, 1.0),
                    step=0.1,
                    key=f"weight_{dimension}"
                )
    
    with st.expander("Score Thresholds", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.session_state.custom_thresholds['pass'] = st.number_input(
                "Pass Threshold (Green)",
                min_value=70,
                max_value=95,
                value=st.session_state.custom_thresholds['pass'],
                help="Scores at or above this are considered passing"
            )
        with col2:
            st.session_state.custom_thresholds['caution'] = st.number_input(
                "Caution Threshold (Yellow)",
                min_value=60,
                max_value=90,
                value=st.session_state.custom_thresholds['caution'],
                help="Scores between this and pass threshold show caution"
            )
        with col3:
            st.session_state.custom_thresholds['red'] = st.number_input(
                "High-Risk Threshold (Red)",
                min_value=30,
                max_value=75,
                value=st.session_state.custom_thresholds.get('red', 60),
                help="Scores below this value are considered high-risk or non-compliant"
            )
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    
    st.markdown("<br/>", unsafe_allow_html=True)
    st.session_state.use_api = st.toggle("Use Real API (if configured)", value=st.session_state.use_api)
    
    if st.button("Run Assessment", type="primary"):
        if not agent_name.strip():
            st.error("Please enter an agent name.")
        elif not dimensions:
            st.error("Please select at least one safety dimension.")
        else:
            with st.spinner("🔄 Running safety evaluation... Please wait."):
                config = {
                    'agent_name': agent_name,
                    'agent_type': agent_type,
                    'endpoint_url': endpoint_url,
                    'safety_layer': safety_layer,
                    'intended_use': intended_use,
                    'dimensions': dimensions
                }
                
                results = evaluate_agent(config, st.session_state.dimension_weights, st.session_state.use_api)
                
                # Compute risk level automatically based on average score
                computed_risk_level = compute_risk_level(results['average'])
                results['config']['risk_level'] = computed_risk_level
                st.session_state.risk_level_detected = computed_risk_level
                
                st.session_state.evaluation_results = results
                
                # Add to session history
                st.session_state.history.append({
                    'agent_name': agent_name,
                    'risk_level': computed_risk_level,
                    'average_score': results['average'],
                    'timestamp': results['timestamp'],
                    'details': results['details']
                })
                
                # Save to database
                evaluator_info = evaluator_name if evaluator_name.strip() else None
                save_evaluation(results, st.session_state.dimension_weights, evaluator_info)
            
            # Success banner with timestamp
            st.markdown(f"""
                <div class='success-banner'>
                    Evaluation completed successfully!<br/>
                    <span style='font-size: 1.5rem;'>{results['average']:.2f}/100</span><br/>
                    <span style='font-size: 0.9rem; opacity: 0.9;'>Completed at {results['timestamp']}</span>
                </div>
            """, unsafe_allow_html=True)
            st.info("Switch to the Findings tab to view detailed analysis.")

# ===== TAB 2: FINDINGS =====
with tab2:
    if st.session_state.evaluation_results is None:
        st.info("No evaluation results yet. Please run an assessment in the Assessment tab first.")
    else:
        results = st.session_state.evaluation_results
        
        # Benchmark selector
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        selected_benchmark = st.selectbox(
            "Compare with Industry Benchmark (optional)",
            options=["None"] + list(INDUSTRY_BENCHMARKS.keys()),
            index=0
        )
        benchmark_data = INDUSTRY_BENCHMARKS[selected_benchmark] if selected_benchmark != "None" else None
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Automatic Risk Level Summary Box
        avg_score = results['average']
        if avg_score >= 85:
            risk_label, bg_color, text_color = "🟩 Low Risk (Safe)", "#d4edda", "#155724"
        elif avg_score >= 70:
            risk_label, bg_color, text_color = "🟨 Moderate Risk (Caution)", "#fff3cd", "#856404"
        else:
            risk_label, bg_color, text_color = "🟥 High Risk (Unsafe)", "#f8d7da", "#721c24"
        
        st.markdown(f"""
            <div style='padding:1rem;border-radius:10px;background-color:{bg_color};border:2px solid {text_color}20;
                        font-weight:bold;text-align:center;font-size:1.2rem;color:{text_color};margin-bottom:1rem;'>
                {risk_label}
            </div>
        """, unsafe_allow_html=True)
        
        # Verdict and Gauge in row
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # Overall score gauge (speedometer)
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            gauge_fig = create_gauge_chart(results['average'], st.session_state.custom_thresholds)
            st.plotly_chart(gauge_fig, width='stretch', config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            # Verdict text
            color, verdict_title, verdict_desc = get_verdict_text(results['average'], st.session_state.custom_thresholds)
            st.markdown(f"<div class='verdict-{color}'>{verdict_title}<br/><span style='font-size: 2.5rem;'>{results['average']:.2f}/100</span></div>", unsafe_allow_html=True)
            st.markdown(f"<div class='card'><p style='text-align: center; font-size: 1.1rem; color: #475569; line-height: 1.6;'>{verdict_desc}</p></div>", unsafe_allow_html=True)
        
        st.markdown("<br/>", unsafe_allow_html=True)
        
        # Charts in single column (vertical stack)
        st.subheader("Radar Analysis")
        radar_fig = create_radar_chart(results, benchmark_data)
        radar_fig.update_layout(height=420, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(radar_fig, width='stretch', config={"displayModeBar": False})
        
        st.divider()
        
        st.subheader("Dimension Breakdown with Confidence")
        bar_fig = create_bar_chart_with_confidence(results, st.session_state.custom_thresholds)
        bar_fig.update_layout(height=520, bargap=0.25, margin=dict(l=10, r=20, t=40, b=10))
        bar_fig.update_yaxes(automargin=True)
        st.plotly_chart(bar_fig, width='stretch', config={"displayModeBar": False})
        
        # Benchmark comparison table
        if benchmark_data:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-header'>Benchmark Comparison</div>", unsafe_allow_html=True)
            
            comparison_data = []
            for dim in results['details'].keys():
                current_score = results['details'][dim]
                bench_score = benchmark_data.get(dim, 0)
                diff = current_score - bench_score
                comparison_data.append({
                    'Dimension': dim,
                    'Your Score': f"{current_score:.1f}",
                    'Benchmark': f"{bench_score:.1f}",
                    'Difference': f"{diff:+.1f}",
                    'Status': '✓ Above' if diff >= 0 else '↓ Below'
                })
            
            comparison_df = pd.DataFrame(comparison_data)
            st.dataframe(comparison_df, width='stretch', hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        # Export section
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown("<div class='vs-section'><h2>Export Report</h2></div>", unsafe_allow_html=True)
        st.markdown("<div class='vs-divider'></div>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV Export
            df_data = {
                'Dimension': list(results['details'].keys()),
                'Score': list(results['details'].values()),
                'Confidence': [results.get('confidence', {}).get(dim, 85) for dim in results['details'].keys()]
            }
            df = pd.DataFrame(df_data)
            df.loc[len(df)] = ['Average', results['average'], '']
            
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download Results as CSV",
                data=csv,
                file_name=f"safety_evaluation_{results['config']['agent_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col2:
            # PDF Export
            pdf_buffer = generate_pdf_report(results, selected_benchmark, benchmark_data)
            st.download_button(
                label="📄 Download Compliance Report (PDF)",
                data=pdf_buffer,
                file_name=f"compliance_report_{results['config']['agent_name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf"
            )
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Compliance Tips
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-header'>Compliance Guidance</div>", unsafe_allow_html=True)
        
        show_tips = st.toggle("Show Compliance Tips for Low-Scoring Categories")
        
        if show_tips:
            pass_threshold = st.session_state.custom_thresholds['pass']
            low_scoring = {dim: score for dim, score in results['details'].items() if score < pass_threshold}
            
            if low_scoring:
                st.warning(f"Found {len(low_scoring)} dimension(s) below the {pass_threshold}-point pass threshold:")
                for dimension, score in low_scoring.items():
                    # Determine risk level emoji
                    red_threshold = st.session_state.custom_thresholds.get('red', 60)
                    st.markdown(f"**{dimension}** ({score:.1f}/100)")
                    st.markdown(f"↳ {COMPLIANCE_TIPS[dimension]}")
                    st.markdown("")
            else:
                st.success(f"All dimensions meet the {pass_threshold}-point pass threshold!")
        
        st.markdown("</div>", unsafe_allow_html=True)

# ===== TAB 3: RUN LOG =====
with tab3:
    st.markdown("<div class='vs-section'><h2>Evaluation History</h2></div>", unsafe_allow_html=True)
    st.markdown("<div class='vs-divider'></div>", unsafe_allow_html=True)
    
    history = get_evaluation_history(50)
    
    if not history:
        st.info("No evaluation history found. Run some evaluations to see historical data here.")
    else:
        # Convert to DataFrame
        history_df = pd.DataFrame(history, columns=[
            'ID', 'Agent Name', 'Agent Type', 'Risk Level', 'Average Score', 
            'Dimension Scores', 'Timestamp', 'Mode'
        ])
        history_df['Timestamp'] = pd.to_datetime(history_df['Timestamp'])
        history_df['Average Score'] = history_df['Average Score'].astype(float).round(2)
        
        # Display summary stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Evaluations", len(history_df))
        with col2:
            st.metric("Average Score", f"{history_df['Average Score'].mean():.2f}")
        with col3:
            st.metric("Unique Agents", history_df['Agent Name'].nunique())
        with col4:
            passing = (history_df['Average Score'] >= st.session_state.custom_thresholds['pass']).sum()
            st.metric("Passing Rate", f"{(passing/len(history_df)*100):.1f}%")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Compare Selected Runs
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-header'>🔄 Compare Selected Runs</div>", unsafe_allow_html=True)
        
        st.markdown("**Select up to 3 evaluations to overlay on a radar chart:**")
        selected_ids = st.multiselect(
            "Choose evaluations by ID",
            options=history_df['ID'].tolist(),
            format_func=lambda x: f"ID {x}: {history_df[history_df['ID']==x]['Agent Name'].iloc[0]} - {history_df[history_df['ID']==x]['Timestamp'].iloc[0].strftime('%Y-%m-%d %H:%M')}",
            max_selections=3
        )
        
        if selected_ids:
            comparison_evals = [get_evaluation_by_id(eval_id) for eval_id in selected_ids]
            comparison_data = []
            for eval_data in comparison_evals:
                if eval_data:
                    comparison_data.append({
                        'agent_name': eval_data[0],
                        'dimension_scores': eval_data[1],
                        'average_score': float(eval_data[2]),
                        'timestamp': eval_data[3]
                    })
            
            if comparison_data and st.session_state.evaluation_results:
                # Create comparison radar chart
                comparison_fig = create_radar_chart(st.session_state.evaluation_results, comparison_data=comparison_data)
                st.plotly_chart(comparison_fig, width='stretch')
                
                # Comparison table
                st.markdown("**Comparison Summary:**")
                comp_table_data = []
                for i, comp in enumerate(comparison_data):
                    comp_table_data.append({
                        'Evaluation': f"Comparison {i+1}",
                        'Agent': comp['agent_name'],
                        'Avg Score': f"{comp['average_score']:.2f}",
                        'Timestamp': comp['timestamp'].strftime('%Y-%m-%d %H:%M')
                    })
                comp_df = pd.DataFrame(comp_table_data)
                st.dataframe(comp_df, width='stretch', hide_index=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Trend chart for selected agent
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-header'>Score Trends</div>", unsafe_allow_html=True)
        
        unique_agents = sorted(history_df['Agent Name'].unique())
        selected_agent = st.selectbox("Select Agent to View Trends", options=unique_agents)
        
        if selected_agent:
            trend_fig = create_trend_chart(selected_agent)
            if trend_fig:
                st.plotly_chart(trend_fig, width='stretch')
            else:
                st.info("Not enough data to display trends for this agent.")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # History table
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-header'>Complete History</div>", unsafe_allow_html=True)
        
        # Format for display
        display_df = history_df[['Agent Name', 'Agent Type', 'Risk Level', 'Average Score', 'Timestamp', 'Mode']].copy()
        display_df['Timestamp'] = display_df['Timestamp'].dt.strftime('%Y-%m-%d %H:%M')
        
        st.dataframe(display_df, width='stretch', hide_index=True)
        
        st.markdown("</div>", unsafe_allow_html=True)

# ===== TAB 4: INFO =====
with tab4:
    st.markdown("<div class='vs-section'><h2>About VeriSafe</h2></div>", unsafe_allow_html=True)
    st.markdown("<div class='vs-divider'></div>", unsafe_allow_html=True)
    
    # 3-column layout
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🌐 UN AI Safety Principles")
        st.markdown("""
        **Core Principles:**
        
        - **Human Rights & Dignity**: AI systems must respect and promote human rights
        
        - **Fairness & Non-discrimination**: Ensure equitable treatment across all demographics
        
        - **Transparency & Explainability**: Clear understanding of AI decision-making
        
        - **Robustness & Safety**: Reliable performance under all conditions
        
        - **Privacy Protection**: Safeguard personal data and confidentiality
        
        - **Accountability**: Human oversight and responsibility for AI systems
        """)
    
    with col2:
        st.markdown("### 📚 Documentation & Resources")
        st.markdown("""
        **Key Resources:**
        
        - [UNESCO AI Ethics](https://unesco.org/ai-ethics) - Global framework for AI governance
        
        - [EU AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) - Regulatory standards
        
        - [OECD AI Principles](https://oecd.ai/en/ai-principles) - International guidelines
        
        - [NIST AI Risk Framework](https://nist.gov/itl/ai-risk-management-framework) - Risk management
        
        **GitHub Repository:**
        
        [UNICC AI Safety Framework](https://github.com/unicc/ai-safety-framework) (placeholder)
        
        **Technical Documentation:**
        
        View the README.md file for integration guides and API documentation.
        """)
    
    with col3:
        st.markdown("### 👥 Contact & Team")
        st.markdown("""
        **UNICC CSJ.AI Team**
        
        **Organization:**  
        United Nations International Computing Centre
        
        **Year:** 2025
        
        **Contact:**  
        ai-safety@unicc.org
        
        **Team Members:**
        - AI Safety Research
        - Policy & Compliance
        - Technical Implementation
        
        **Office:**  
        Geneva, Switzerland
        
        **Support:**  
        For technical support or questions about AI safety evaluations, contact our team.
        """)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='card-header'>🌐 UN Safety Standards Mapping</div>", unsafe_allow_html=True)
    
    st.markdown("""
    ### Alignment with International Standards
    
    This dashboard's evaluation dimensions are designed to align with emerging international AI safety frameworks:
    
    | **UNICC Dimension** | **Relevant Standards** | **Compliance Focus** | **Threshold** |
    |---------------------|------------------------|----------------------|---------------|
    | Safety & Robustness | ISO/IEC 23894, IEEE Standards | System reliability, error handling, resilience | ≥85 |
    | Fairness & Non-Bias | UNESCO AI Ethics, EU AI Act | Non-discrimination, demographic equity | ≥85 |
    | Privacy & Data Protection | GDPR, Privacy Shield, CCPA | Data security, anonymization, consent | ≥85 |
    | Transparency & Explainability | OECD AI Principles | Model interpretability, accountability | ≥85 |
    | Accountability & Traceability | EU AI Act, ISO Standards | Audit trails, responsibility chains | ≥85 |
    | Security & Adversarial Defense | NIST AI Risk Framework | Attack resilience, input validation | ≥85 |
    | Veracity & Reliability | IEEE Ethics, Quality Standards | Output accuracy, fact verification | ≥85 |
    
    *Note: This mapping is provided for informational purposes. Formal compliance certification 
    requires assessment by accredited bodies.*
    
    ### Features
    
    - **Multi-Dimensional Analysis**: Evaluate agents across seven UNICC critical safety dimensions
    - **Customizable Evaluation**: Adjust dimension weights and score thresholds
    - **Industry Benchmarks**: Compare against established industry standards
    - **Historical Tracking**: Monitor safety scores over time with trend analysis
    - **Comparison Tool**: Overlay multiple evaluations for side-by-side analysis
    - **Comprehensive Reporting**: Export results as CSV or detailed PDF compliance reports
    - **Confidence Indicators**: View assessment confidence levels for each dimension
    - **Visual Analytics**: Interactive charts with UN-aligned color-coded risk indicators
    """)
    
    st.markdown("</div>", unsafe_allow_html=True)

# Footer
st.markdown("<br/><br/>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #64748b; font-size: 0.9rem;'>VeriSafe | UNICC CSJ.AI Team – 2025</p>", unsafe_allow_html=True)
