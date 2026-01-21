"""
Advanced Filters Module for ZARA Sales Analytics
Enterprise-grade filtering with segment-specific controls and visual enhancements
Author: Business Analytics Team
Version: 3.0 - Advanced Analytics Edition
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime


from datetime import datetime


# ==================== CUSTOM CSS FOR ENHANCED FILTERS ====================

FILTER_CSS = """
<style>
    /* ============ WHITE BACKGROUND THEME ============ */
    
    /* Main app background */
    .stApp {
        background-color: #ffffff;
    }
    
    /* Enhanced Sidebar Styling - Clean White Theme */
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border-right: 1px solid #e2e8f0;
    }
    
    div[data-testid="stSidebar"] > div:first-child {
        background: transparent;
    }
    
    /* Filter Main Header */
    .filter-main-header {
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #60a5fa 100%);
        color: white;
        padding: 16px 20px;
        border-radius: 12px;
        font-weight: 800;
        font-size: 1.1rem;
        text-align: center;
        margin: 0 0 16px 0;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.35);
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }
    
    /* Filter Section Headers - Modern Cards */
    .filter-section-header {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
        padding: 14px 18px;
        border-radius: 10px;
        font-weight: 700;
        font-size: 0.9rem;
        text-align: center;
        margin: 16px 0 10px 0;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
        letter-spacing: 0.5px;
        border: none;
    }
    
    /* Filter Subsection - Clean Card Style */
    .filter-subsection {
        background: #ffffff;
        padding: 14px;
        border-radius: 10px;
        margin: 10px 0;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        transition: all 0.2s ease;
    }
    
    .filter-subsection:hover {
        border-color: #3b82f6;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.1);
    }
    
    /* Filter Labels */
    .filter-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: #374151;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    /* Filter Help Text */
    .filter-help {
        font-size: 0.72rem;
        color: #6b7280;
        font-style: italic;
        margin-top: 4px;
        line-height: 1.4;
    }
    
    /* Active Filter Badge */
    .active-filters-count {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 5px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        display: inline-block;
        margin-left: 8px;
        box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3);
    }
    
    /* Filter Quick Stats Card */
    .filter-stats {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
        padding: 16px;
        border-radius: 12px;
        margin: 16px 0;
        border: 1px solid #bae6fd;
        box-shadow: 0 2px 10px rgba(59, 130, 246, 0.08);
    }
    
    .filter-stats-value {
        font-size: 1.6rem;
        font-weight: 800;
        color: #1d4ed8;
        margin: 4px 0;
        line-height: 1.2;
    }
    
    .filter-stats-label {
        font-size: 0.7rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 600;
    }
    
    /* Filter Reset Button */
    .filter-reset-btn {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
        padding: 10px 20px;
        border-radius: 8px;
        font-weight: 600;
        text-align: center;
        cursor: pointer;
        transition: all 0.2s ease;
        box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
    }
    
    .filter-reset-btn:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.4);
    }
    
    /* Quick Action Buttons */
    .quick-action {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #f1f5f9;
        padding: 8px 14px;
        border-radius: 8px;
        font-size: 0.78rem;
        color: #475569;
        cursor: pointer;
        transition: all 0.2s ease;
        border: 1px solid #e2e8f0;
        margin: 4px;
    }
    
    .quick-action:hover {
        background: #3b82f6;
        color: white;
        border-color: #3b82f6;
    }
    
    /* Divider */
    .filter-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #e2e8f0, transparent);
        margin: 16px 0;
    }
    
    /* Metric Cards for Main Content */
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
        transition: all 0.2s ease;
    }
    
    .metric-card:hover {
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
        transform: translateY(-2px);
    }
    
    /* Insight Box */
    .insight-box {
        background: linear-gradient(135deg, #fef3c7 0%, #fef9c3 100%);
        border-left: 4px solid #f59e0b;
        padding: 14px 18px;
        border-radius: 0 10px 10px 0;
        margin: 16px 0;
        font-size: 0.88rem;
        color: #78350f;
    }
    
    /* Chart Container */
    .chart-container {
        background: #ffffff;
        border-radius: 12px;
        padding: 20px;
        margin: 16px 0;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
        border: 1px solid #f1f5f9;
    }
    
    /* Tab Styling Override */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #f8fafc;
        padding: 8px;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: #ffffff;
        border-radius: 8px;
        padding: 10px 20px;
        border: 1px solid #e2e8f0;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
        color: white !important;
        border: none !important;
    }
</style>
"""


# ==================== ADVANCED FILTER MANAGER ====================

class AdvancedFilterManager:
    """Enterprise-grade filter management with segment-specific controls"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.global_filters = {}
        self.segment_filters = {}
        self.filter_stats = {}
        
    def render_global_filters(self) -> Dict[str, Any]:
        """Render enhanced global filters with visual improvements"""
        
        # Inject custom CSS
        st.sidebar.markdown(FILTER_CSS, unsafe_allow_html=True)
        
        # Main Header with Logo Effect
        st.sidebar.markdown('''
        <div class="filter-main-header">
            🎯 Analytics Control Center
        </div>
        ''', unsafe_allow_html=True)
        
        # Quick Stats Summary
        total_records = len(self.df)
        total_revenue = self.df['sales_eur'].sum() if 'sales_eur' in self.df.columns else 0
        
        st.sidebar.markdown(f'''
        <div class="filter-stats">
            <div style="display: flex; justify-content: space-between;">
                <div style="text-align: center; flex: 1;">
                    <div class="filter-stats-value">{total_records:,}</div>
                    <div class="filter-stats-label">Records</div>
                </div>
                <div style="text-align: center; flex: 1;">
                    <div class="filter-stats-value">€{total_revenue/1e6:.1f}M</div>
                    <div class="filter-stats-label">Revenue</div>
                </div>
            </div>
        </div>
        ''', unsafe_allow_html=True)
        
        filters = {}
        
        # ==================== TIME INTELLIGENCE ====================
        st.sidebar.markdown('<div class="filter-section-header">📅 TIME INTELLIGENCE</div>', unsafe_allow_html=True)
        with st.sidebar.container():
            filters.update(self._render_time_filters_advanced())
        
        st.sidebar.markdown('<div class="filter-divider"></div>', unsafe_allow_html=True)
        
        # ==================== GEOGRAPHIC CONTROLS ====================
        st.sidebar.markdown('<div class="filter-section-header">🌍 GEOGRAPHIC CONTROLS</div>', unsafe_allow_html=True)
        with st.sidebar.container():
            filters.update(self._render_geographic_filters_advanced())
        
        st.sidebar.markdown('<div class="filter-divider"></div>', unsafe_allow_html=True)
        
        # ==================== PRODUCT INTELLIGENCE ====================
        st.sidebar.markdown('<div class="filter-section-header">👕 PRODUCT FILTERS</div>', unsafe_allow_html=True)
        with st.sidebar.container():
            filters.update(self._render_product_filters_advanced())
        
        st.sidebar.markdown('<div class="filter-divider"></div>', unsafe_allow_html=True)
        
        # ==================== CHANNEL STRATEGY ====================
        st.sidebar.markdown('<div class="filter-section-header">🛒 CHANNEL STRATEGY</div>', unsafe_allow_html=True)
        with st.sidebar.container():
            filters.update(self._render_channel_filters_advanced())
        
        st.sidebar.markdown('<div class="filter-divider"></div>', unsafe_allow_html=True)
        
        # ==================== ADVANCED ANALYTICS ====================
        with st.sidebar.expander("⚙️ ADVANCED OPTIONS", expanded=False):
            filters.update(self._render_advanced_filters_enhanced())
        
        # ==================== FILTER STATISTICS ====================
        self._render_filter_statistics(filters)
        
        # ==================== FILTER ACTIONS ====================
        self._render_filter_actions_enhanced()
        
        self.global_filters = filters
        return filters
    
    def _render_time_filters_advanced(self) -> Dict:
        """Advanced time filtering with multiple modes"""
        filters = {}
        
        st.markdown('<div class="filter-subsection">', unsafe_allow_html=True)
        
        if 'year' in self.df.columns:
            years = sorted(self.df['year'].unique())
            
            # Time Range Mode
            time_mode = st.radio(
                "Time Selection Mode",
                ["Range", "Specific Years", "Latest Period"],
                horizontal=True,
                help="Choose how to select time period"
            )
            
            if time_mode == "Range":
                filters['year_range'] = st.slider(
                    "📊 Analysis Period",
                    min_value=int(min(years)),
                    max_value=int(max(years)),
                    value=(int(min(years)), int(max(years))),
                    help="Drag to select analysis timeframe"
                )
                filters['time_mode'] = 'range'
                
            elif time_mode == "Specific Years":
                filters['selected_years'] = st.multiselect(
                    "📊 Select Years",
                    options=years,
                    default=years,
                    help="Choose specific years to analyze"
                )
                filters['time_mode'] = 'specific'
                
            else:  # Latest Period
                periods = st.slider("Latest N Years", 1, len(years), min(3, len(years)))
                filters['latest_periods'] = periods
                filters['selected_years'] = sorted(years, reverse=True)[:periods]
                filters['time_mode'] = 'latest'
        
        # Season Intelligence
        if 'season' in self.df.columns:
            st.markdown("---")
            seasons = sorted(self.df['season'].dropna().unique())
            filters['selected_seasons'] = st.multiselect(
                "🌤️ Seasonal Analysis",
                options=seasons,
                default=seasons,
                help="Filter by seasonal collections"
            )
        
        # Quarter Analysis
        if 'year' in self.df.columns:
            enable_quarter = st.checkbox("Enable Quarter Analysis", value=False)
            if enable_quarter:
                filters['quarters'] = st.multiselect(
                    "📆 Quarters",
                    options=['Q1', 'Q2', 'Q3', 'Q4'],
                    default=['Q1', 'Q2', 'Q3', 'Q4']
                )
        
        st.markdown('</div>', unsafe_allow_html=True)
        return filters
    
    def _render_geographic_filters_advanced(self) -> Dict:
        """Advanced geographic filtering with dependency management"""
        filters = {}
        
        st.markdown('<div class="filter-subsection">', unsafe_allow_html=True)
        
        # Geographic Strategy Mode
        geo_mode = st.radio(
            "Geographic Strategy",
            ["All Markets", "Region Focus", "Country Specific", "Custom"],
            help="Choose geographic analysis approach"
        )
        
        filters['geo_mode'] = geo_mode
        
        if geo_mode == "All Markets":
            filters['selected_regions'] = list(self.df['region'].dropna().unique()) if 'region' in self.df.columns else []
            filters['selected_countries'] = []
            
        elif geo_mode == "Region Focus":
            if 'region' in self.df.columns:
                regions = sorted(self.df['region'].dropna().unique())
                filters['selected_regions'] = st.multiselect(
                    "🌎 Target Regions",
                    options=regions,
                    default=regions,
                    help="Select regions for analysis"
                )
            else:
                filters['selected_regions'] = []
            filters['selected_countries'] = []
            
        elif geo_mode == "Country Specific":
            if 'region' in self.df.columns:
                regions = sorted(self.df['region'].dropna().unique())
                selected_regions = st.multiselect(
                    "🌎 Filter by Region First (Optional)",
                    options=regions,
                    default=[]
                )
                filters['selected_regions'] = selected_regions if selected_regions else list(regions)
            
            if 'country' in self.df.columns:
                # Dynamic country list based on region selection
                if filters.get('selected_regions'):
                    available_countries = self.df[
                        self.df['region'].isin(filters['selected_regions'])
                    ]['country'].dropna().unique()
                else:
                    available_countries = self.df['country'].dropna().unique()
                
                filters['selected_countries'] = st.multiselect(
                    "🏳️ Target Countries",
                    options=sorted(available_countries),
                    default=[],
                    help="Select specific countries to analyze"
                )
        
        else:  # Custom
            if 'region' in self.df.columns:
                regions = sorted(self.df['region'].dropna().unique())
                filters['selected_regions'] = st.multiselect(
                    "🌎 Regions",
                    options=regions,
                    default=regions
                )
            
            if 'country' in self.df.columns:
                if filters.get('selected_regions'):
                    available_countries = self.df[
                        self.df['region'].isin(filters['selected_regions'])
                    ]['country'].dropna().unique()
                else:
                    available_countries = self.df['country'].dropna().unique()
                
                filters['selected_countries'] = st.multiselect(
                    "🏳️ Countries (Optional)",
                    options=sorted(available_countries),
                    default=[]
                )
        
        # Market Maturity Filter
        if st.checkbox("🎯 Filter by Market Maturity", value=False):
            maturity_levels = st.multiselect(
                "Maturity Levels",
                options=["Emerging", "Growing", "Mature", "Saturated"],
                default=["Emerging", "Growing", "Mature", "Saturated"]
            )
            filters['market_maturity'] = maturity_levels
        
        st.markdown('</div>', unsafe_allow_html=True)
        return filters
    
    def _render_product_filters_advanced(self) -> Dict:
        """Advanced product filtering with portfolio intelligence"""
        filters = {}
        
        st.markdown('<div class="filter-subsection">', unsafe_allow_html=True)
        
        # Product Strategy Mode
        product_mode = st.radio(
            "Product Strategy",
            ["Full Portfolio", "Category Focus", "Segment Analysis"],
            help="Choose product analysis scope"
        )
        
        filters['product_mode'] = product_mode
        
        if product_mode == "Full Portfolio":
            if 'product_category' in self.df.columns:
                filters['selected_categories'] = list(self.df['product_category'].dropna().unique())
            if 'gender' in self.df.columns:
                filters['selected_genders'] = list(self.df['gender'].dropna().unique())
                
        elif product_mode == "Category Focus":
            if 'product_category' in self.df.columns:
                categories = sorted(self.df['product_category'].dropna().unique())
                filters['selected_categories'] = st.multiselect(
                    "📦 Target Categories",
                    options=categories,
                    default=categories,
                    help="Select product categories"
                )
            
            if 'gender' in self.df.columns:
                genders = sorted(self.df['gender'].dropna().unique())
                filters['selected_genders'] = st.multiselect(
                    "👥 Gender Segments",
                    options=genders,
                    default=genders
                )
        
        else:  # Segment Analysis
            col1, col2 = st.columns(2)
            
            with col1:
                if 'product_category' in self.df.columns:
                    categories = sorted(self.df['product_category'].dropna().unique())
                    filters['selected_categories'] = st.multiselect(
                        "Categories",
                        options=categories,
                        default=categories
                    )
            
            with col2:
                if 'gender' in self.df.columns:
                    genders = sorted(self.df['gender'].dropna().unique())
                    filters['selected_genders'] = st.multiselect(
                        "Gender",
                        options=genders,
                        default=genders
                    )
            
            if 'material' in self.df.columns:
                materials = sorted(self.df['material'].dropna().unique())
                if len(materials) <= 25:
                    filters['selected_materials'] = st.multiselect(
                        "🧵 Materials",
                        options=materials,
                        default=materials
                    )
        
        # Price Range Filter
        if 'price' in self.df.columns:
            if st.checkbox("💰 Filter by Price Range", value=False):
                min_price = float(self.df['price'].min())
                max_price = float(self.df['price'].max())
                filters['price_range'] = st.slider(
                    "Price Range (EUR)",
                    min_value=min_price,
                    max_value=max_price,
                    value=(min_price, max_price)
                )
        
        st.markdown('</div>', unsafe_allow_html=True)
        return filters
    
    def _render_channel_filters_advanced(self) -> Dict:
        """Advanced channel filtering with omnichannel intelligence"""
        filters = {}
        
        st.markdown('<div class="filter-subsection">', unsafe_allow_html=True)
        
        if 'channel' in self.df.columns:
            channels = sorted(self.df['channel'].dropna().unique())
            
            channel_mode = st.radio(
                "Channel Strategy",
                ["All Channels", "Channel Specific", "Online vs Offline"],
                help="Choose channel analysis mode"
            )
            
            if channel_mode == "All Channels":
                filters['selected_channels'] = channels
                
            elif channel_mode == "Channel Specific":
                filters['selected_channels'] = st.multiselect(
                    "📡 Target Channels",
                    options=channels,
                    default=channels,
                    help="Select specific channels"
                )
            
            else:  # Online vs Offline
                online_offline = st.radio(
                    "Channel Type",
                    ["Both", "Online Only", "Offline Only"],
                    horizontal=True
                )
                
                if online_offline == "Both":
                    filters['selected_channels'] = channels
                elif online_offline == "Online Only":
                    filters['selected_channels'] = [c for c in channels if 'online' in c.lower()]
                else:
                    filters['selected_channels'] = [c for c in channels if 'online' not in c.lower()]
        
        st.markdown('</div>', unsafe_allow_html=True)
        return filters
    
    def _render_advanced_filters_enhanced(self) -> Dict:
        """Enhanced advanced filtering options"""
        filters = {}
        
        st.markdown('<div class="filter-subsection">', unsafe_allow_html=True)
        
        # Top N Configuration
        col1, col2 = st.columns(2)
        
        with col1:
            filters['top_n'] = st.slider(
                "🔝 Top N Items",
                min_value=5,
                max_value=50,
                value=10,
                step=5,
                help="Number of top items to display"
            )
        
        with col2:
            filters['show_others'] = st.checkbox(
                "Show 'Others'",
                value=True,
                help="Aggregate remaining items"
            )
        
        # Primary Metric Selection
        metric_options = {
            'Total Sales (EUR)': 'sales_eur',
            'Units Sold': 'units_sold',
            'Net Revenue': 'net_revenue',
            'Average Selling Price': 'asp_eur',
            'Gross Margin': 'gross_margin'
        }
        
        selected_label = st.selectbox(
            "📊 Primary Metric",
            list(metric_options.keys()),
            help="Main metric for analysis and sorting"
        )
        filters['selected_metric'] = metric_options[selected_label]
        filters['selected_metric_label'] = selected_label
        
        # Data Quality Filters
        st.markdown("#### 🎯 Data Quality Controls")
        
        filters['exclude_zeros'] = st.checkbox(
            "Exclude Zero Sales",
            value=True,
            help="Remove records with zero sales"
        )
        
        filters['exclude_outliers'] = st.checkbox(
            "Auto-exclude Outliers",
            value=False,
            help="Remove statistical outliers (>3 std dev)"
        )
        
        # Minimum Threshold Filters
        if 'sales_eur' in self.df.columns:
            if st.checkbox("Set Minimum Sales Threshold", value=False):
                min_sales = st.number_input(
                    "Minimum Sales (EUR)",
                    min_value=0.0,
                    value=100.0,
                    step=100.0
                )
                filters['min_sales_threshold'] = min_sales
        
        # Aggregation Level
        st.markdown("#### 📐 Aggregation Level")
        filters['aggregation_level'] = st.selectbox(
            "Analysis Granularity",
            ["Transaction", "Daily", "Monthly", "Quarterly", "Yearly"],
            index=4,
            help="Level of data aggregation"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
        return filters
    
    def _render_filter_statistics(self, filters: Dict):
        """Display filter statistics and data preview"""
        
        st.sidebar.markdown("---")
        st.sidebar.markdown('<div class="filter-section-header">📊 FILTER IMPACT</div>', unsafe_allow_html=True)
        
        # Apply filters to get statistics
        filtered_df = apply_filters(self.df, filters)
        
        total_records = len(self.df)
        filtered_records = len(filtered_df)
        filter_rate = (filtered_records / total_records * 100) if total_records > 0 else 0
        
        stats_html = f"""
        <div class="filter-stats">
            <div class="filter-stats-value">{filtered_records:,}</div>
            <div class="filter-stats-label">Records Selected</div>
            <div style="margin-top: 8px;">
                <div style="font-size: 0.85rem; color: #6c757d;">
                    {filter_rate:.1f}% of total data ({total_records:,} records)
                </div>
            </div>
        </div>
        """
        
        st.sidebar.markdown(stats_html, unsafe_allow_html=True)
        
        # Quick Stats
        if len(filtered_df) > 0:
            col1, col2 = st.sidebar.columns(2)
            
            with col1:
                if 'sales_eur' in filtered_df.columns:
                    total_sales = filtered_df['sales_eur'].sum()
                    st.metric("Total Sales", f"€{total_sales/1e6:.1f}M" if total_sales >= 1e6 else f"€{total_sales/1e3:.1f}K")
            
            with col2:
                if 'country' in filtered_df.columns:
                    markets = filtered_df['country'].nunique()
                    st.metric("Markets", markets)
    
    def _render_filter_actions_enhanced(self):
        """Enhanced filter action buttons"""
        
        st.sidebar.markdown("---")
        st.sidebar.markdown('<div class="filter-section-header">⚡ ACTIONS</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.sidebar.columns(3)
        
        with col1:
            if st.button("🔄", use_container_width=True, help="Reset all filters"):
                st.rerun()
        
        with col2:
            if st.button("✓", use_container_width=True, type="primary", help="Apply filters"):
                st.sidebar.success("✓ Applied")
        
        with col3:
            if st.button("💾", use_container_width=True, help="Save filter preset"):
                st.sidebar.info("Feature coming soon")
        
        # Advanced Actions
        with st.sidebar.expander("🔧 Advanced Actions", expanded=False):
            if st.button("📥 Export Filtered Data", use_container_width=True):
                st.info("Export functionality will be added")
            
            if st.button("📋 Copy Filter Config", use_container_width=True):
                st.info("Copy functionality will be added")


# ==================== SEGMENT-SPECIFIC FILTER FUNCTIONS ====================

def render_executive_overview_filters(df: pd.DataFrame, container) -> Dict[str, Any]:
    """Segment-specific filters for Executive Overview"""
    
    with container.expander("🎯 Executive Overview Filters", expanded=False):
        filters = {}
        
        col1, col2 = st.columns(2)
        
        with col1:
            filters['show_growth_momentum'] = st.checkbox("Show Growth Momentum", value=True)
            filters['show_margin_control'] = st.checkbox("Show Margin Control", value=True)
        
        with col2:
            filters['risk_threshold'] = st.slider(
                "Risk Threshold (%)",
                min_value=5.0,
                max_value=30.0,
                value=15.0,
                step=1.0,
                help="Volatility threshold for risk assessment"
            )
        
        filters['decomposition_view'] = st.selectbox(
            "Decomposition View",
            ["By Region", "By Category", "By Channel"],
            help="How to break down revenue waterfall"
        )
        
        return filters


def render_geographic_filters(df: pd.DataFrame, container) -> Dict[str, Any]:
    """Segment-specific filters for Geographic Intelligence"""
    
    with container.expander("🌍 Geographic Intelligence Filters", expanded=False):
        filters = {}
        
        filters['map_metric'] = st.selectbox(
            "Map Metric",
            ["Sales Volume", "Growth Rate", "Market Share", "Penetration Rate"],
            help="Metric to display on geographic map"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            filters['min_market_size'] = st.number_input(
                "Min Market Size (EUR)",
                min_value=0,
                value=10000,
                step=10000,
                help="Minimum sales to include market"
            )
        
        with col2:
            filters['growth_threshold'] = st.slider(
                "Growth Threshold (%)",
                min_value=-50,
                max_value=100,
                value=0,
                help="Minimum growth rate"
            )
        
        filters['maturity_calculation'] = st.selectbox(
            "Maturity Calculation Method",
            ["Revenue-based", "Growth-based", "Composite"],
            help="How to calculate market maturity"
        )
        
        return filters


def render_category_filters(df: pd.DataFrame, container) -> Dict[str, Any]:
    """Segment-specific filters for Category & Assortment"""
    
    with container.expander("👕 Category & Assortment Filters", expanded=False):
        filters = {}
        
        col1, col2 = st.columns(2)
        
        with col1:
            filters['portfolio_view'] = st.selectbox(
                "Portfolio View",
                ["BCG Matrix", "Revenue-Margin", "Volume-Value"],
                help="Portfolio analysis framework"
            )
        
        with col2:
            filters['concentration_threshold'] = st.slider(
                "Concentration Alert (%)",
                min_value=50,
                max_value=95,
                value=80,
                help="Pareto concentration threshold"
            )
        
        filters['show_lifecycle'] = st.checkbox("Show Product Lifecycle", value=True)
        filters['margin_depth_percentile'] = st.slider(
            "Margin Depth Percentile",
            min_value=10,
            max_value=50,
            value=25,
            help="Percentile for margin distribution analysis"
        )
        
        return filters


def render_channel_filters(df: pd.DataFrame, container) -> Dict[str, Any]:
    """Segment-specific filters for Channel & Omnichannel"""
    
    with container.expander("🛒 Channel & Omnichannel Filters", expanded=False):
        filters = {}
        
        filters['channel_view'] = st.selectbox(
            "Channel View",
            ["Revenue Mix", "Growth Elasticity", "Margin Efficiency", "All"],
            help="Channel analysis perspective"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            filters['show_migration'] = st.checkbox("Show Channel Migration", value=True)
            filters['normalize_mix'] = st.checkbox("Normalize to 100%", value=False)
        
        with col2:
            filters['elasticity_window'] = st.selectbox(
                "Elasticity Window",
                ["Yearly", "Quarterly", "Full Period"],
                help="Time window for elasticity calculation"
            )
        
        return filters


def render_pricing_filters(df: pd.DataFrame, container) -> Dict[str, Any]:
    """Segment-specific filters for Pricing & Volume Drivers"""
    
    with container.expander("💰 Pricing & Volume Filters", expanded=False):
        filters = {}
        
        filters['decomposition_method'] = st.selectbox(
            "Decomposition Method",
            ["Simple", "Laspeyres", "Paasche", "Fisher"],
            help="Price-Volume-Mix decomposition method"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            filters['price_sensitivity_range'] = st.slider(
                "Price Change Range (%)",
                min_value=-50,
                max_value=50,
                value=(-20, 20),
                help="Price change range for sensitivity analysis"
            )
        
        with col2:
            filters['mix_shift_threshold'] = st.slider(
                "Mix Shift Alert (%)",
                min_value=5,
                max_value=30,
                value=10,
                help="Threshold for significant mix shifts"
            )
        
        filters['show_elasticity_curve'] = st.checkbox("Show Elasticity Curve", value=True)
        
        return filters


def render_data_explorer_filters(df: pd.DataFrame, container) -> Dict[str, Any]:
    """Segment-specific filters for Data Explorer"""
    
    with container.expander("🔍 Data Explorer Filters", expanded=False):
        filters = {}
        
        col1, col2 = st.columns(2)
        
        with col1:
            filters['distribution_bins'] = st.slider(
                "Distribution Bins",
                min_value=10,
                max_value=100,
                value=50,
                help="Number of bins for distribution analysis"
            )
        
        with col2:
            filters['outlier_method'] = st.selectbox(
                "Outlier Detection",
                ["IQR", "Z-Score", "MAD", "Isolation Forest"],
                help="Method for outlier detection"
            )
        
        filters['correlation_threshold'] = st.slider(
            "Correlation Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.5,
            step=0.05,
            help="Minimum correlation to display"
        )
        
        filters['granularity_levels'] = st.multiselect(
            "Granularity Levels",
            ["Daily", "Weekly", "Monthly", "Quarterly", "Yearly"],
            default=["Monthly", "Quarterly", "Yearly"],
            help="Time granularities to compare"
        )
        
        return filters


def render_data_quality_filters(df: pd.DataFrame, container) -> Dict[str, Any]:
    """Segment-specific filters for Data Quality Report"""
    
    with container.expander("📋 Data Quality Filters", expanded=False):
        filters = {}
        
        col1, col2 = st.columns(2)
        
        with col1:
            filters['completeness_threshold'] = st.slider(
                "Completeness Threshold (%)",
                min_value=50,
                max_value=100,
                value=95,
                help="Minimum acceptable completeness"
            )
        
        with col2:
            filters['consistency_threshold'] = st.slider(
                "Consistency Threshold (%)",
                min_value=50,
                max_value=100,
                value=98,
                help="Minimum acceptable consistency"
            )
        
        filters['show_validation_rules'] = st.checkbox("Show Validation Rules", value=True)
        filters['highlight_critical_issues'] = st.checkbox("Highlight Critical Issues", value=True)
        
        filters['quality_dimensions'] = st.multiselect(
            "Quality Dimensions",
            ["Completeness", "Consistency", "Accuracy", "Timeliness", "Validity"],
            default=["Completeness", "Consistency", "Accuracy"],
            help="Quality dimensions to assess"
        )
        
        return filters


# ==================== MAIN FILTER FUNCTIONS ====================

def render_sidebar_filters(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Main function to render enhanced global sidebar filters
    Returns: Dictionary of filter selections
    """
    filter_manager = AdvancedFilterManager(df)
    return filter_manager.render_global_filters()


def apply_filters(df: pd.DataFrame, filter_config: Dict[str, Any]) -> pd.DataFrame:
    """
    Apply comprehensive filters to dataframe with advanced logic
    Args:
        df: Original dataframe
        filter_config: Dictionary of filter selections
    Returns:
        Filtered dataframe
    """
    filtered_df = df.copy()
    
    # ==================== TIME FILTERS ====================
    # Handle different time modes
    time_mode = filter_config.get('time_mode', 'range')
    
    if time_mode == 'range' and 'year_range' in filter_config and 'year' in filtered_df.columns:
        filtered_df = filtered_df[
            (filtered_df['year'] >= filter_config['year_range'][0]) &
            (filtered_df['year'] <= filter_config['year_range'][1])
        ]
    elif time_mode in ['specific', 'latest'] and 'selected_years' in filter_config and 'year' in filtered_df.columns:
        if filter_config['selected_years']:
            filtered_df = filtered_df[filtered_df['year'].isin(filter_config['selected_years'])]
    
    # Season filters
    if 'selected_seasons' in filter_config and 'season' in filtered_df.columns:
        if filter_config['selected_seasons']:
            filtered_df = filtered_df[filtered_df['season'].isin(filter_config['selected_seasons'])]
    
    # Quarter filters
    if 'quarters' in filter_config and 'year' in filtered_df.columns:
        # Implementation for quarter filtering would go here
        pass
    
    # ==================== GEOGRAPHIC FILTERS ====================
    if 'selected_regions' in filter_config and 'region' in filtered_df.columns:
        if filter_config['selected_regions']:
            filtered_df = filtered_df[filtered_df['region'].isin(filter_config['selected_regions'])]
    
    if 'selected_countries' in filter_config and 'country' in filtered_df.columns:
        if filter_config['selected_countries']:
            filtered_df = filtered_df[filtered_df['country'].isin(filter_config['selected_countries'])]
    
    # ==================== PRODUCT FILTERS ====================
    if 'selected_categories' in filter_config and 'product_category' in filtered_df.columns:
        if filter_config['selected_categories']:
            filtered_df = filtered_df[filtered_df['product_category'].isin(filter_config['selected_categories'])]
    
    if 'selected_genders' in filter_config and 'gender' in filtered_df.columns:
        if filter_config['selected_genders']:
            filtered_df = filtered_df[filtered_df['gender'].isin(filter_config['selected_genders'])]
    
    if 'selected_materials' in filter_config and 'material' in filtered_df.columns:
        if filter_config['selected_materials']:
            filtered_df = filtered_df[filtered_df['material'].isin(filter_config['selected_materials'])]
    
    # Price range filter
    if 'price_range' in filter_config and 'price' in filtered_df.columns:
        filtered_df = filtered_df[
            (filtered_df['price'] >= filter_config['price_range'][0]) &
            (filtered_df['price'] <= filter_config['price_range'][1])
        ]
    
    # ==================== CHANNEL FILTERS ====================
    if 'selected_channels' in filter_config and 'channel' in filtered_df.columns:
        if filter_config['selected_channels']:
            filtered_df = filtered_df[filtered_df['channel'].isin(filter_config['selected_channels'])]
    
    # ==================== DATA QUALITY FILTERS ====================
    # Exclude zeros
    if filter_config.get('exclude_zeros', False) and 'sales_eur' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['sales_eur'] > 0]
    
    # Exclude outliers
    if filter_config.get('exclude_outliers', False):
        numeric_columns = filtered_df.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if col in ['sales_eur', 'units_sold', 'price']:
                mean = filtered_df[col].mean()
                std = filtered_df[col].std()
                filtered_df = filtered_df[
                    (filtered_df[col] >= mean - 3*std) &
                    (filtered_df[col] <= mean + 3*std)
                ]
    
    # Minimum sales threshold
    if 'min_sales_threshold' in filter_config and 'sales_eur' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['sales_eur'] >= filter_config['min_sales_threshold']]
    
    return filtered_df


def create_dynamic_filter(df: pd.DataFrame, column: str, widget_type: str = 'multiselect', 
                         label: str = None, container=None):
    """Create dynamic filter widget"""
    
    if container is None:
        container = st
    
    if column not in df.columns:
        return None
    
    label = label or column.replace('_', ' ').title()
    
    if widget_type == 'multiselect':
        options = sorted(df[column].dropna().unique())
        return container.multiselect(label, options, default=options)
    
    elif widget_type == 'selectbox':
        options = sorted(df[column].dropna().unique())
        return container.selectbox(label, options)
    
    elif widget_type == 'slider':
        min_val = float(df[column].min())
        max_val = float(df[column].max())
        return container.slider(label, min_val, max_val, (min_val, max_val))
    
    return None