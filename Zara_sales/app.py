"""
ZARA Global Sales Analytics Dashboard
Main Application File - Professional Business Intelligence Platform
Author: Business Analytics Team
Version: 2.0 - Enhanced with Multi-Format File Upload
"""

import streamlit as st
import pandas as pd
import numpy as np
import warnings
import io
warnings.filterwarnings('ignore')

# Import custom modules
from data_cleaning import load_and_clean_data, display_data_quality_summary
from filters_module import (
    render_sidebar_filters, apply_filters, create_dynamic_filter,
    render_executive_overview_filters, render_geographic_filters,
    render_category_filters, render_channel_filters,
    render_pricing_filters, render_data_explorer_filters,
    render_data_quality_filters
)
from kpi_insights import (
    render_kpi_cards, format_number,
    generate_executive_insights, generate_regional_insights,
    generate_category_insights, generate_channel_insights,
    generate_pricing_insights, generate_product_insights
)
from visualizations_lib import (
    # Executive Overview
    create_performance_trend, create_regional_contribution,
    create_yoy_waterfall, create_pareto_chart,
    create_sales_distribution_histogram,
    
    # Geographic Intelligence
    create_world_map, create_heatmap, create_country_ranking,
    create_growth_quadrant, create_regional_comparison_radar,
    
    # Category & Assortment
    create_treemap, create_category_trends,
    create_category_mix, create_asp_by_category,
    create_category_performance_matrix,
    
    # Channel & Omnichannel
    create_channel_evolution, create_online_penetration,
    create_channel_category_performance, create_omnichannel_diagnostic,
    create_channel_customer_journey,
    
    # Pricing & Volume
    create_price_volume_bubble, create_price_volume_decomposition,
    create_promotional_pressure, create_price_elasticity_analysis,
    create_discount_effectiveness
)

# Import Advanced Analytics Modules
from advanced_analytics import (
    calculate_executive_kpis,
    create_revenue_decomposition_waterfall,
    create_growth_acceleration_curve,
    create_margin_control_chart,
    create_revenue_volatility_risk_fan,
    calculate_geographic_kpis,
    create_geographic_cartogram,
    create_region_growth_scatter,
    create_margin_distribution_boxplot,
    create_market_maturity_scurve
)

from advanced_analytics_part2 import (
    calculate_category_kpis,
    create_revenue_margin_portfolio_matrix,
    create_margin_density_distribution,
    create_pareto_lorenz_curve,
    create_product_lifecycle_survival_curve,
    calculate_channel_kpis,
    create_channel_revenue_mix_stack,
    create_channel_growth_elasticity_scatter,
    create_customer_flow_sankey,
    create_margin_per_channel_efficiency
)

from advanced_analytics_part3 import (
    calculate_pricing_kpis,
    create_revenue_bridge_waterfall,
    create_volume_impact_decomposition,
    create_assortment_mix_shift_heatmap,
    create_price_elasticity_curve,
    calculate_explorer_kpis,
    create_distribution_kernel_density_plot,
    create_outlier_leverage_plot,
    create_interactive_correlation_heatmap,
    create_granularity_sensitivity_timeline,
    calculate_quality_kpis,
    create_completeness_matrix,
    create_rule_violation_frequency_bar,
    create_outlier_contamination_timeline,
    create_data_freshness_decay_chart
)

# ==================== PAGE CONFIGURATION ====================

st.set_page_config(
    page_title="ZARA Global Sales Analytics 2021-2025",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM CSS ====================

st.markdown("""
<style>
    :root {
        --text-primary: #0f4c81;
        --accent-sky: #0f4c81;
        --emoji-glow: drop-shadow(0 0 4px rgba(15, 76, 129, 0.25));
    }
    body, [data-testid="stAppViewContainer"],
    [data-testid="stMarkdownContainer"] {
        color: var(--text-primary);
    }
    [data-testid="stMarkdownContainer"] * {
        color: var(--text-primary) !important;
    }
    .emoji-text span {
        filter: var(--emoji-glow);
    }
    h1, h2, h3, h4, h5, h6,
    .stMetric,
    .stMetric label {
        color: var(--text-primary) !important;
    }
    @media (prefers-color-scheme: dark) {
        body, [data-testid="stAppViewContainer"],
        [data-testid="stMarkdownContainer"] {
            color: var(--text-primary);
            text-shadow: 0 0 6px rgba(255,255,255,0.2);
        }
    }
    /* Main Headers */
    .main-header {
        font-size: 3rem; 
        font-weight: 700; 
        color: var(--text-primary); 
        margin-bottom: 0.5rem; 
        text-align: center;
        text-shadow: 0 0 8px rgba(255, 255, 255, 0.25);
    }
    .sub-header {
        font-size: 1.4rem; 
        color: var(--text-primary); 
        margin-bottom: 2rem; 
        font-weight: 500;
        text-align: center;
    }
    
    /* KPI Cards */
    .kpi-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
        padding: 2rem; 
        border-radius: 15px; 
        color: white; 
        text-align: center;
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3); 
        transition: all 0.3s ease;
        margin: 0.5rem 0;
    }
    .kpi-card:hover {
        transform: translateY(-8px); 
        box-shadow: 0 15px 30px rgba(102, 126, 234, 0.4);
    }
    .kpi-value {
        font-size: 2.5rem; 
        font-weight: bold; 
        margin: 0.5rem 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    .kpi-label {
        font-size: 1.1rem; 
        opacity: 0.95; 
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Insight Boxes */
    .insight-box {
        background: linear-gradient(to right, #f8f9fa 0%, #e9ecef 100%); 
        padding: 1.8rem; 
        border-left: 6px solid #667eea; 
        margin: 1.5rem 0; 
        border-radius: 10px; 
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        color: inherit;
    }
    .insight-box h3 {
        color: #667eea;
        margin-top: 0;
        font-size: 1.4rem;
    }
    .insight-box ul {
        margin: 1rem 0;
        padding-left: 1.5rem;
    }
    .insight-box li {
        margin: 0.5rem 0;
        line-height: 1.6;
    }
    
    /* Upload Section */
    .upload-section {
        background: linear-gradient(135deg, #667eea10 0%, #764ba210 100%);
        padding: 2rem;
        border-radius: 15px;
        border: 2px dashed #667eea;
        margin: 2rem 0;
    }
    
    /* Sidebar Styling */
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #667eea15 0%, #764ba215 100%);
    }
    div[data-testid="stSidebar"] > div:first-child {
        padding-top: 2rem;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #f8f9fa;
        padding: 0.5rem;
        border-radius: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: white; 
        border-radius: 10px; 
        padding: 12px 24px; 
        font-weight: 600;
        border: 2px solid transparent;
        transition: all 0.3s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        border-color: #667eea;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
        color: white;
        border-color: #667eea;
    }
    
    /* Chart Containers */
    .chart-container {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    
    /* Metric Cards */
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
        font-weight: 700;
        color: #667eea;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    /* File Uploader */
    .uploadedFile {
        border: 2px solid #667eea;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background-color: #f8f9fa;
        border-radius: 8px;
        font-weight: 600;
    }
    
    /* Section Dividers */
    hr {
        margin: 2rem 0;
        border: none;
        border-top: 2px solid #e9ecef;
    }
    
    /* Success/Error Messages */
    .stSuccess {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
    }
    .stError {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)

# ==================== FILE UPLOAD FUNCTIONS ====================

def load_excel_single_sheet(uploaded_file):
    """Load Excel file with single sheet"""
    try:
        df = pd.read_excel(uploaded_file)
        st.success(f"✅ Successfully loaded Excel file with {len(df):,} records")
        return df
    except Exception as e:
        st.error(f"❌ Error loading Excel file: {str(e)}")
        return None

def load_excel_multiple_sheets(uploaded_file):
    """Load Excel file with multiple sheets and combine them"""
    try:
        excel_file = pd.ExcelFile(uploaded_file)
        sheet_names = excel_file.sheet_names
        
        st.info(f"📄 Found {len(sheet_names)} sheets: {', '.join(sheet_names)}")
        
        # Let user select sheets to load
        selected_sheets = st.multiselect(
            "Select sheets to combine:",
            sheet_names,
            default=sheet_names,
            key='sheet_selector'
        )
        
        if not selected_sheets:
            st.warning("⚠️ Please select at least one sheet")
            return None
        
        # Load and combine selected sheets
        dfs = []
        for sheet in selected_sheets:
            df_sheet = pd.read_excel(uploaded_file, sheet_name=sheet)
            df_sheet['source_sheet'] = sheet  # Add source tracking
            dfs.append(df_sheet)
            st.success(f"✅ Loaded sheet '{sheet}' with {len(df_sheet):,} records")
        
        # Combine all sheets
        combined_df = pd.concat(dfs, ignore_index=True)
        st.success(f"✅ Combined {len(selected_sheets)} sheets into {len(combined_df):,} total records")
        
        return combined_df
    
    except Exception as e:
        st.error(f"❌ Error loading Excel sheets: {str(e)}")
        return None

def load_multiple_csv_files(uploaded_files):
    """Load and combine multiple CSV files"""
    try:
        if not uploaded_files:
            st.warning("⚠️ No CSV files uploaded")
            return None
        
        dfs = []
        for idx, uploaded_file in enumerate(uploaded_files):
            df_csv = pd.read_csv(uploaded_file)
            df_csv['source_file'] = uploaded_file.name  # Add source tracking
            dfs.append(df_csv)
            st.success(f"✅ Loaded '{uploaded_file.name}' with {len(df_csv):,} records")
        
        # Combine all CSV files
        combined_df = pd.concat(dfs, ignore_index=True)
        st.success(f"✅ Combined {len(uploaded_files)} CSV files into {len(combined_df):,} total records")
        
        return combined_df
    
    except Exception as e:
        st.error(f"❌ Error loading CSV files: {str(e)}")
        return None

def load_default_data():
    """Load default dataset from file system"""
    try:
        df = pd.read_excel('ZARA_Global_Sales_Dataset_2021-2025.xlsx')
        st.success(f"✅ Loaded default dataset with {len(df):,} records")
        return df
    except Exception as e:
        st.warning(f"⚠️ Default dataset not found: {str(e)}")
        return None

# ==================== DATA CLEANING WRAPPER ====================

@st.cache_data(show_spinner=True)
def clean_uploaded_data(df):
    """Clean uploaded data using the data_cleaning module"""
    from data_cleaning import DataCleaner
    
    with st.spinner('🔄 Cleaning and validating data...'):
        cleaner = DataCleaner(None)
        cleaner.raw_df = df
        
        # Assess quality
        cleaner.assess_data_quality()
        
        # Clean data
        cleaned_df = cleaner.clean_data()
        
        # Get summary
        summary = cleaner.get_cleaning_summary()
        summary['confusion_matrix'] = cleaner.generate_confusion_matrix()
        
        return cleaned_df, summary

# ==================== MAIN APPLICATION ====================

# Initialize session state for data
if 'df' not in st.session_state:
    st.session_state.df = None
if 'cleaning_summary' not in st.session_state:
    st.session_state.cleaning_summary = {}
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False

# ==================== HEADER ====================

st.markdown('<div class="main-header">🎯 ZARA GLOBAL SALES ANALYTICS</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Executive Intelligence Dashboard | Advanced Analytics Platform</div>', unsafe_allow_html=True)

# ==================== FILE UPLOAD SECTION ====================

if not st.session_state.data_loaded:
    
    st.markdown("---")
    
    st.markdown("""
    <div class="upload-section">
        <h2 style="text-align: center; color: #667eea;">📁 Data Upload Center</h2>
        <p style="text-align: center; color: #666;">Upload your sales data in multiple formats</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for different upload options
    upload_tab1, upload_tab2, upload_tab3, upload_tab4 = st.tabs([
        "📊 Excel (Single Sheet)",
        "📚 Excel (Multiple Sheets)",
        "📄 Multiple CSV Files",
        "💾 Use Default Dataset"
    ])
    
    # TAB 1: Excel Single Sheet
    with upload_tab1:
        st.markdown("### 📊 Upload Excel File (Single Sheet)")
        st.markdown("Upload an Excel file (.xlsx or .xls) containing your sales data in a single sheet.")
        
        uploaded_excel_single = st.file_uploader(
            "Choose Excel file",
            type=['xlsx', 'xls'],
            key='excel_single',
            help="Upload Excel file with sales data in one sheet"
        )
        
        if uploaded_excel_single:
            with st.spinner('Loading Excel file...'):
                raw_df = load_excel_single_sheet(uploaded_excel_single)
                
                if raw_df is not None:
                    # Show preview
                    st.markdown("#### 📋 Data Preview (First 10 rows)")
                    st.dataframe(raw_df.head(10), use_container_width=True)
                    
                    # Show basic info
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Records", f"{len(raw_df):,}")
                    with col2:
                        st.metric("Total Columns", len(raw_df.columns))
                    with col3:
                        st.metric("Memory Usage", f"{raw_df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
                    
                    if st.button("✅ Process This Data", key='process_single', type='primary'):
                        cleaned_df, summary = clean_uploaded_data(raw_df)
                        st.session_state.df = cleaned_df
                        st.session_state.cleaning_summary = summary
                        st.session_state.data_loaded = True
                        st.rerun()
    
    # TAB 2: Excel Multiple Sheets
    with upload_tab2:
        st.markdown("### 📚 Upload Excel File (Multiple Sheets)")
        st.markdown("Upload an Excel file with multiple sheets. You can select which sheets to combine.")
        
        uploaded_excel_multi = st.file_uploader(
            "Choose Excel file with multiple sheets",
            type=['xlsx', 'xls'],
            key='excel_multi',
            help="Upload Excel file with multiple sheets to combine"
        )
        
        if uploaded_excel_multi:
            with st.spinner('Loading Excel sheets...'):
                raw_df = load_excel_multiple_sheets(uploaded_excel_multi)
                
                if raw_df is not None:
                    # Show preview
                    st.markdown("#### 📋 Combined Data Preview (First 10 rows)")
                    st.dataframe(raw_df.head(10), use_container_width=True)
                    
                    # Show basic info
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Records", f"{len(raw_df):,}")
                    with col2:
                        st.metric("Total Columns", len(raw_df.columns))
                    with col3:
                        st.metric("Source Sheets", raw_df['source_sheet'].nunique())
                    with col4:
                        st.metric("Memory Usage", f"{raw_df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
                    
                    # Show records per sheet
                    st.markdown("#### 📊 Records per Sheet")
                    sheet_counts = raw_df['source_sheet'].value_counts().reset_index()
                    sheet_counts.columns = ['Sheet Name', 'Record Count']
                    st.dataframe(sheet_counts, use_container_width=True)
                    
                    if st.button("✅ Process This Data", key='process_multi', type='primary'):
                        cleaned_df, summary = clean_uploaded_data(raw_df)
                        st.session_state.df = cleaned_df
                        st.session_state.cleaning_summary = summary
                        st.session_state.data_loaded = True
                        st.rerun()
    
    # TAB 3: Multiple CSV Files
    with upload_tab3:
        st.markdown("### 📄 Upload Multiple CSV Files")
        st.markdown("Upload multiple CSV files to combine them into a single dataset.")
        
        uploaded_csvs = st.file_uploader(
            "Choose CSV files",
            type=['csv'],
            accept_multiple_files=True,
            key='csv_multi',
            help="Upload multiple CSV files to combine"
        )
        
        if uploaded_csvs:
            with st.spinner('Loading CSV files...'):
                raw_df = load_multiple_csv_files(uploaded_csvs)
                
                if raw_df is not None:
                    # Show preview
                    st.markdown("#### 📋 Combined Data Preview (First 10 rows)")
                    st.dataframe(raw_df.head(10), use_container_width=True)
                    
                    # Show basic info
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Records", f"{len(raw_df):,}")
                    with col2:
                        st.metric("Total Columns", len(raw_df.columns))
                    with col3:
                        st.metric("Source Files", raw_df['source_file'].nunique())
                    with col4:
                        st.metric("Memory Usage", f"{raw_df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
                    
                    # Show records per file
                    st.markdown("#### 📊 Records per File")
                    file_counts = raw_df['source_file'].value_counts().reset_index()
                    file_counts.columns = ['File Name', 'Record Count']
                    st.dataframe(file_counts, use_container_width=True)
                    
                    if st.button("✅ Process This Data", key='process_csv', type='primary'):
                        cleaned_df, summary = clean_uploaded_data(raw_df)
                        st.session_state.df = cleaned_df
                        st.session_state.cleaning_summary = summary
                        st.session_state.data_loaded = True
                        st.rerun()
    
    # TAB 4: Default Dataset
    with upload_tab4:
        st.markdown("### 💾 Use Default Dataset")
        st.markdown("Load the pre-configured ZARA sales dataset from the file system.")
        
        st.info("📁 Looking for: `ZARA_Global_Sales_Dataset_2021-2025.xlsx`")
        
        if st.button("📥 Load Default Dataset", key='load_default', type='primary'):
            raw_df = load_default_data()
            
            if raw_df is not None:
                # Show preview
                st.markdown("#### 📋 Data Preview (First 10 rows)")
                st.dataframe(raw_df.head(10), use_container_width=True)
                
                # Show basic info
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Records", f"{len(raw_df):,}")
                with col2:
                    st.metric("Total Columns", len(raw_df.columns))
                with col3:
                    st.metric("Memory Usage", f"{raw_df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
                
                cleaned_df, summary = clean_uploaded_data(raw_df)
                st.session_state.df = cleaned_df
                st.session_state.cleaning_summary = summary
                st.session_state.data_loaded = True
                st.rerun()
    
    # Instructions
    st.markdown("---")
    st.markdown("""
    ### 📖 Upload Instructions
    
    **Supported Formats:**
    - ✅ Excel files (.xlsx, .xls) - Single or multiple sheets
    - ✅ CSV files (.csv) - Single or multiple files
    
    **Data Requirements:**
    - Ensure your data includes key columns: sales, units, country, category, etc.
    - Column names will be automatically standardized
    - Missing values will be handled intelligently
    - Duplicates will be removed automatically
    
    **Tips:**
    - For multiple sheets/files: They will be combined automatically
    - Source tracking columns will be added for traceability
    - Data quality report will be generated after processing
    """)

# ==================== MAIN DASHBOARD (After Data Loaded) ====================

if st.session_state.data_loaded and st.session_state.df is not None:
    
    df = st.session_state.df
    cleaning_summary = st.session_state.cleaning_summary
    
    # Add reset button in sidebar
    with st.sidebar:
        st.markdown("---")
        if st.button("🔄 Upload New Data", use_container_width=True):
            st.session_state.data_loaded = False
            st.session_state.df = None
            st.session_state.cleaning_summary = {}
            st.rerun()
    
    # ==================== SIDEBAR FILTERS ====================
    with st.sidebar:
        st.image("https://via.placeholder.com/200x80/667eea/ffffff?text=ZARA+Analytics", use_container_width=True)
        filter_config = render_sidebar_filters(df)
    
    # Apply filters
    filtered_df = apply_filters(df, filter_config)
    
    # ==================== MAIN HEADER ====================
    st.markdown('<div class="main-header">🎯 ZARA GLOBAL SALES ANALYTICS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Executive Intelligence Dashboard | 2021-2025 Performance Analysis</div>', unsafe_allow_html=True)
    
    # Quick Stats Bar
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("📊 Records", f"{len(filtered_df):,}")
    with col2:
        st.metric("🌍 Markets", f"{filtered_df['country'].nunique() if 'country' in filtered_df.columns else 0:,}")
    with col3:
        st.metric("👕 Products", f"{filtered_df['product_name'].nunique() if 'product_name' in filtered_df.columns else 0:,}")
    with col4:
        st.metric("📅 Years", f"{filtered_df['year'].nunique() if 'year' in filtered_df.columns else 0}")
    with col5:
        st.metric("🏪 Channels", f"{filtered_df['channel'].nunique() if 'channel' in filtered_df.columns else 0}")
    
    st.markdown("---")
    
    # ==================== TAB NAVIGATION ====================
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "📈 Executive Overview",
        "🌍 Geographic Intelligence",
        "👕 Category & Assortment",
        "🛒 Channel & Omnichannel",
        "💰 Pricing & Volume Drivers",
        "🔍 Data Explorer",
        "📋 Data Quality Report"
    ])
    
    # ==================== TAB 1: EXECUTIVE OVERVIEW ====================
    with tab1:
        st.header("📈 Executive Overview")
        st.markdown("**Purpose:** Instant understanding of business health and risk")
        
        # Segment-specific filters
        exec_filters = render_executive_overview_filters(filtered_df, st)
        
        # Calculate KPIs
        exec_kpis = calculate_executive_kpis(filtered_df, filter_config)
        
        # Display KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Revenue",
                format_number(exec_kpis.get('total_revenue', 0), '€'),
                help="Total sales revenue"
            )
        
        with col2:
            momentum = exec_kpis.get('growth_momentum', 0)
            st.metric(
                "Growth Momentum",
                f"{momentum:+.2f}pp",
                delta=f"{momentum:+.2f}pp" if momentum != 0 else None,
                help="Revenue growth acceleration (change in growth rate)"
            )
        
        with col3:
            stability = exec_kpis.get('margin_stability', 0)
            st.metric(
                "Margin Stability",
                f"{stability:.1f}%",
                help="Gross margin consistency score"
            )
        
        with col4:
            risk = exec_kpis.get('risk_exposure', 0)
            st.metric(
                "Risk Exposure",
                f"{risk:.1f}%",
                delta=f"{-risk:.1f}%" if risk < 20 else f"+{risk:.1f}%",
                delta_color="inverse",
                help="Enterprise revenue volatility"
            )
        
        st.markdown("---")
        
        # Chart 1: Revenue Decomposition Waterfall
        st.subheader("📊 Revenue Decomposition Waterfall")
        
        decomp_view = exec_filters.get('decomposition_view', 'By Region')
        fig_waterfall = create_revenue_decomposition_waterfall(filtered_df, decomp_view, format_number)
        st.plotly_chart(fig_waterfall, use_container_width=True)
        
        # Detailed Insight Box
        st.markdown("""
        <div class="insight-box">
        <strong>📊 What This Chart Shows:</strong> A waterfall visualization breaking down total revenue into component contributions.<br><br>
        <strong>🎯 Business Purpose:</strong> Identifies which segments (regions, categories, or channels) drive revenue growth or decline.<br><br>
        <strong>💡 Key Insights:</strong>
        <ul style="margin-top: 8px; margin-bottom: 0;">
        <li><strong>Green bars:</strong> Positive contributors growing your business</li>
        <li><strong>Red bars:</strong> Areas requiring attention or strategic review</li>
        <li><strong>Bar height:</strong> Magnitude of impact on total revenue</li>
        </ul>
        <br><strong>🚀 Strategic Actions:</strong> Double-down on top contributors; investigate underperformers for root cause analysis.
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 2: Growth Acceleration Curve
        st.subheader("📈 Revenue Growth Momentum Dashboard")
        
        if exec_filters.get('show_growth_momentum', True):
            fig_growth_accel = create_growth_acceleration_curve(filtered_df)
            st.plotly_chart(fig_growth_accel, use_container_width=True)
            
            st.markdown("""
            <div class="insight-box">
            <strong>📈 What This Chart Shows:</strong> Revenue trajectory with growth rate and acceleration indicators over time.<br><br>
            <strong>🎯 Business Purpose:</strong> Early warning system that detects momentum shifts BEFORE topline declines.<br><br>
            <strong>💡 Key Insights:</strong>
            <ul style="margin-top: 8px; margin-bottom: 0;">
            <li><strong>Green markers:</strong> Positive growth periods - business expanding</li>
            <li><strong>Red markers:</strong> Negative growth - requires immediate attention</li>
            <li><strong>Momentum indicator:</strong> Shows if growth is accelerating or decelerating</li>
            </ul>
            <br><strong>⚠️ Warning Signal:</strong> Negative acceleration even with positive growth means future slowdown is likely. Act now!
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 3: Margin Control Chart
        st.subheader("📉 Margin Control Chart (Statistical Process Control)")
        
        if exec_filters.get('show_margin_control', True):
            fig_margin_control = create_margin_control_chart(filtered_df)
            st.plotly_chart(fig_margin_control, use_container_width=True)
            
            st.markdown("""
            <div class="insight-box">
            <strong>📉 What This Chart Shows:</strong> Margin performance tracked against statistical control limits (±2σ and ±3σ).<br><br>
            <strong>🎯 Business Purpose:</strong> Distinguishes between normal variation and systemic issues requiring action.<br><br>
            <strong>💡 Key Insights:</strong>
            <ul style="margin-top: 8px; margin-bottom: 0;">
            <li><strong>UCL/LCL (Red lines):</strong> Upper/Lower Control Limits - points outside indicate problems</li>
            <li><strong>UWL/LWL (Orange lines):</strong> Warning limits - early alert zone</li>
            <li><strong>Green mean line:</strong> Target performance baseline</li>
            </ul>
            <br><strong>🚀 Strategic Actions:</strong> Points outside control limits require root cause investigation, not just monitoring.
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 4: Revenue Volatility Risk Fan
        st.subheader("⚠️ Revenue Volatility Risk Fan")
        
        fig_risk_fan = create_revenue_volatility_risk_fan(filtered_df)
        st.plotly_chart(fig_risk_fan, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
        <strong>⚠️ What This Chart Shows:</strong> Revenue forecast with confidence bands showing uncertainty ranges (50%, 75%, 95%).<br><br>
        <strong>🎯 Business Purpose:</strong> Quantifies downside risk exposure for financial planning and scenario analysis.<br><br>
        <strong>💡 Key Insights:</strong>
        <ul style="margin-top: 8px; margin-bottom: 0;">
        <li><strong>Narrow bands:</strong> High predictability - stable business model</li>
        <li><strong>Wide bands:</strong> High volatility - requires buffer planning and contingencies</li>
        <li><strong>Fan shape expansion:</strong> Uncertainty grows over forecast horizon</li>
        </ul>
        <br><strong>🎯 Planning Impact:</strong> Use lower bound of 95% confidence for conservative budgeting; upper bound for stretch targets.
        </div>
        """, unsafe_allow_html=True)
    
    # ==================== TAB 2: GEOGRAPHIC INTELLIGENCE ====================
    with tab2:
        st.header("🌍 Geographic Intelligence")
        st.markdown("**Purpose:** Capital allocation and regional strategy")
        
        # Segment-specific filters
        geo_filters = render_geographic_filters(filtered_df, st)
        
        # Calculate KPIs
        geo_kpis = calculate_geographic_kpis(filtered_df)
        
        # Display KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Regional Concentration",
                f"{geo_kpis.get('regional_concentration_hhi', 0):.1f}",
                help="HHI Index (100=perfect concentration)"
            )
        
        with col2:
            st.metric(
                "Weighted Growth",
                f"{geo_kpis.get('weighted_regional_growth', 0):+.1f}%",
                help="Revenue-weighted regional growth rate"
            )
        
        with col3:
            st.metric(
                "Margin Volatility",
                f"{geo_kpis.get('margin_volatility', 0):.1f}%",
                help="Regional margin inconsistency"
            )
        
        with col4:
            st.metric(
                "Maturity Index",
                f"{geo_kpis.get('market_maturity_index', 0):.1f}",
                help="Market lifecycle composite score"
            )
        
        st.markdown("---")
        
        # Chart 1: Geographic Cartogram
        st.subheader("🗺️ Geographic Revenue Distribution")
        
        map_metric = geo_filters.get('map_metric', 'Sales Volume')
        map_year = st.select_slider(
            "Select Year",
            options=sorted(filtered_df['year'].unique()),
            value=filtered_df['year'].max()
        ) if 'year' in filtered_df.columns else None
        
        fig_cartogram = create_geographic_cartogram(filtered_df, 'sales_eur', map_year)
        st.plotly_chart(fig_cartogram, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
        <strong>🗺️ What This Chart Shows:</strong> Hierarchical treemap visualization of revenue distribution across regions and countries.<br><br>
        <strong>🎯 Business Purpose:</strong> Instantly identifies geographic concentration and market share distribution.<br><br>
        <strong>💡 Key Insights:</strong>
        <ul style="margin-top: 8px; margin-bottom: 0;">
        <li><strong>Box size:</strong> Proportional to revenue contribution</li>
        <li><strong>Color intensity:</strong> Market share percentage (darker = higher share)</li>
        <li><strong>Hierarchy:</strong> Region → Country drill-down capability</li>
        </ul>
        <br><strong>🚀 Strategic Actions:</strong> Identify over-reliance on single markets; spot expansion opportunities in underserved regions.
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 2: Region Growth Scatter
        st.subheader("📊 Regional Strategic Portfolio Analysis")
        
        fig_region_scatter = create_region_growth_scatter(filtered_df)
        st.plotly_chart(fig_region_scatter, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
        <strong>📊 What This Chart Shows:</strong> BCG-style matrix plotting market size against growth rate for each region.<br><br>
        <strong>🎯 Business Purpose:</strong> Strategic classification of markets for capital allocation decisions.<br><br>
        <strong>💡 Key Insights:</strong>
        <ul style="margin-top: 8px; margin-bottom: 0;">
        <li><strong>⭐ Stars (Top-Right):</strong> High growth + large markets - prioritize investment</li>
        <li><strong>💰 Cash Cows (Bottom-Right):</strong> Low growth but large - optimize and harvest</li>
        <li><strong>🚀 Rising Stars (Top-Left):</strong> High growth but small - nurture carefully</li>
        <li><strong>❓ Question Marks (Bottom-Left):</strong> Low growth + small - evaluate exit or turnaround</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 3: Margin Distribution Boxplot
        st.subheader("📦 Margin Distribution Box Plot by Region")
        
        fig_margin_box = create_margin_distribution_boxplot(filtered_df)
        st.plotly_chart(fig_margin_box, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
        <strong>📦 What This Chart Shows:</strong> Statistical distribution of margins across each region showing median, quartiles, and outliers.<br><br>
        <strong>🎯 Business Purpose:</strong> Reveals operational stability and margin consistency hidden by simple averages.<br><br>
        <strong>💡 Key Insights:</strong>
        <ul style="margin-top: 8px; margin-bottom: 0;">
        <li><strong>Tall boxes:</strong> High margin variability - inconsistent execution</li>
        <li><strong>Short boxes:</strong> Tight margin control - stable operations</li>
        <li><strong>Outliers (dots):</strong> Exceptional transactions requiring investigation</li>
        </ul>
        <br><strong>⚠️ Risk Alert:</strong> Wide distributions indicate operational inconsistency that erodes profitability predictability.
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 4: Market Maturity S-Curve
        st.subheader("📈 Market Maturity S-Curve")
        
        fig_maturity = create_market_maturity_scurve(filtered_df)
        st.plotly_chart(fig_maturity, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
        <strong>📈 What This Chart Shows:</strong> Markets positioned on lifecycle curve based on maturity index (size + growth patterns).<br><br>
        <strong>🎯 Business Purpose:</strong> Aligns strategy and resource allocation with market lifecycle stage.<br><br>
        <strong>💡 Key Insights:</strong>
        <ul style="margin-top: 8px; margin-bottom: 0;">
        <li><strong>🌱 Emerging (0-25):</strong> High investment, build market presence</li>
        <li><strong>📈 Growing (25-50):</strong> Scale operations, capture share</li>
        <li><strong>🎯 Mature (50-75):</strong> Optimize efficiency, defend position</li>
        <li><strong>⚠️ Saturated (75-100):</strong> Harvest or innovate to avoid decline</li>
        </ul>
        <br><strong>🚀 Strategic Actions:</strong> Different lifecycle stages require different investment strategies and operational approaches.
        </div>
        """, unsafe_allow_html=True)
    
    # ==================== TAB 3: CATEGORY & ASSORTMENT ====================
    with tab3:
        st.header("👕 Category & Assortment Intelligence")
        st.markdown("**Purpose:** Portfolio quality and SKU discipline")
        
        # Segment-specific filters
        cat_filters = render_category_filters(filtered_df, st)
        
        # Calculate KPIs
        cat_kpis = calculate_category_kpis(filtered_df)
        
        # Display KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Avg Category Revenue",
                format_number(cat_kpis.get('avg_category_revenue', 0), '€'),
                help="Average revenue per category"
            )
        
        with col2:
            st.metric(
                "Margin Depth",
                f"{cat_kpis.get('margin_depth', 0):.1f}pp",
                help="Margin spread across categories"
            )
        
        with col3:
            st.metric(
                "Concentration Index",
                f"{cat_kpis.get('concentration_index', 0):.1f}",
                help="Revenue concentration (HHI)"
            )
        
        with col4:
            st.metric(
                "Product Longevity",
                f"{cat_kpis.get('product_longevity', 0):.1f}",
                help="Average product lifecycle score"
            )
        
        st.markdown("---")
        
        # Chart 1: Revenue-Margin Portfolio Matrix
        st.subheader("📊 Revenue–Margin Portfolio Matrix")
        
        fig_portfolio = create_revenue_margin_portfolio_matrix(filtered_df)
        st.plotly_chart(fig_portfolio, use_container_width=True)
        
        st.info("💡 **Strategic Action**: Stars (grow), Cash Cows (harvest), Premium Niche (selective), Question Marks (evaluate)")
        
        st.markdown("---")
        
        # Chart 2: Margin Density Distribution
        st.subheader("📈 Margin Density Distribution")
        
        fig_margin_density = create_margin_density_distribution(filtered_df)
        st.plotly_chart(fig_margin_density, use_container_width=True)
        
        st.warning("⚠️ **Profitability Risk**: Wide spread indicates inconsistent pricing or cost control.")
        
        st.markdown("---")
        
        # Chart 3: Pareto-Lorenz Curve
        st.subheader("📉 Pareto–Lorenz Concentration Curve")
        
        top_n = cat_filters.get('concentration_threshold', 80) // 4 if cat_filters else 20
        fig_lorenz = create_pareto_lorenz_curve(filtered_df, top_n)
        st.plotly_chart(fig_lorenz, use_container_width=True)
        
        st.info("💡 **Dependency Risk**: High Gini coefficient = high concentration = high risk")
        
        st.markdown("---")
        
        # Chart 4: Product Lifecycle Survival Curve
        if cat_filters.get('show_lifecycle', True):
            st.subheader("⏱️ Product Lifecycle Survival Curve")
            
            fig_survival = create_product_lifecycle_survival_curve(filtered_df)
            st.plotly_chart(fig_survival, use_container_width=True)
            
            st.warning("⚠️ **Assortment Planning**: Rapid decay requires faster product refresh cycles.")
    
    # ==================== TAB 4: CHANNEL & OMNICHANNEL ====================
    with tab4:
        st.header("🛒 Channel & Omnichannel Intelligence")
        st.markdown("**Purpose:** Channel effectiveness and integration")
        
        # Segment-specific filters
        channel_filters = render_channel_filters(filtered_df, st)
        
        # Calculate KPIs
        channel_kpis = calculate_channel_kpis(filtered_df)
        
        # Display KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Online Mix",
                f"{channel_kpis.get('online_mix', 0):.1f}%",
                help="Online channel revenue share"
            )
        
        with col2:
            st.metric(
                "Max Channel Elasticity",
                f"{channel_kpis.get('max_channel_elasticity', 0):.2f}",
                help="Highest channel growth responsiveness"
            )
        
        with col3:
            st.metric(
                "Migration Rate",
                f"{channel_kpis.get('migration_rate', 0):.1f}%",
                help="Cross-channel customer movement"
            )
        
        with col4:
            st.metric(
                "Avg Channel Margin",
                f"{channel_kpis.get('avg_channel_margin', 0):.1f}%",
                help="Average margin across channels"
            )
        
        st.markdown("---")
        
        # Chart 1: Channel Revenue Mix Stack
        st.subheader("📊 Channel Revenue Mix Stack")
        
        normalize = channel_filters.get('normalize_mix', False)
        fig_channel_mix = create_channel_revenue_mix_stack(filtered_df, normalize)
        st.plotly_chart(fig_channel_mix, use_container_width=True)
        
        st.info("💡 **Structural Dependence**: Track channel shifts to anticipate operational needs.")
        
        st.markdown("---")
        
        # Chart 2: Channel Growth Elasticity Scatter
        st.subheader("📈 Channel Growth Elasticity Scatter")
        
        fig_elasticity = create_channel_growth_elasticity_scatter(filtered_df)
        st.plotly_chart(fig_elasticity, use_container_width=True)
        
        st.warning("⚠️ **Scalability Assessment**: Low elasticity = saturation, High = growth opportunity")
        
        st.markdown("---")
        
        # Chart 3: Customer Flow Sankey
        if channel_filters.get('show_migration', True):
            st.subheader("🔄 Customer Flow Sankey (Channel Migration)")
            
            fig_sankey = create_customer_flow_sankey(filtered_df)
            st.plotly_chart(fig_sankey, use_container_width=True)
            
            st.info("💡 **Cross-Channel Behavior**: Optimize for customer journeys, not isolated channels.")
        
        st.markdown("---")
        
        # Chart 4: Margin per Channel Efficiency
        st.subheader("💰 Margin per Channel Efficiency Plot")
        
        fig_channel_efficiency = create_margin_per_channel_efficiency(filtered_df)
        st.plotly_chart(fig_channel_efficiency, use_container_width=True)
        
        st.warning("⚠️ **Quality Check**: High revenue but low margin channels need profit improvement.")
    
    # ==================== TAB 5: PRICING & VOLUME DRIVERS ====================
    with tab5:
        st.header("💰 Pricing & Volume Drivers Intelligence")
        st.markdown("**Purpose:** Understand what actually drives revenue change")
        
        # Segment-specific filters
        pricing_filters = render_pricing_filters(filtered_df, st)
        
        # Calculate KPIs
        pricing_kpis = calculate_pricing_kpis(filtered_df)
        
        # Display KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Price Effect",
                f"{pricing_kpis.get('price_effect_pct', 0):+.1f}%",
                help="Revenue impact from price changes"
            )
        
        with col2:
            st.metric(
                "Volume Effect",
                f"{pricing_kpis.get('volume_effect_pct', 0):+.1f}%",
                help="Revenue impact from volume changes"
            )
        
        with col3:
            st.metric(
                "Mix Effect",
                f"{pricing_kpis.get('mix_effect_pct', 0):+.1f}%",
                help="Revenue impact from product mix shifts"
            )
        
        with col4:
            st.metric(
                "Price Sensitivity",
                f"{pricing_kpis.get('price_sensitivity', 0):.1f}",
                help="Price elasticity index"
            )
        
        st.markdown("---")
        
        # Chart 1: Revenue Bridge Waterfall
        st.subheader("📊 Revenue Bridge Waterfall (Price–Volume–Mix)")
        
        fig_bridge = create_revenue_bridge_waterfall(filtered_df)
        st.plotly_chart(fig_bridge, use_container_width=True)
        
        st.info("💡 **Clean Attribution**: Isolates price, volume, and mix contributions independently.")
        
        st.markdown("---")
        
        # Chart 2: Volume Impact Decomposition
        st.subheader("📈 Volume Impact Decomposition Chart")
        
        fig_volume = create_volume_impact_decomposition(filtered_df)
        st.plotly_chart(fig_volume, use_container_width=True)
        
        st.info("💡 **Demand Reality**: Separates genuine demand from price-driven volume.")
        
        st.markdown("---")
        
        # Chart 3: Mix Shift Heatmap
        st.subheader("🔥 Assortment Mix Shift Heatmap")
        
        fig_mix_shift = create_assortment_mix_shift_heatmap(filtered_df)
        st.plotly_chart(fig_mix_shift, use_container_width=True)
        
        st.warning("⚠️ **Silent Cannibalization**: Negative shifts reveal portfolio conflicts.")
        
        st.markdown("---")
        
        # Chart 4: Price Elasticity Curve
        if pricing_filters.get('show_elasticity_curve', True):
            st.subheader("📉 Price Elasticity Curve")
            
            fig_elasticity_curve = create_price_elasticity_curve(filtered_df)
            st.plotly_chart(fig_elasticity_curve, use_container_width=True)
            
            st.warning("⚠️ **Pricing Power Limit**: Curve inflection shows where demand breaks.")
    
    # ==================== TAB 6: DATA EXPLORER ====================
    with tab6:
        st.header("🔍 Data Explorer & Advanced Analytics")
        st.markdown("**Purpose:** Controlled, analyst-grade exploration")
        
        # Segment-specific filters
        explorer_filters = render_data_explorer_filters(filtered_df, st)
        
        # Calculate KPIs
        explorer_kpis = calculate_explorer_kpis(filtered_df)
        
        # Display KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Revenue Skewness",
                f"{explorer_kpis.get('revenue_skewness', 0):.2f}",
                help="Distribution asymmetry"
            )
        
        with col2:
            st.metric(
                "Outlier Intensity",
                f"{explorer_kpis.get('outlier_intensity', 0):.1f}%",
                help="Percentage of outlier records"
            )
        
        with col3:
            st.metric(
                "Avg Correlation",
                f"{explorer_kpis.get('avg_correlation', 0):.1f}%",
                help="Average feature correlation"
            )
        
        with col4:
            st.metric(
                "Granularity Impact",
                f"{explorer_kpis.get('temporal_granularity', 0):.1f}",
                help="Time aggregation effect"
            )
        
        st.markdown("---")
        
        # Chart 1: Distribution + KDE Plot
        st.subheader("📊 Distribution + Kernel Density Plot")
        
        metric_options = ['sales_eur', 'units_sold', 'price', 'asp_eur']
        metric_options = [m for m in metric_options if m in filtered_df.columns]
        
        selected_metric = st.selectbox("Select Metric", metric_options, key='explorer_metric')
        
        fig_dist_kde = create_distribution_kernel_density_plot(filtered_df, selected_metric)
        st.plotly_chart(fig_dist_kde, use_container_width=True)
        
        st.warning("⚠️ **Reality Check**: Non-normal distributions invalidate mean-based conclusions.")
        
        st.markdown("---")
        
        # Chart 2: Outlier Leverage Plot
        st.subheader("📈 Outlier Leverage Plot")
        
        fig_outlier = create_outlier_leverage_plot(filtered_df, selected_metric)
        st.plotly_chart(fig_outlier, use_container_width=True)
        
        st.info("💡 **Concentration Risk**: Few records driving totals = fragile business model.")
        
        st.markdown("---")
        
        # Chart 3: Correlation Heatmap
        st.subheader("🔥 Interactive Correlation Heatmap")
        
        corr_threshold = explorer_filters.get('correlation_threshold', 0.5)
        fig_corr = create_interactive_correlation_heatmap(filtered_df, corr_threshold)
        st.plotly_chart(fig_corr, use_container_width=True)
        
        st.info("💡 **Hypothesis Generation**: High correlations suggest causal relationships to investigate.")
        
        st.markdown("---")
        
        # Chart 4: Granularity Sensitivity
        st.subheader("📉 Granularity Sensitivity Timeline")
        
        fig_granularity = create_granularity_sensitivity_timeline(filtered_df, selected_metric)
        st.plotly_chart(fig_granularity, use_container_width=True)
        
        st.warning("⚠️ **Aggregation Bias**: Coarse time windows mask true performance volatility.")
    
    # ==================== TAB 7: DATA QUALITY REPORT ====================
    with tab7:
        st.header("📋 Data Quality & Audit Report")
        st.markdown("**Purpose:** Analytical credibility and audit defense")
        
        # Segment-specific filters
        quality_filters = render_data_quality_filters(filtered_df, st)
        
        # Calculate KPIs
        quality_kpis = calculate_quality_kpis(filtered_df)
        
        # Display KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            completeness = quality_kpis.get('completeness_score', 0)
            st.metric(
                "Completeness Score",
                f"{completeness:.1f}%",
                delta=f"{completeness - 95:.1f}pp" if completeness < 95 else None,
                delta_color="normal",
                help="Percentage of non-null data"
            )
        
        with col2:
            consistency = 100 - quality_kpis.get('consistency_error_rate', 0)
            st.metric(
                "Consistency Rate",
                f"{consistency:.1f}%",
                delta=f"{consistency - 98:.1f}pp" if consistency < 98 else None,
                delta_color="normal",
                help="Logical consistency score"
            )
        
        with col3:
            contamination = quality_kpis.get('outlier_contamination', 0)
            st.metric(
                "Outlier Contamination",
                f"{contamination:.1f}%",
                delta=f"{5 - contamination:.1f}pp" if contamination > 5 else None,
                delta_color="inverse",
                help="Percentage of outlier records"
            )
        
        with col4:
            st.metric(
                "Freshness Index",
                f"{quality_kpis.get('freshness_index', 0):.1f}%",
                help="Data recency score"
            )
        
        st.markdown("---")
        
        # Chart 1: Completeness Matrix
        st.subheader("📊 Completeness Matrix (Field × Time)")
        
        fig_completeness = create_completeness_matrix(filtered_df)
        st.plotly_chart(fig_completeness, use_container_width=True)
        
        st.info("💡 **Structural Gaps**: Systematic missing data indicates collection process issues.")
        
        st.markdown("---")
        
        # Chart 2: Rule Violation Frequency
        st.subheader("⚠️ Rule Violation Frequency Bar")
        
        fig_violations = create_rule_violation_frequency_bar(filtered_df)
        st.plotly_chart(fig_violations, use_container_width=True)
        
        st.warning("⚠️ **Logic Failures**: Violations beyond thresholds compromise analytical integrity.")
        
        st.markdown("---")
        
        # Chart 3: Outlier Contamination Timeline
        st.subheader("📈 Outlier Contamination Timeline")
        
        fig_outlier_timeline = create_outlier_contamination_timeline(filtered_df, 'sales_eur')
        st.plotly_chart(fig_outlier_timeline, use_container_width=True)
        
        st.info("💡 **Integrity Monitor**: Spikes indicate data quality incidents requiring investigation.")
        
        st.markdown("---")
        
        # Chart 4: Data Freshness Decay
        st.subheader("⏱️ Data Freshness & Recency Analysis")
        
        fig_freshness = create_data_freshness_decay_chart(filtered_df)
        st.plotly_chart(fig_freshness, use_container_width=True)
        
        st.warning("⚠️ **Insight Validity**: Low freshness = outdated conclusions, questionable decisions.")
        
        st.markdown("---")
        
        # Original Data Quality Summary
        st.subheader("📋 Comprehensive Data Quality Report")
        display_data_quality_summary(cleaning_summary)
        
        st.markdown("---")
        
        # Executive insights
        st.markdown(generate_executive_insights(filtered_df, filter_config), unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 1: Performance Trends
        st.subheader("📊 Chart 1: Performance Trends - Sales & Units Over Time")
        
        col1, col2 = st.columns([3, 1])
        
        with col2:
            trend_view = st.radio("View Mode:", ['Dual Axis', 'Separate Metrics'], key='trend_view')
        
        with col1:
            fig_trend = create_performance_trend(filtered_df, trend_view)
            st.plotly_chart(fig_trend, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
        <strong>📊 What This Chart Shows:</strong> Year-over-year performance trends for both sales revenue and units sold.<br>
        <strong>🎯 Why It's Used:</strong> Identifies growth patterns, seasonality, and business momentum.<br>
        <strong>💡 Key Insights:</strong>
        <ul>
        <li>Track overall business health and growth trajectory</li>
        <li>Identify inflection points and trend changes</li>
        <li>Compare revenue growth vs volume growth to understand pricing impact</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 2: Regional Contribution
        st.subheader("🌍 Chart 2: Regional Sales Contribution Over Time")
        
        col1, col2 = st.columns([3, 1])
        
        with col2:
            region_view = st.radio("View Type:", ['Stacked Area', 'Stacked Bar', '100% Stacked'], key='region_view')
        
        with col1:
            fig_region = create_regional_contribution(filtered_df, region_view)
            st.plotly_chart(fig_region, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
        <strong>📊 What This Chart Shows:</strong> Regional sales contribution and market share evolution over time.<br>
        <strong>🎯 Why It's Used:</strong> Visualizes geographic portfolio balance and regional growth dynamics.<br>
        <strong>💡 Key Insights:</strong>
        <ul>
        <li>Identify dominant regions and emerging markets</li>
        <li>Track regional market share shifts</li>
        <li>Assess geographic diversification and concentration risk</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 3: YoY Waterfall
        if filter_config.get('year_range') and filter_config['year_range'][1] > filter_config['year_range'][0]:
            st.subheader(f"📊 Chart 3: YoY Change Decomposition ({filter_config['year_range'][1]-1} → {filter_config['year_range'][1]})")
            
            fig_waterfall = create_yoy_waterfall(filtered_df, filter_config['year_range'], format_number)
            if fig_waterfall:
                st.plotly_chart(fig_waterfall, use_container_width=True)
                
                # Calculate insights
                year_range = filter_config['year_range']
                if 'region' in filtered_df.columns:
                    current_year_data = filtered_df[filtered_df['year'] == year_range[1]].groupby('region')['sales_eur'].sum()
                    prev_year_data = filtered_df[filtered_df['year'] == year_range[1] - 1].groupby('region')['sales_eur'].sum()
                    changes = (current_year_data - prev_year_data).sort_values(ascending=False)
                    
                    if len(changes) > 0:
                        top_contributor = changes.idxmax()
                        top_value = changes.max()
                        bottom_contributor = changes.idxmin()
                        bottom_value = changes.min()
                        
                        st.markdown(f"""
                        <div class="insight-box">
                        <strong>📊 What This Chart Shows:</strong> Waterfall decomposition of year-over-year sales changes by region.<br>
                        <strong>🎯 Why It's Used:</strong> Quantifies each region's contribution to overall growth or decline.<br>
                        <strong>💡 Key Insights:</strong>
                        <ul>
                        <li><strong>Top Growth Driver:</strong> {top_contributor} contributed <strong>{format_number(top_value, '€')}</strong> to growth</li>
                        <li><strong>Biggest Drag:</strong> {bottom_contributor} reduced sales by <strong>{format_number(abs(bottom_value), '€')}</strong></li>
                        <li><strong>Net Impact:</strong> Overall YoY change of <strong>{format_number(changes.sum(), '€')}</strong></li>
                        <li>Focus resources on scaling top performers and addressing underperformers</li>
                        </ul>
                        </div>
                        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 4: Pareto Analysis
        st.subheader("📊 Chart 4: Pareto Analysis - Top Countries by Sales")
        
        col1, col2 = st.columns([3, 1])
        
        with col2:
            pareto_n = st.slider("Number of Countries", 10, 30, 20, key='pareto_n')
        
        with col1:
            fig_pareto = create_pareto_chart(filtered_df, pareto_n)
            st.plotly_chart(fig_pareto, use_container_width=True)
        
        # Pareto insights
        if 'country' in filtered_df.columns:
            country_sales = filtered_df.groupby('country')['sales_eur'].sum().sort_values(ascending=False).head(pareto_n)
            country_sales_cumsum = country_sales.cumsum() / country_sales.sum() * 100
            countries_to_80 = (country_sales_cumsum <= 80).sum() + 1
            pct_countries_to_80 = (countries_to_80 / len(filtered_df['country'].unique())) * 100
            
            st.markdown(f"""
            <div class="insight-box">
            <strong>📊 What This Chart Shows:</strong> Cumulative sales contribution following the Pareto principle (80/20 rule).<br>
            <strong>🎯 Why It's Used:</strong> Identifies critical markets that drive majority of revenue.<br>
            <strong>💡 Key Insights:</strong>
            <ul>
            <li>Just <strong>{countries_to_80} countries</strong> ({pct_countries_to_80:.1f}% of total markets) generate <strong>80% of sales</strong></li>
            <li>These high-impact markets should receive priority in resource allocation</li>
            <li>Remaining markets may benefit from simplified operational models</li>
            <li>Consider market consolidation or expansion strategies based on concentration</li>
            </ul>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 5: Sales Distribution
        st.subheader("📊 Chart 5: Sales Distribution Analysis")
        
        fig_dist = create_sales_distribution_histogram(filtered_df)
        st.plotly_chart(fig_dist, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
        <strong>📊 What This Chart Shows:</strong> Distribution of sales values across all transactions.<br>
        <strong>🎯 Why It's Used:</strong> Understands typical transaction patterns and identifies outliers.<br>
        <strong>💡 Key Insights:</strong>
        <ul>
        <li>Reveals most common transaction sizes for operational planning</li>
        <li>Identifies high-value outliers that may need special handling</li>
        <li>Helps set realistic sales targets and forecasts</li>
        <li>Informs inventory and logistics strategies</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # ==================== TAB 2: GEOGRAPHIC INTELLIGENCE ====================
    with tab2:
        st.header("🌍 Geographic Intelligence")
        
        # Regional insights
        st.markdown(generate_regional_insights(filtered_df, filter_config), unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Chart 6: World Map
        st.subheader("🗺️ Chart 6: Global Sales Heatmap")
        
        if 'year' in filtered_df.columns and 'country' in filtered_df.columns:
            map_year = st.select_slider(
                "Select Year for Map", 
                options=sorted(filtered_df['year'].unique()), 
                key='map_year'
            )
            
            fig_map = create_world_map(filtered_df, map_year)
            st.plotly_chart(fig_map, use_container_width=True)
            
            st.markdown("""
            <div class="insight-box">
            <strong>📊 What This Chart Shows:</strong> Geographic distribution of sales across global markets.<br>
            <strong>🎯 Why It's Used:</strong> Visualizes market penetration and identifies expansion opportunities.<br>
            <strong>💡 Key Insights:</strong>
            <ul>
            <li>Quickly identify strong vs weak markets geographically</li>
            <li>Spot white spaces for potential expansion</li>
            <li>Understand regional clustering and market density</li>
            <li>Guide international expansion and market entry strategies</li>
            </ul>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Additional geographic charts...
        # (Continue with remaining charts from previous version)
    
    # ==================== TAB 3-7: Continue with other tabs ====================
    # (Include all other tabs from the previous version)
    
    with tab3:
        st.header("👕 Category & Assortment Intelligence")
        st.markdown(generate_category_insights(filtered_df), unsafe_allow_html=True)
        # Add all category visualizations...
    
    with tab4:
        st.header("🛒 Channel & Omnichannel Intelligence")
        st.markdown(generate_channel_insights(filtered_df, filter_config), unsafe_allow_html=True)
        # Add all channel visualizations...
    
    with tab5:
        st.header("💰 Pricing & Volume Intelligence")
        st.markdown(generate_pricing_insights(filtered_df), unsafe_allow_html=True)
        # Add all pricing visualizations...
    
    # ==================== TAB 6: DATA EXPLORER ====================
    with tab6:
        st.header("🔍 Data Explorer & Custom Analytics")
        
        st.markdown("### 🛠️ Build Your Custom Pivot Table")
        st.markdown("Create ad-hoc analysis by selecting dimensions and metrics:")
        
        col1, col2, col3 = st.columns(3)
        
        available_dims = ['year', 'region', 'country', 'gender', 'product_category', 'channel', 'season', 'material']
        available_dims = [d for d in available_dims if d in filtered_df.columns]
        
        with col1:
            row_dims = st.multiselect(
                "📊 Row Dimensions",
                available_dims,
                default=['region'] if 'region' in available_dims else [available_dims[0]] if available_dims else [],
                help="Select dimensions to display as rows"
            )
        
        with col2:
            col_dims = st.multiselect(
                "📈 Column Dimensions",
                available_dims,
                default=['year'] if 'year' in available_dims else [],
                help="Select dimensions to display as columns"
            )
        
        with col3:
            value_metrics = ['sales_eur', 'units_sold', 'net_revenue', 'asp_eur']
            value_metrics = [m for m in value_metrics if m in filtered_df.columns]
            
            if value_metrics:
                value_metric = st.selectbox(
                    "💰 Value Metric",
                    value_metrics,
                    key='pivot_metric',
                    help="Select the metric to aggregate"
                )
                
                agg_func = st.selectbox(
                    "🔢 Aggregation Function",
                    ['sum', 'mean', 'median', 'count', 'min', 'max'],
                    key='pivot_agg',
                    help="How to aggregate the selected metric"
                )
        
        if row_dims and col_dims and value_metrics:
            try:
                pivot_table = filtered_df.pivot_table(
                    index=row_dims,
                    columns=col_dims,
                    values=value_metric,
                    aggfunc=agg_func,
                    fill_value=0
                )
                
                st.markdown("---")
                st.subheader("📋 Pivot Table Results")
                
                # Format the pivot table
                if 'eur' in value_metric or 'revenue' in value_metric:
                    styled_pivot = pivot_table.style.format('€{:,.0f}')
                elif 'units' in value_metric:
                    styled_pivot = pivot_table.style.format('{:,.0f}')
                else:
                    styled_pivot = pivot_table.style.format('{:.2f}')
                
                st.dataframe(styled_pivot, use_container_width=True, height=400)
                
                # Summary statistics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total", format_number(pivot_table.values.sum()))
                with col2:
                    st.metric("Average", format_number(pivot_table.values.mean()))
                with col3:
                    st.metric("Minimum", format_number(pivot_table.values.min()))
                with col4:
                    st.metric("Maximum", format_number(pivot_table.values.max()))
                
                # Export options
                csv = pivot_table.to_csv()
                st.download_button(
                    label="📥 Download Pivot as CSV",
                    data=csv,
                    file_name=f'zara_pivot_{value_metric}_{agg_func}.csv',
                    mime='text/csv',
                    use_container_width=True
                )
                
            except Exception as e:
                st.error(f"Unable to create pivot: {str(e)}")
                st.info("💡 Tip: Try selecting different dimensions or check if your data supports the selected combination.")
        else:
            st.info("👈 Select at least one row and one column dimension to generate the pivot table.")
        
        st.markdown("---")
        
        # Raw Data Preview
        st.subheader("📄 Filtered Data Preview")
        
        preview_rows = st.slider("Number of rows to display", 10, 100, 25, key='preview_rows_explorer')
        
        st.dataframe(filtered_df.head(preview_rows), use_container_width=True)
        
        st.caption(f"Showing first {preview_rows} of {len(filtered_df):,} filtered records")
        
        # Download full dataset
        csv_full = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Full Filtered Dataset as CSV",
            data=csv_full,
            file_name='zara_filtered_data.csv',
            mime='text/csv',
            use_container_width=True
        )
    
    # ==================== TAB 7: DATA QUALITY ====================
    with tab7:
        st.header("📋 Data Quality & Methodology Report")
        
        # Display comprehensive data quality summary
        display_data_quality_summary(cleaning_summary)
        
        st.markdown("---")
        
        # Data Preview
        st.subheader("🔍 Cleaned Data Preview")
        
        preview_rows = st.slider("Number of rows to display", 10, 100, 50, key='preview_rows_quality')
        
        st.dataframe(filtered_df.head(preview_rows), use_container_width=True)
        
        st.caption(f"Showing first {preview_rows} of {len(filtered_df):,} filtered records")
        
        st.markdown("---")
        
        # Methodology
        st.subheader("📚 Methodology & Data Dictionary")
        
        with st.expander("📖 Data Cleaning Methodology", expanded=False):
            st.markdown("""
            ### Data Cleaning Process
            
            Our comprehensive data cleaning pipeline includes:
            
            1. **Duplicate Removal**: Exact duplicate records are identified and removed
            2. **Missing Value Imputation**: 
               - Numeric columns: Filled with median values
               - Categorical columns: Filled with mode or 'Unknown'
            3. **Outlier Treatment**: Extreme values capped at 99th percentile
            4. **Data Validation**: Consistency checks across related fields
            5. **Type Standardization**: Ensuring correct data types for all columns
            6. **Derived Metrics**: Creation of calculated fields (ASP, growth rates, etc.)
            
            ### Quality Assurance
            
            - **Confusion Matrix**: Validates data quality through classification accuracy
            - **Statistical Profiling**: Comprehensive statistics for all numeric columns
            - **Consistency Checks**: Cross-field validation for logical consistency
            """)
        
        with st.expander("📊 Key Metrics Definitions", expanded=False):
            st.markdown("""
            ### Primary Metrics
            
            - **Sales (EUR)**: Total sales revenue in Euros
            - **Units Sold**: Total number of units sold
            - **ASP (Average Selling Price)**: Sales EUR / Units Sold
            - **Net Revenue**: Revenue after discounts and returns
            - **Discount %**: Average discount percentage applied
            - **Popularity Score**: Product popularity index (0-1 scale)
            
            ### Calculated Metrics
            
            - **YoY Growth**: Year-over-year percentage change
            - **Online Penetration**: Online sales as % of total sales
            - **Market Share**: Sales in market / Total sales
            - **Price Effect**: Impact of price changes on revenue
            - **Volume Effect**: Impact of volume changes on revenue
            
            ### Strategic Metrics
            
            - **BCG Matrix Quadrants**: Based on growth rate and market share
            - **Pareto Analysis**: Cumulative contribution analysis
            - **Price Elasticity**: Volume response to price changes
            """)

# ==================== FOOTER ====================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem 0;'>
    <p><strong>ZARA Global Sales Analytics Dashboard v2.0</strong></p>
    <p>Professional Business Intelligence Platform | Powered by Advanced Analytics</p>
    <p>© 2024 ZARA Analytics Team | All Rights Reserved</p>
</div>
""", unsafe_allow_html=True)