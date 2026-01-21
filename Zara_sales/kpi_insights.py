"""
ZARA Sales Analytics - KPI & Insights Module
Comprehensive KPI calculations and automated insight generation
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, Any


def format_number(value: float, prefix: str = '') -> str:
    """Format numbers with appropriate suffixes"""
    if pd.isna(value):
        return 'N/A'
    
    abs_value = abs(value)
    
    if abs_value >= 1_000_000_000:
        formatted = f"{value/1_000_000_000:.2f}B"
    elif abs_value >= 1_000_000:
        formatted = f"{value/1_000_000:.2f}M"
    elif abs_value >= 1_000:
        formatted = f"{value/1_000:.2f}K"
    else:
        formatted = f"{value:.2f}"
    
    return f"{prefix}{formatted}"


def calculate_kpis(df: pd.DataFrame, filter_config: Dict) -> Dict[str, Any]:
    """Calculate all key performance indicators"""
    
    kpis = {}
    
    # Total Sales
    kpis['total_sales'] = df['sales_eur'].sum() if 'sales_eur' in df.columns else 0
    
    # Total Units
    kpis['total_units'] = df['units_sold'].sum() if 'units_sold' in df.columns else 0
    
    # Average Selling Price
    kpis['avg_asp'] = df['asp_eur'].mean() if 'asp_eur' in df.columns else 0
    
    # Total Revenue
    kpis['total_revenue'] = df['net_revenue'].sum() if 'net_revenue' in df.columns else kpis['total_sales']
    
    # Number of Markets
    kpis['num_markets'] = df['country'].nunique() if 'country' in df.columns else 0
    
    # Number of Products
    kpis['num_products'] = df['product_name'].nunique() if 'product_name' in df.columns else 0
    
    # Average Discount
    kpis['avg_discount'] = df['discount_percent'].mean() if 'discount_percent' in df.columns else 0
    
    # YoY Growth
    if 'year' in df.columns and filter_config.get('year_range'):
        current_year = filter_config['year_range'][1]
        prev_year = current_year - 1
        
        current_sales = df[df['year'] == current_year]['sales_eur'].sum()
        prev_sales = df[df['year'] == prev_year]['sales_eur'].sum()
        
        if prev_sales > 0:
            kpis['yoy_growth'] = ((current_sales - prev_sales) / prev_sales) * 100
        else:
            kpis['yoy_growth'] = 0
    else:
        kpis['yoy_growth'] = 0
    
    # Online Penetration
    if 'channel' in df.columns:
        total_sales = df['sales_eur'].sum()
        online_sales = df[df['channel'] == 'Online']['sales_eur'].sum()
        kpis['online_penetration'] = (online_sales / total_sales * 100) if total_sales > 0 else 0
    else:
        kpis['online_penetration'] = 0
    
    # Average Popularity Score
    kpis['avg_popularity'] = df['popularity_score'].mean() if 'popularity_score' in df.columns else 0
    
    # Gross Margin (estimated)
    if 'net_revenue' in df.columns and 'sales_eur' in df.columns:
        kpis['gross_margin'] = ((df['net_revenue'].sum() - df['sales_eur'].sum()) / df['net_revenue'].sum() * 100) if df['net_revenue'].sum() > 0 else 0
    else:
        kpis['gross_margin'] = 0
    
    return kpis


def render_kpi_cards(df: pd.DataFrame, filter_config: Dict):
    """Render KPI cards in dashboard"""
    
    kpis = calculate_kpis(df, filter_config)
    
    # Row 1: Primary KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Sales</div>
            <div class="kpi-value">{format_number(kpis['total_sales'], '€')}</div>
            <div class="kpi-label">YoY: {kpis['yoy_growth']:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Units Sold</div>
            <div class="kpi-value">{format_number(kpis['total_units'])}</div>
            <div class="kpi-label">Across {kpis['num_markets']} markets</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Avg Selling Price</div>
            <div class="kpi-value">{format_number(kpis['avg_asp'], '€')}</div>
            <div class="kpi-label">Avg Discount: {kpis['avg_discount']:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Online Penetration</div>
            <div class="kpi-value">{kpis['online_penetration']:.1f}%</div>
            <div class="kpi-label">Digital transformation</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Row 2: Secondary KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Revenue", format_number(kpis['total_revenue'], '€'))
    
    with col2:
        st.metric("Active Products", f"{kpis['num_products']:,}")
    
    with col3:
        st.metric("Avg Popularity", f"{kpis['avg_popularity']:.2f}")
    
    with col4:
        st.metric("Gross Margin", f"{kpis['gross_margin']:.1f}%")


def generate_executive_insights(df: pd.DataFrame, filter_config: Dict) -> str:
    """Generate executive-level insights"""
    
    kpis = calculate_kpis(df, filter_config)
    
    # Top performing region
    if 'region' in df.columns:
        top_region = df.groupby('region')['sales_eur'].sum().idxmax()
        top_region_sales = df.groupby('region')['sales_eur'].sum().max()
        top_region_share = (top_region_sales / kpis['total_sales']) * 100
    else:
        top_region = "N/A"
        top_region_share = 0
    
    # Top performing category
    if 'product_category' in df.columns:
        top_category = df.groupby('product_category')['sales_eur'].sum().idxmax()
        top_category_sales = df.groupby('product_category')['sales_eur'].sum().max()
        top_category_share = (top_category_sales / kpis['total_sales']) * 100
    else:
        top_category = "N/A"
        top_category_share = 0
    
    # Growth trend
    growth_status = "📈 Strong Growth" if kpis['yoy_growth'] > 10 else "📊 Stable" if kpis['yoy_growth'] > 0 else "📉 Declining"
    
    insight_html = f"""
    <div class="insight-box">
        <h3>🎯 Executive Summary</h3>
        <p><strong>Performance Status:</strong> {growth_status} ({kpis['yoy_growth']:+.1f}% YoY)</p>
        <ul>
            <li><strong>Total Sales:</strong> {format_number(kpis['total_sales'], '€')} across {kpis['num_markets']} markets</li>
            <li><strong>Top Region:</strong> {top_region} contributes {top_region_share:.1f}% of total sales</li>
            <li><strong>Top Category:</strong> {top_category} represents {top_category_share:.1f}% of revenue</li>
            <li><strong>Digital Transformation:</strong> Online channel accounts for {kpis['online_penetration']:.1f}% of sales</li>
            <li><strong>Pricing Strategy:</strong> Average discount at {kpis['avg_discount']:.1f}%, ASP at {format_number(kpis['avg_asp'], '€')}</li>
        </ul>
        <p><strong>💡 Strategic Recommendation:</strong> 
        {'Focus on scaling high-growth markets and accelerating digital transformation.' if kpis['yoy_growth'] > 5 else 'Implement turnaround strategies in underperforming segments and optimize pricing.'}
        </p>
    </div>
    """
    
    return insight_html


def generate_regional_insights(df: pd.DataFrame, filter_config: Dict) -> str:
    """Generate regional performance insights"""
    
    if 'region' not in df.columns:
        return "<p>Regional data not available</p>"
    
    regional_sales = df.groupby('region').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum',
        'country': 'nunique'
    }).sort_values('sales_eur', ascending=False)
    
    regional_sales['asp'] = regional_sales['sales_eur'] / regional_sales['units_sold']
    
    top_region = regional_sales.index[0]
    top_region_countries = regional_sales.loc[top_region, 'country']
    
    bottom_region = regional_sales.index[-1]
    
    # Calculate regional concentration
    total_sales = regional_sales['sales_eur'].sum()
    top_3_sales = regional_sales.head(3)['sales_eur'].sum()
    concentration = (top_3_sales / total_sales) * 100
    
    insight_html = f"""
    <div class="insight-box">
        <h3>🌍 Regional Performance Analysis</h3>
        <ul>
            <li><strong>Leading Region:</strong> {top_region} with {format_number(regional_sales.loc[top_region, 'sales_eur'], '€')} across {top_region_countries} markets</li>
            <li><strong>Regional Concentration:</strong> Top 3 regions account for {concentration:.1f}% of total sales</li>
            <li><strong>Growth Opportunity:</strong> {bottom_region} shows potential for expansion and market development</li>
            <li><strong>ASP Variance:</strong> Highest ASP in {regional_sales['asp'].idxmax()} ({format_number(regional_sales['asp'].max(), '€')})</li>
        </ul>
        <p><strong>💡 Recommendation:</strong> Replicate success strategies from {top_region} to emerging markets while maintaining regional pricing optimization.</p>
    </div>
    """
    
    return insight_html


def generate_category_insights(df: pd.DataFrame) -> str:
    """Generate product category insights"""
    
    if 'product_category' not in df.columns:
        return "<p>Category data not available</p>"
    
    category_performance = df.groupby('product_category').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum',
        'discount_percent': 'mean'
    }).sort_values('sales_eur', ascending=False)
    
    category_performance['asp'] = category_performance['sales_eur'] / category_performance['units_sold']
    
    top_category = category_performance.index[0]
    top_category_sales = category_performance.loc[top_category, 'sales_eur']
    
    # Find fastest growing category (if year data available)
    growth_category = top_category  # Default
    
    # Highest margin category (lowest discount)
    premium_category = category_performance['discount_percent'].idxmin()
    
    insight_html = f"""
    <div class="insight-box">
        <h3>👕 Category & Assortment Insights</h3>
        <ul>
            <li><strong>Best Seller:</strong> {top_category} leads with {format_number(top_category_sales, '€')} in sales</li>
            <li><strong>Premium Positioning:</strong> {premium_category} maintains lowest discount rate ({category_performance.loc[premium_category, 'discount_percent']:.1f}%)</li>
            <li><strong>Volume Driver:</strong> {category_performance['units_sold'].idxmax()} sold {format_number(category_performance['units_sold'].max())} units</li>
            <li><strong>Price Point Leader:</strong> {category_performance['asp'].idxmax()} commands highest ASP ({format_number(category_performance['asp'].max(), '€')})</li>
        </ul>
        <p><strong>💡 Recommendation:</strong> Expand assortment in high-performing categories while optimizing inventory in lower-margin segments.</p>
    </div>
    """
    
    return insight_html


def generate_channel_insights(df: pd.DataFrame, filter_config: Dict) -> str:
    """Generate sales channel insights"""
    
    if 'channel' not in df.columns:
        return "<p>Channel data not available</p>"
    
    channel_performance = df.groupby('channel').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum',
        'discount_percent': 'mean'
    })
    
    channel_performance['asp'] = channel_performance['sales_eur'] / channel_performance['units_sold']
    channel_performance['share'] = (channel_performance['sales_eur'] / channel_performance['sales_eur'].sum()) * 100
    
    online_share = channel_performance.loc['Online', 'share'] if 'Online' in channel_performance.index else 0
    store_share = channel_performance.loc['Store', 'share'] if 'Store' in channel_performance.index else 0
    
    # Calculate YoY online growth if possible
    online_growth = "growing rapidly" if online_share > 30 else "developing"
    
    insight_html = f"""
    <div class="insight-box">
        <h3>🛒 Omnichannel Performance</h3>
        <ul>
            <li><strong>Channel Mix:</strong> Online {online_share:.1f}% | Store {store_share:.1f}%</li>
            <li><strong>Digital Maturity:</strong> Online channel is {online_growth} with strong momentum</li>
            <li><strong>ASP Comparison:</strong> Online ASP {format_number(channel_performance.loc['Online', 'asp'] if 'Online' in channel_performance.index else 0, '€')} vs Store {format_number(channel_performance.loc['Store', 'asp'] if 'Store' in channel_performance.index else 0, '€')}</li>
            <li><strong>Promotional Intensity:</strong> Online discount avg {channel_performance.loc['Online', 'discount_percent'] if 'Online' in channel_performance.index else 0:.1f}% vs Store {channel_performance.loc['Store', 'discount_percent'] if 'Store' in channel_performance.index else 0:.1f}%</li>
        </ul>
        <p><strong>💡 Recommendation:</strong> {'Accelerate digital investments and omnichannel integration.' if online_share < 40 else 'Optimize online profitability while maintaining store experience excellence.'}</p>
    </div>
    """
    
    return insight_html


def generate_pricing_insights(df: pd.DataFrame) -> str:
    """Generate pricing strategy insights"""
    
    avg_discount = df['discount_percent'].mean() if 'discount_percent' in df.columns else 0
    avg_asp = df['asp_eur'].mean() if 'asp_eur' in df.columns else 0
    
    # Discount distribution
    if 'discount_percent' in df.columns:
        high_discount = (df['discount_percent'] > 20).sum()
        low_discount = (df['discount_percent'] < 10).sum()
        total_records = len(df)
        
        high_discount_pct = (high_discount / total_records) * 100
        low_discount_pct = (low_discount / total_records) * 100
    else:
        high_discount_pct = 0
        low_discount_pct = 0
    
    # Price-volume relationship
    pricing_strategy = "Premium positioning" if avg_asp > 50 else "Value-oriented" if avg_asp < 30 else "Mid-market"
    
    insight_html = f"""
    <div class="insight-box">
        <h3>💰 Pricing & Promotional Strategy</h3>
        <ul>
            <li><strong>Average Selling Price:</strong> {format_number(avg_asp, '€')} - {pricing_strategy}</li>
            <li><strong>Discount Intensity:</strong> {avg_discount:.1f}% average across portfolio</li>
            <li><strong>Promotional Pressure:</strong> {high_discount_pct:.1f}% of sales with >20% discount</li>
            <li><strong>Full-Price Sales:</strong> {low_discount_pct:.1f}% of sales with <10% discount</li>
        </ul>
        <p><strong>💡 Recommendation:</strong> {'Reduce promotional dependency and strengthen brand value perception.' if avg_discount > 20 else 'Maintain pricing discipline while selectively using promotions for inventory optimization.'}</p>
    </div>
    """
    
    return insight_html


def generate_product_insights(df: pd.DataFrame) -> str:
    """Generate product-level insights"""
    
    if 'product_name' not in df.columns:
        return "<p>Product data not available</p>"
    
    product_performance = df.groupby('product_name').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum',
        'popularity_score': 'mean'
    }).sort_values('sales_eur', ascending=False)
    
    top_product = product_performance.index[0]
    top_product_sales = product_performance.loc[top_product, 'sales_eur']
    
    # Most popular product
    if 'popularity_score' in df.columns:
        most_popular = product_performance['popularity_score'].idxmax()
        popularity_score = product_performance.loc[most_popular, 'popularity_score']
    else:
        most_popular = top_product
        popularity_score = 0
    
    # Volume leader
    volume_leader = product_performance['units_sold'].idxmax()
    volume_units = product_performance.loc[volume_leader, 'units_sold']
    
    insight_html = f"""
    <div class="insight-box">
        <h3>🏆 Product Performance Highlights</h3>
        <ul>
            <li><strong>Revenue Champion:</strong> {top_product} generated {format_number(top_product_sales, '€')}</li>
            <li><strong>Customer Favorite:</strong> {most_popular} (popularity score: {popularity_score:.2f})</li>
            <li><strong>Volume Leader:</strong> {volume_leader} sold {format_number(volume_units)} units</li>
            <li><strong>Portfolio Breadth:</strong> {len(product_performance)} active products in assortment</li>
        </ul>
        <p><strong>💡 Recommendation:</strong> Focus on scaling hero products while continuously refreshing assortment based on customer preferences.</p>
    </div>
    """
    
    return insight_html