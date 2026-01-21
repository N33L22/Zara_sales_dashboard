"""
ZARA Sales Analytics - Advanced Analytics Module (Part 2)
Category, Channel, Pricing, and Data Explorer Analytics
Author: Business Analytics Team
Version: 3.0 - Advanced Analytics Edition
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from scipy import stats
from scipy.stats import gaussian_kde
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
import streamlit as st
from typing import Dict, Any, List, Tuple, Optional


# ==================== CATEGORY & ASSORTMENT ANALYTICS ====================

def calculate_category_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate category and assortment KPIs"""
    
    kpis = {}
    
    if 'product_category' not in df.columns:
        return kpis
    
    # Revenue per Category
    category_revenue = df.groupby('product_category')['sales_eur'].sum()
    kpis['avg_category_revenue'] = category_revenue.mean()
    
    # Category Margin Depth (spread of margins across categories)
    if 'net_revenue' in df.columns:
        df_temp = df.copy()
        df_temp['margin'] = ((df_temp['net_revenue'] - df_temp['sales_eur']) / df_temp['sales_eur'] * 100)
        category_margins = df_temp.groupby('product_category')['margin'].mean()
        kpis['margin_depth'] = category_margins.std()
    else:
        kpis['margin_depth'] = 0
    
    # Revenue Concentration Index (Herfindahl-Hirschman Index)
    total_revenue = category_revenue.sum()
    shares = (category_revenue / total_revenue)
    kpis['concentration_index'] = (shares ** 2).sum() * 100
    
    # Product Longevity Score (placeholder - would need historical product data)
    kpis['product_longevity'] = 75.0  # Placeholder
    
    return kpis


def create_revenue_margin_portfolio_matrix(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Revenue–Margin Portfolio Matrix
    KPI: Revenue per Category
    Purpose: Strategic classification, not ranking
    """
    
    if 'product_category' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Category data not available", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate category metrics
    category_metrics = df.groupby('product_category').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum'
    }).reset_index()
    
    # Calculate margin if available
    if 'net_revenue' in df.columns:
        margin_calc = df.groupby('product_category').apply(
            lambda x: ((x['net_revenue'].sum() - x['sales_eur'].sum()) / x['sales_eur'].sum() * 100)
        ).reset_index()
        margin_calc.columns = ['product_category', 'margin_pct']
        category_metrics = category_metrics.merge(margin_calc, on='product_category')
    else:
        # Use discount as proxy for margin
        if 'discount_percent' in df.columns:
            margin_calc = df.groupby('product_category')['discount_percent'].mean().reset_index()
            margin_calc.columns = ['product_category', 'margin_pct']
            margin_calc['margin_pct'] = 100 - margin_calc['margin_pct']  # Inverse of discount
            category_metrics = category_metrics.merge(margin_calc, on='product_category')
        else:
            category_metrics['margin_pct'] = 50  # Default
    
    # Calculate quadrants
    median_revenue = category_metrics['sales_eur'].median()
    median_margin = category_metrics['margin_pct'].median()
    
    # Classify categories
    def classify_category(row):
        if row['sales_eur'] >= median_revenue and row['margin_pct'] >= median_margin:
            return 'Stars'
        elif row['sales_eur'] >= median_revenue and row['margin_pct'] < median_margin:
            return 'Cash Cows'
        elif row['sales_eur'] < median_revenue and row['margin_pct'] >= median_margin:
            return 'Premium Niche'
        else:
            return 'Question Marks'
    
    category_metrics['classification'] = category_metrics.apply(classify_category, axis=1)
    
    # Color mapping
    color_map = {
        'Stars': '#10b981',
        'Cash Cows': '#667eea',
        'Premium Niche': '#fbbf24',
        'Question Marks': '#ef4444'
    }
    
    fig = go.Figure()
    
    # Add quadrant backgrounds
    max_revenue = category_metrics['sales_eur'].max()
    max_margin = category_metrics['margin_pct'].max()
    min_margin = category_metrics['margin_pct'].min()
    
    # Add scatter for each classification
    for classification in ['Stars', 'Cash Cows', 'Premium Niche', 'Question Marks']:
        class_data = category_metrics[category_metrics['classification'] == classification]
        
        fig.add_trace(go.Scatter(
            x=class_data['sales_eur'],
            y=class_data['margin_pct'],
            mode='markers+text',
            name=classification,
            marker=dict(
                size=class_data['units_sold'] / category_metrics['units_sold'].max() * 50 + 15,
                color=color_map[classification],
                line=dict(width=2, color='white')
            ),
            text=class_data['product_category'],
            textposition='top center',
            textfont=dict(size=10),
            hovertemplate='<b>%{text}</b><br>Revenue: €%{x:,.0f}<br>Margin: %{y:.2f}%<extra></extra>'
        ))
    
    # Add quadrant lines
    fig.add_hline(y=median_margin, line_dash="dash", line_color="gray")
    fig.add_vline(x=median_revenue, line_dash="dash", line_color="gray")
    
    # Add quadrant labels
    annotations = [
        dict(x=median_revenue*1.5, y=max_margin*0.95, text="<b>STARS</b><br>Invest & Grow", 
             showarrow=False, font=dict(size=12, color='green')),
        dict(x=median_revenue*1.5, y=min_margin*1.05, text="<b>CASH COWS</b><br>Harvest", 
             showarrow=False, font=dict(size=12, color='blue')),
        dict(x=median_revenue*0.3, y=max_margin*0.95, text="<b>PREMIUM NICHE</b><br>Selective Growth", 
             showarrow=False, font=dict(size=12, color='orange')),
        dict(x=median_revenue*0.3, y=min_margin*1.05, text="<b>QUESTION MARKS</b><br>Evaluate", 
             showarrow=False, font=dict(size=12, color='red'))
    ]
    
    fig.update_layout(
        title={
            'text': 'Revenue–Margin Portfolio Matrix<br><sub>KPI: Revenue per Category - Strategic Classification Framework</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Category Revenue (EUR)",
        yaxis_title="Gross Margin (%)",
        height=600,
        plot_bgcolor='white',
        annotations=annotations
    )
    
    return fig


def create_margin_density_distribution(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Margin Density Distribution
    KPI: Category Margin Depth
    Purpose: Shows profitability spread and risk
    """
    
    if 'product_category' not in df.columns or 'sales_eur' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Category margin data not available", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate margins by category
    if 'net_revenue' in df.columns:
        df_temp = df.copy()
        df_temp['margin_pct'] = ((df_temp['net_revenue'] - df_temp['sales_eur']) / df_temp['sales_eur'] * 100)
        category_margins = df_temp.groupby('product_category')['margin_pct'].mean()
    else:
        # Use inverse of discount as proxy
        if 'discount_percent' in df.columns:
            category_margins = 100 - df.groupby('product_category')['discount_percent'].mean()
        else:
            fig = go.Figure()
            fig.add_annotation(text="Margin data not available", showarrow=False, font=dict(size=20))
            return fig
    
    # Remove outliers for better visualization
    q1 = category_margins.quantile(0.05)
    q3 = category_margins.quantile(0.95)
    category_margins_filtered = category_margins[(category_margins >= q1) & (category_margins <= q3)]
    
    fig = go.Figure()
    
    # Histogram
    fig.add_trace(go.Histogram(
        x=category_margins_filtered,
        nbinsx=30,
        name='Category Count',
        marker_color='#667eea',
        opacity=0.7,
        hovertemplate='Margin Range: %{x:.1f}%<br>Count: %{y}<extra></extra>'
    ))
    
    # Kernel Density Estimation
    if len(category_margins_filtered) > 5:
        kde = gaussian_kde(category_margins_filtered)
        x_range = np.linspace(category_margins_filtered.min(), category_margins_filtered.max(), 200)
        kde_values = kde(x_range)
        
        # Scale KDE to match histogram
        kde_scaled = kde_values * len(category_margins_filtered) * (category_margins_filtered.max() - category_margins_filtered.min()) / 30
        
        fig.add_trace(go.Scatter(
            x=x_range,
            y=kde_scaled,
            mode='lines',
            name='Density Curve',
            line=dict(color='#ef4444', width=3),
            yaxis='y2',
            hovertemplate='Margin: %{x:.1f}%<br>Density: %{y:.3f}<extra></extra>'
        ))
    
    # Add percentile lines
    p25 = category_margins_filtered.quantile(0.25)
    p50 = category_margins_filtered.quantile(0.50)
    p75 = category_margins_filtered.quantile(0.75)
    
    fig.add_vline(x=p25, line_dash="dot", line_color="orange", annotation_text=f"P25: {p25:.1f}%")
    fig.add_vline(x=p50, line_dash="dash", line_color="green", annotation_text=f"Median: {p50:.1f}%")
    fig.add_vline(x=p75, line_dash="dot", line_color="orange", annotation_text=f"P75: {p75:.1f}%")
    
    # Calculate spread metrics
    iqr = p75 - p25
    cv = (category_margins_filtered.std() / category_margins_filtered.mean()) * 100
    
    fig.update_layout(
        title={
            'text': f'Margin Density Distribution<br><sub>KPI: Category Margin Depth (IQR: {iqr:.1f}pp, CV: {cv:.1f}%) - Profitability Risk Assessment</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Gross Margin (%)",
        yaxis_title="Number of Categories",
        yaxis2=dict(overlaying='y', side='right', showgrid=False),
        height=500,
        plot_bgcolor='white',
        showlegend=True
    )
    
    return fig


def create_pareto_lorenz_curve(df: pd.DataFrame, top_n: int = 20) -> go.Figure:
    """
    Chart: Pareto–Lorenz Concentration Curve
    KPI: Revenue Concentration Index
    Purpose: Quantifies dependency on top categories
    """
    
    if 'product_category' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Category data not available", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate category revenues
    category_revenue = df.groupby('product_category')['sales_eur'].sum().sort_values(ascending=False)
    
    # Calculate cumulative percentages
    total_revenue = category_revenue.sum()
    cumulative_revenue = category_revenue.cumsum()
    cumulative_pct = (cumulative_revenue / total_revenue) * 100
    category_pct = np.arange(1, len(category_revenue) + 1) / len(category_revenue) * 100
    
    # Lorenz curve (perfect equality line)
    perfect_equality = category_pct
    
    # Calculate Gini coefficient
    # Area between Lorenz curve and perfect equality using trapezoidal rule
    # Use numpy.trapezoid (new name) or fallback to np.trapz for older numpy
    try:
        lorenz_area = np.trapezoid(cumulative_pct, category_pct)
        perfect_area = np.trapezoid(perfect_equality, category_pct)
    except AttributeError:
        # Fallback for older numpy versions
        lorenz_area = np.sum((cumulative_pct[:-1] + cumulative_pct[1:]) / 2 * np.diff(category_pct))
        perfect_area = np.sum((perfect_equality[:-1] + perfect_equality[1:]) / 2 * np.diff(category_pct))
    gini = (perfect_area - lorenz_area) / perfect_area if perfect_area != 0 else 0
    
    fig = go.Figure()
    
    # Lorenz Curve
    fig.add_trace(go.Scatter(
        x=category_pct,
        y=cumulative_pct,
        mode='lines',
        name='Actual Distribution (Lorenz Curve)',
        line=dict(color='#667eea', width=3),
        fill='tonexty',
        fillcolor='rgba(102, 126, 234, 0.2)',
        hovertemplate='Categories: %{x:.1f}%<br>Revenue: %{y:.1f}%<extra></extra>'
    ))
    
    # Perfect equality line
    fig.add_trace(go.Scatter(
        x=perfect_equality,
        y=perfect_equality,
        mode='lines',
        name='Perfect Equality',
        line=dict(color='gray', width=2, dash='dash'),
        hovertemplate='Perfect Distribution<extra></extra>'
    ))
    
    # Add 80-20 reference point
    idx_80 = np.argmax(cumulative_pct >= 80)
    pct_categories_for_80 = category_pct[idx_80]
    
    fig.add_trace(go.Scatter(
        x=[pct_categories_for_80],
        y=[80],
        mode='markers',
        name=f'80% Revenue Point',
        marker=dict(size=15, color='red', symbol='star'),
        hovertemplate=f'<b>Pareto Point</b><br>{pct_categories_for_80:.1f}% of categories<br>drive 80% of revenue<extra></extra>'
    ))
    
    # Add annotation
    fig.add_annotation(
        x=pct_categories_for_80,
        y=80,
        text=f"{pct_categories_for_80:.0f}% → 80%",
        showarrow=True,
        arrowhead=2,
        arrowsize=1,
        arrowwidth=2,
        arrowcolor='red',
        ax=-50,
        ay=-50
    )
    
    fig.update_layout(
        title={
            'text': f'Pareto–Lorenz Concentration Curve<br><sub>KPI: Revenue Concentration (Gini: {gini:.3f}) - Portfolio Dependency Analysis</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Cumulative % of Categories",
        yaxis_title="Cumulative % of Revenue",
        height=550,
        plot_bgcolor='white',
        xaxis=dict(range=[0, 100]),
        yaxis=dict(range=[0, 100])
    )
    
    return fig


def create_product_lifecycle_survival_curve(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Product Category Lifecycle & Growth Analysis
    KPI: Category Health Score
    Purpose: Shows category performance trajectory and identifies growth opportunities
    """
    
    # Use product_category instead of product_name for better visualization
    category_col = 'product_category' if 'product_category' in df.columns else 'product_name' if 'product_name' in df.columns else None
    
    if category_col is None or 'year' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Category/product data not available", showarrow=False, font=dict(size=20))
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return fig
    
    # Calculate yearly revenue by category
    yearly_category = df.groupby([category_col, 'year'])['sales_eur'].sum().unstack(fill_value=0)
    
    # Get latest year totals for sizing
    latest_year = yearly_category.columns[-1]
    latest_totals = yearly_category[latest_year].sort_values(ascending=False)
    
    # Calculate growth rates
    if yearly_category.shape[1] >= 2:
        first_year = yearly_category.columns[0]
        growth_rates = ((yearly_category[latest_year] - yearly_category[first_year]) / yearly_category[first_year] * 100).fillna(0)
    else:
        growth_rates = pd.Series(0, index=yearly_category.index)
    
    # Create subplot with 2 panels
    fig = make_subplots(
        rows=1, cols=2,
        column_widths=[0.6, 0.4],
        specs=[[{"type": "scatter"}, {"type": "bar"}]],
        horizontal_spacing=0.1,
        subplot_titles=('📈 Revenue Trend by Category', '🎯 Category Health Score')
    )
    
    # Color palette for categories - professional blues and accent colors
    colors = ['#1d4ed8', '#2563eb', '#3b82f6', '#60a5fa', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']
    
    # Panel 1: Revenue trend lines
    top_categories = latest_totals.head(6).index
    
    for idx, category in enumerate(top_categories):
        color = colors[idx % len(colors)]
        
        fig.add_trace(
            go.Scatter(
                x=yearly_category.columns.tolist(),
                y=yearly_category.loc[category].values,
                mode='lines+markers',
                name=str(category)[:18],
                line=dict(color=color, width=3),
                marker=dict(size=8, color=color, line=dict(width=1, color='white')),
                hovertemplate=f'<b>{category}</b><br>Year: %{{x}}<br>Revenue: €%{{y:,.0f}}<extra></extra>'
            ),
            row=1, col=1
        )
    
    # Panel 2: Health score (combination of size and growth)
    health_data = pd.DataFrame({
        'category': top_categories,
        'revenue': latest_totals.loc[top_categories].values,
        'growth': growth_rates.loc[top_categories].values
    })
    
    # Normalize scores (50% size + 50% growth)
    health_data['size_score'] = (health_data['revenue'] / health_data['revenue'].max() * 50)
    health_data['growth_score'] = ((health_data['growth'] - health_data['growth'].min()) / 
                                    (health_data['growth'].max() - health_data['growth'].min() + 0.01) * 50)
    health_data['health_score'] = health_data['size_score'] + health_data['growth_score']
    health_data = health_data.sort_values('health_score', ascending=True)
    
    # Bar colors based on health score
    bar_colors = ['#ef4444' if s < 40 else '#f59e0b' if s < 60 else '#10b981' for s in health_data['health_score']]
    
    fig.add_trace(
        go.Bar(
            y=[str(c)[:15] for c in health_data['category']],
            x=health_data['health_score'],
            orientation='h',
            marker=dict(
                color=bar_colors,
                line=dict(width=1, color='white')
            ),
            text=[f'{s:.0f}' for s in health_data['health_score']],
            textposition='inside',
            textfont=dict(color='white', size=11, family='Arial Black'),
            hovertemplate='<b>%{y}</b><br>Health Score: %{x:.1f}<extra></extra>',
            showlegend=False
        ),
        row=1, col=2
    )
    
    # Update axes
    fig.update_xaxes(title_text='Year', gridcolor='#eee', row=1, col=1)
    fig.update_yaxes(title_text='Revenue (€)', gridcolor='#eee', tickformat=',.0f', row=1, col=1)
    fig.update_xaxes(title_text='Health Score', range=[0, 105], gridcolor='#eee', row=1, col=2)
    fig.update_yaxes(title_text='', row=1, col=2)
    
    # Calculate overall health
    avg_health = health_data['health_score'].mean()
    health_status = '🟢 Healthy' if avg_health >= 60 else '🟡 Moderate' if avg_health >= 40 else '🔴 At Risk'
    
    fig.update_layout(
        title={
            'text': f'<b>Product Category Lifecycle Analysis</b><br><span style="font-size:12px;color:#666">Portfolio Health: {health_status} (Avg Score: {avg_health:.0f})</span>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': '#333'}
        },
        height=480,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=-0.18,
            xanchor='center',
            x=0.3,
            font=dict(size=10),
            bgcolor='rgba(255,255,255,0.9)'
        ),
        margin=dict(t=100, b=80, l=60, r=40)
    )
    
    return fig


# ==================== CHANNEL & OMNICHANNEL ANALYTICS ====================

def calculate_channel_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate channel and omnichannel KPIs"""
    
    kpis = {}
    
    if 'channel' not in df.columns:
        return kpis
    
    # Channel Revenue Mix
    channel_revenue = df.groupby('channel')['sales_eur'].sum()
    total_revenue = channel_revenue.sum()
    kpis['online_mix'] = (channel_revenue.get('Online', 0) / total_revenue * 100) if total_revenue > 0 else 0
    
    # Channel Growth Elasticity
    if 'year' in df.columns:
        # Calculate how responsive each channel is to overall growth
        channel_year = df.groupby(['channel', 'year'])['sales_eur'].sum().unstack(fill_value=0)
        if channel_year.shape[1] >= 2:
            channel_growth = channel_year.pct_change(axis=1).iloc[:, -1] * 100
            kpis['max_channel_elasticity'] = channel_growth.max() if len(channel_growth) > 0 else 0
        else:
            kpis['max_channel_elasticity'] = 0
    else:
        kpis['max_channel_elasticity'] = 0
    
    # Omnichannel Migration Rate (placeholder - would need customer journey data)
    kpis['migration_rate'] = 15.0  # Placeholder
    
    # Channel Margin Efficiency
    if 'net_revenue' in df.columns:
        df_temp = df.copy()
        df_temp['margin'] = ((df_temp['net_revenue'] - df_temp['sales_eur']) / df_temp['sales_eur'] * 100)
        channel_margins = df_temp.groupby('channel')['margin'].mean()
        kpis['avg_channel_margin'] = channel_margins.mean()
    else:
        kpis['avg_channel_margin'] = 0
    
    return kpis


def create_channel_revenue_mix_stack(df: pd.DataFrame, normalize: bool = False) -> go.Figure:
    """
    Chart: Channel Revenue Mix Stack
    KPI: Channel Revenue Mix
    Purpose: Shows structural dependence on channels
    """
    
    if 'channel' not in df.columns or 'year' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Channel and year data required", showarrow=False, font=dict(size=20))
        return fig
    
    # Aggregate by year and channel
    channel_year = df.groupby(['year', 'channel'])['sales_eur'].sum().reset_index()
    channel_pivot = channel_year.pivot(index='year', columns='channel', values='sales_eur').fillna(0)
    
    # Normalize if requested
    if normalize:
        channel_pivot = channel_pivot.div(channel_pivot.sum(axis=1), axis=0) * 100
    
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set2
    
    for idx, channel in enumerate(channel_pivot.columns):
        fig.add_trace(go.Bar(
            x=channel_pivot.index,
            y=channel_pivot[channel],
            name=channel,
            marker_color=colors[idx % len(colors)],
            hovertemplate='<b>' + channel + '</b><br>Year: %{x}<br>' + 
                          ('Share: %{y:.1f}%' if normalize else 'Revenue: €%{y:,.0f}') + '<extra></extra>'
        ))
    
    fig.update_layout(
        barmode='stack',
        title={
            'text': f'Channel Revenue Mix Stack{"" if not normalize else " (Normalized)"}<br><sub>KPI: Channel Revenue Mix - Structural Channel Dependence</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Year",
        yaxis_title="Share (%)" if normalize else "Revenue (EUR)",
        height=550,
        plot_bgcolor='white',
        hovermode='x unified'
    )
    
    return fig


def create_channel_growth_elasticity_scatter(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Channel Growth Elasticity Scatter
    KPI: Channel Growth Elasticity
    Purpose: Identifies scalable vs saturated channels
    """
    
    if 'channel' not in df.columns or 'year' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Channel and year data required", showarrow=False, font=dict(size=20))
        return fig
    
    years = sorted(df['year'].unique())
    if len(years) < 2:
        fig = go.Figure()
        fig.add_annotation(text="Multiple years required", showarrow=False, font=dict(size=20))
        return fig
    
    current_year = years[-1]
    previous_year = years[-2]
    
    # Calculate metrics by channel
    current_sales = df[df['year'] == current_year].groupby('channel')['sales_eur'].sum()
    previous_sales = df[df['year'] == previous_year].groupby('channel')['sales_eur'].sum()
    
    # Growth rate and elasticity
    growth_rate = ((current_sales - previous_sales) / previous_sales * 100).fillna(0)
    
    # Calculate overall market growth
    overall_current = df[df['year'] == current_year]['sales_eur'].sum()
    overall_previous = df[df['year'] == previous_year]['sales_eur'].sum()
    overall_growth = ((overall_current - overall_previous) / overall_previous * 100)
    
    # Elasticity = Channel Growth / Overall Growth
    elasticity = (growth_rate / overall_growth) if overall_growth != 0 else growth_rate * 0
    
    scatter_data = pd.DataFrame({
        'channel': current_sales.index,
        'size': current_sales.values,
        'growth': growth_rate.values,
        'elasticity': elasticity.values
    })
    
    scatter_data['share'] = (scatter_data['size'] / scatter_data['size'].sum()) * 100
    
    fig = go.Figure()
    custom = np.stack((scatter_data['size'], scatter_data['share'], scatter_data['growth']), axis=-1)
    
    fig.add_trace(go.Scatter(
        x=scatter_data['elasticity'],
        y=scatter_data['growth'],
        mode='markers+text',
        customdata=custom,
        marker=dict(
            size=scatter_data['share'] * 1.2 + 12,
            color=scatter_data['growth'],
            colorscale=[[0, '#fb7185'], [0.5, '#fbbf24'], [1, '#22c55e']],
            showscale=True,
            colorbar=dict(title="Growth %", tickformat='.1f'),
            line=dict(width=2, color='rgba(15,23,42,0.3)')
        ),
        text=scatter_data['channel'],
        textposition='top center',
        textfont=dict(size=12, color='#38bdf8'),
        hovertemplate=(
            '<b>%{text}</b><br>'
            'Elasticity: %{x:.2f}<br>'
            'Growth: %{y:.1f}%<br>'
            'Revenue: €%{customdata[0]:,.0f}<br>'
            'Share: %{customdata[1]:.1f}%'
            '<extra></extra>'
        )
    ))
    
    fig.add_hline(
        y=overall_growth,
        line_dash="dash",
        line_color='#94a3b8',
        annotation_text=f"Overall Growth: {overall_growth:.1f}%",
        annotation_position='top left',
        annotation_font=dict(color='#38bdf8')
    )
    fig.add_vline(
        x=1,
        line_dash="dash",
        line_color='#38bdf8',
        annotation_text="Elasticity = 1",
        annotation_position='top right',
        annotation_font=dict(color='#38bdf8')
    )
    
    max_elast = scatter_data['elasticity'].max()
    max_growth = scatter_data['growth'].max()
    min_growth = scatter_data['growth'].min()
    
    annotations = [
        dict(x=max_elast * 0.75, y=max_growth * 0.85,
             text="<b>🚀 Scalable</b><br>Double-down", showarrow=False,
             font=dict(size=11, color='#22c55e')),
        dict(x=max_elast * 0.75, y=min_growth * 0.9,
             text="<b>🛠 Turnaround</b><br>Reassess role", showarrow=False,
             font=dict(size=11, color='#fb7185'))
    ]
    
    fig.update_layout(
        title={
            'text': 'Channel Growth Elasticity Scatter<br><span style="font-size:12px;color:#38bdf8">KPI: Scalability vs Market Momentum</span>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'color': '#38bdf8'}
        },
        xaxis_title="Growth Elasticity (vs Market)",
        yaxis_title="Channel Growth Rate (%)",
        height=600,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        annotations=annotations,
        font=dict(color='#e2e8f0')
    )
    fig.update_xaxes(gridcolor='rgba(148,163,184,0.3)', zeroline=True, zerolinecolor='#94a3b8', tickfont=dict(color='#94a3b8'), title_font=dict(color='#38bdf8'))
    fig.update_yaxes(gridcolor='rgba(148,163,184,0.3)', tickfont=dict(color='#94a3b8'), title_font=dict(color='#38bdf8'))
    
    return fig


def create_customer_flow_sankey(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Customer Flow Sankey (Channel Migration)
    KPI: Omnichannel Migration Rate
    Purpose: Visualizes cross-channel behavior
    
    Note: This is a simplified version - actual implementation would require
    customer journey data showing channel transitions
    """
    
    if 'channel' not in df.columns or 'product_category' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Channel flow data simulation", showarrow=False, font=dict(size=20))
        return fig
    
    # Simulate channel migration flows (in real scenario, use actual customer journey data)
    # Create flow from Channel → Category
    flows = df.groupby(['channel', 'product_category'])['sales_eur'].sum().reset_index()
    flows = flows.nlargest(15, 'sales_eur')  # Top 15 flows
    
    # Create unique labels
    sources = flows['channel'].unique()
    targets = flows['product_category'].unique()
    
    # Create label list
    labels = list(sources) + list(targets)
    
    # Create indices
    source_idx = [labels.index(s) for s in flows['channel']]
    target_idx = [labels.index(t) for t in flows['product_category']]
    
    # Create colors
    colors = ['rgba(102, 126, 234, 0.4)'] * len(labels)
    
    fig = go.Figure(go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=labels,
            color=colors
        ),
        link=dict(
            source=source_idx,
            target=target_idx,
            value=flows['sales_eur'].values,
            color='rgba(102, 126, 234, 0.2)'
        )
    ))
    
    fig.update_layout(
        title={
            'text': 'Customer Flow Sankey (Channel → Category)<br><sub>KPI: Omnichannel Migration Rate - Cross-Channel Behavior</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        height=600,
        font=dict(size=12)
    )
    
    return fig


def create_margin_per_channel_efficiency(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Margin per Channel Efficiency Plot
    KPI: Channel Margin Efficiency
    Purpose: Exposes high-revenue, low-quality channels
    """
    
    if 'channel' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Channel data not available", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate channel metrics
    channel_metrics = df.groupby('channel').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum'
    }).reset_index()
    
    # Calculate margin
    if 'net_revenue' in df.columns:
        margin_calc = df.groupby('channel').apply(
            lambda x: ((x['net_revenue'].sum() - x['sales_eur'].sum()) / x['sales_eur'].sum() * 100)
        ).reset_index()
        margin_calc.columns = ['channel', 'margin_pct']
        channel_metrics = channel_metrics.merge(margin_calc, on='channel')
    else:
        if 'discount_percent' in df.columns:
            margin_calc = df.groupby('channel')['discount_percent'].mean().reset_index()
            margin_calc.columns = ['channel', 'discount_avg']
            margin_calc['margin_pct'] = 100 - margin_calc['discount_avg']
            channel_metrics = channel_metrics.merge(margin_calc, on='channel')
        else:
            channel_metrics['margin_pct'] = 50
    
    # Calculate efficiency score (Revenue * Margin)
    channel_metrics['efficiency_score'] = channel_metrics['sales_eur'] * channel_metrics['margin_pct'] / 100
    
    # Sort by efficiency
    channel_metrics = channel_metrics.sort_values('efficiency_score', ascending=True)
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Revenue bars
    fig.add_trace(
        go.Bar(
            y=channel_metrics['channel'],
            x=channel_metrics['sales_eur'],
            name='Revenue',
            orientation='h',
            marker_color='#667eea',
            opacity=0.7,
            hovertemplate='<b>%{y}</b><br>Revenue: €%{x:,.0f}<extra></extra>'
        ),
        secondary_y=False
    )
    
    # Margin line
    fig.add_trace(
        go.Scatter(
            y=channel_metrics['channel'],
            x=channel_metrics['margin_pct'],
            mode='markers+lines',
            name='Margin %',
            marker=dict(size=12, color='#10b981', symbol='diamond'),
            line=dict(color='#10b981', width=3),
            hovertemplate='<b>%{y}</b><br>Margin: %{x:.1f}%<extra></extra>'
        ),
        secondary_y=True
    )
    
    fig.update_yaxes(title_text="Revenue (EUR)", secondary_y=False)
    fig.update_yaxes(title_text="Margin (%)", secondary_y=True)

    fig.update_layout(
        title={
            'text': '<b>Channel Margin Efficiency</b><br><span style="font-size:12px;color:#666">Revenue Quality Assessment by Channel</span>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': '#333'}
        },
        height=500,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        hovermode='y unified',
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='center',
            x=0.5
        )
    )
    
    return fig
