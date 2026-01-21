"""
ZARA Sales Analytics - Advanced Analytics Module
Professional analyst-grade charts with rigorous statistical foundations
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
import streamlit as st
from typing import Dict, Any, List, Tuple, Optional


# ==================== EXECUTIVE OVERVIEW ANALYTICS ====================

def calculate_executive_kpis(df: pd.DataFrame, filter_config: Dict) -> Dict[str, float]:
    """Calculate executive-level KPIs with advanced metrics"""
    
    kpis = {}
    
    # Total Revenue
    kpis['total_revenue'] = df['sales_eur'].sum() if 'sales_eur' in df.columns else 0
    
    # Revenue Growth Momentum (acceleration of growth rate)
    if 'year' in df.columns:
        yearly_sales = df.groupby('year')['sales_eur'].sum().sort_index()
        if len(yearly_sales) >= 3:
            growth_rates = yearly_sales.pct_change() * 100
            # Momentum is the change in growth rate
            kpis['growth_momentum'] = growth_rates.diff().iloc[-1] if len(growth_rates) > 1 else 0
        else:
            kpis['growth_momentum'] = 0
    else:
        kpis['growth_momentum'] = 0
    
    # Gross Margin Stability (coefficient of variation)
    if 'net_revenue' in df.columns and 'sales_eur' in df.columns:
        df_temp = df.copy()
        df_temp['margin'] = ((df_temp['net_revenue'] - df_temp['sales_eur']) / df_temp['sales_eur'] * 100)
        margin_std = df_temp['margin'].std()
        margin_mean = df_temp['margin'].mean()
        kpis['margin_stability'] = (1 - (margin_std / margin_mean)) * 100 if margin_mean != 0 else 0
    else:
        kpis['margin_stability'] = 0
    
    # Enterprise Risk Exposure (revenue volatility)
    if 'year' in df.columns:
        yearly_sales = df.groupby('year')['sales_eur'].sum()
        if len(yearly_sales) > 1:
            # Calculate coefficient of variation as risk measure
            kpis['risk_exposure'] = (yearly_sales.std() / yearly_sales.mean()) * 100
        else:
            kpis['risk_exposure'] = 0
    else:
        kpis['risk_exposure'] = 0
    
    return kpis


def create_revenue_decomposition_waterfall(df: pd.DataFrame, decomposition_by: str = 'region', format_func=None) -> go.Figure:
    """
    Chart: Revenue Decomposition Waterfall
    KPI: Total Revenue
    Purpose: Shows absolute scale and contribution drivers
    """
    
    if format_func is None:
        format_func = lambda x, p='': f"{p}{x/1e6:.1f}M" if abs(x) >= 1e6 else f"{p}{x/1e3:.1f}K"
    
    # Determine decomposition column
    decomp_col = {
        'By Region': 'region',
        'By Category': 'product_category',
        'By Channel': 'channel'
    }.get(decomposition_by, 'region')
    
    if decomp_col not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Required data not available", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate contributions
    contributions = df.groupby(decomp_col)['sales_eur'].sum().sort_values(ascending=False)
    
    # Prepare waterfall data
    x_labels = ['Starting Base'] + list(contributions.index) + ['Total Revenue']
    y_values = [0] + list(contributions.values) + [contributions.sum()]
    measures = ['absolute'] + ['relative'] * len(contributions) + ['total']
    
    # Create color scheme
    colors = ['#667eea'] + ['#10b981'] * len(contributions) + ['#764ba2']
    
    fig = go.Figure(go.Waterfall(
        name="Revenue",
        orientation="v",
        measure=measures,
        x=x_labels,
        textposition="outside",
        text=[format_func(v, '€') for v in y_values],
        y=y_values,
        connector={"line": {"color": "rgb(63, 63, 63)", "width": 2, "dash": "dot"}},
        increasing={"marker": {"color": "#10b981"}},
        totals={"marker": {"color": "#764ba2"}},
        hovertemplate='<b>%{x}</b><br>Contribution: €%{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title={
            'text': f'Revenue Decomposition Waterfall {decomposition_by}<br><sub>KPI: Total Revenue - Contribution Analysis</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title=decomp_col.replace('_', ' ').title(),
        yaxis_title='Revenue (EUR)',
        height=550,
        plot_bgcolor='white',
        showlegend=False,
        font=dict(size=11),
        hovermode='x'
    )
    
    fig.update_xaxes(tickangle=-45)
    
    return fig


def create_growth_acceleration_curve(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Revenue Growth Momentum Dashboard
    KPI: Revenue Growth Acceleration
    Purpose: Early warning system for business momentum shifts
    """
    
    if 'year' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Year data required", showarrow=False, font=dict(size=20, color='#0b1a42'))
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return fig
    
    nav_blue = '#0b1a42'
    accent_blue = '#1d4ed8'
    positive_green = '#16a34a'
    negative_red = '#dc2626'
    neutral_orange = '#f97316'
    
    yearly_data = df.groupby('year').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum'
    }).sort_index()
    yearly_data['revenue_growth'] = yearly_data['sales_eur'].pct_change() * 100
    yearly_data['growth_acceleration'] = yearly_data['revenue_growth'].diff()
    
    fig = make_subplots(
        rows=2, cols=2,
        row_heights=[0.6, 0.4],
        column_widths=[0.7, 0.3],
        specs=[[{"rowspan": 2}, {"type": "indicator"}], [None, {"type": "indicator"}]],
        horizontal_spacing=0.08,
        vertical_spacing=0.15
    )
    
    fig.add_trace(
        go.Scatter(
            x=yearly_data.index,
            y=yearly_data['sales_eur'],
            mode='lines',
            name='Revenue',
            line=dict(color=accent_blue, width=3),
            fill='tozeroy',
            fillcolor='rgba(29, 78, 216, 0.12)',
            hovertemplate='<b>Year %{x}</b><br>Revenue: €%{y:,.0f}<extra></extra>'
        ),
        row=1, col=1
    )
    
    growth_colors = [positive_green if g > 0 else negative_red for g in yearly_data['revenue_growth'].fillna(0)]
    fig.add_trace(
        go.Scatter(
            x=yearly_data.index,
            y=yearly_data['revenue_growth'],
            mode='markers+lines+text',
            name='Growth Rate',
            marker=dict(
                size=14,
                color=growth_colors,
                line=dict(width=2, color='white')
            ),
            line=dict(color='rgba(11,26,66,0.35)', width=1, dash='dot'),
            text=[f"{g:+.1f}%" if pd.notna(g) else '' for g in yearly_data['revenue_growth']],
            textposition='top center',
            textfont=dict(size=10, color=nav_blue),
            hovertemplate='<b>Year %{x}</b><br>Growth: %{y:+.1f}%<extra></extra>',
            yaxis='y2'
        ),
        row=1, col=1
    )
    
    latest_revenue = yearly_data['sales_eur'].iloc[-1]
    latest_reference = yearly_data['sales_eur'].iloc[-2] if len(yearly_data) > 1 else latest_revenue
    fig.add_trace(
        go.Indicator(
            mode="number+delta",
            value=latest_revenue,
            number={'prefix': '€', 'valueformat': ',.0f', 'font': {'size': 26, 'color': nav_blue}},
            delta={'reference': latest_reference, 'relative': True, 'valueformat': '.1%'},
            title={'text': f"<b>Latest Revenue</b><br><span style='font-size:11px;color:{nav_blue}'>FY {yearly_data.index[-1]}</span>", 'font': {'size': 12, 'color': nav_blue}},
            domain={'row': 0, 'column': 1}
        ),
        row=1, col=2
    )
    
    latest_growth = yearly_data['revenue_growth'].iloc[-1] if len(yearly_data) > 1 else 0
    prior_growth = yearly_data['revenue_growth'].iloc[-2] if len(yearly_data) > 2 else latest_growth
    latest_accel = yearly_data['growth_acceleration'].iloc[-1] if len(yearly_data) > 2 else 0
    momentum_color = positive_green if latest_accel > 0 else negative_red if latest_accel < 0 else neutral_orange
    fig.add_trace(
        go.Indicator(
            mode="number+delta",
            value=latest_growth if pd.notna(latest_growth) else 0,
            number={'suffix': '%', 'valueformat': '+.1f', 'font': {'size': 26, 'color': momentum_color}},
            delta={'reference': prior_growth if pd.notna(prior_growth) else 0, 'suffix': 'pp', 'valueformat': '+.1f'},
            title={'text': f"<b>Growth Momentum</b><br><span style='font-size:11px;color:{nav_blue}'>YoY Acceleration</span>", 'font': {'size': 12, 'color': nav_blue}},
            domain={'row': 1, 'column': 1}
        ),
        row=2, col=2
    )
    
    fig.add_shape(
        type="line",
        x0=yearly_data.index.min(),
        x1=yearly_data.index.max(),
        y0=0,
        y1=0,
        line=dict(color='#9ca3af', width=1, dash='dash'),
        xref="x",
        yref="y2"
    )
    
    fig.update_layout(
        title={
            'text': '<b>Revenue Growth Momentum Dashboard</b><br><span style="font-size:12px;color:#0b1a42">Track Growth Acceleration & Early Warning Signals</span>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': nav_blue}
        },
        height=480,
        plot_bgcolor='#f8fafc',
        paper_bgcolor='white',
        hovermode='x unified',
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.4,
            bgcolor='rgba(255,255,255,0.85)',
            bordercolor='rgba(11,26,66,0.2)',
            borderwidth=1,
            font=dict(color=nav_blue)
        ),
        margin=dict(t=90, b=50, l=80, r=40),
        font=dict(color=nav_blue, family='Segoe UI')
    )
    fig.update_xaxes(title_text="Year", gridcolor='rgba(11,26,66,0.12)', tickfont=dict(color=nav_blue), title_font=dict(color=nav_blue), row=1, col=1)
    fig.update_yaxes(title_text='Revenue (€)', gridcolor='rgba(11,26,66,0.12)', tickfont=dict(color=nav_blue), title_font=dict(color=nav_blue), row=1, col=1)
    fig.update_yaxes(title_text='Growth Rate (%)', overlaying='y', side='right', gridcolor='rgba(11,26,66,0.12)',
                     zeroline=True, zerolinecolor='rgba(11,26,66,0.3)', tickfont=dict(color=nav_blue), title_font=dict(color=nav_blue))
    
    return fig


def create_margin_control_chart(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Margin Control Chart (Statistical Process Control)
    KPI: Gross Margin Stability
    Purpose: Distinguishes signal from random fluctuation
    """
    
    if 'sales_eur' not in df.columns or 'net_revenue' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Margin data required", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate gross margin percentage
    df_temp = df.copy()
    df_temp['gross_margin_pct'] = ((df_temp['net_revenue'] - df_temp['sales_eur']) / df_temp['sales_eur'] * 100).fillna(0)
    
    # Aggregate by year if available, otherwise use overall distribution
    if 'year' in df.columns:
        margin_data = df_temp.groupby('year')['gross_margin_pct'].mean().sort_index()
        x_axis = margin_data.index
    else:
        # Use rolling window on data
        margin_data = df_temp['gross_margin_pct'].rolling(window=100, min_periods=1).mean()
        x_axis = range(len(margin_data))
    
    # Calculate control limits (Statistical Process Control)
    mean_margin = margin_data.mean()
    std_margin = margin_data.std()
    
    ucl = mean_margin + 3 * std_margin  # Upper Control Limit
    lcl = mean_margin - 3 * std_margin  # Lower Control Limit
    uwl = mean_margin + 2 * std_margin  # Upper Warning Limit
    lwl = mean_margin - 2 * std_margin  # Lower Warning Limit
    
    # Create figure
    fig = go.Figure()
    
    # Control limits
    fig.add_hline(y=ucl, line_dash="dash", line_color="red", annotation_text="UCL (+3σ)", annotation_position="right")
    fig.add_hline(y=uwl, line_dash="dot", line_color="orange", annotation_text="UWL (+2σ)", annotation_position="right")
    fig.add_hline(y=mean_margin, line_dash="solid", line_color="green", line_width=2, annotation_text="Mean", annotation_position="right")
    fig.add_hline(y=lwl, line_dash="dot", line_color="orange", annotation_text="LWL (-2σ)", annotation_position="right")
    fig.add_hline(y=lcl, line_dash="dash", line_color="red", annotation_text="LCL (-3σ)", annotation_position="right")
    
    # Actual margin data
    fig.add_trace(go.Scatter(
        x=x_axis,
        y=margin_data.values,
        mode='lines+markers',
        name='Gross Margin %',
        line=dict(color='#667eea', width=2),
        marker=dict(
            size=8,
            color=margin_data.apply(lambda x: '#ef4444' if x > ucl or x < lcl else '#fbbf24' if x > uwl or x < lwl else '#10b981'),
        ),
        hovertemplate='<b>Period %{x}</b><br>Margin: %{y:.2f}%<extra></extra>'
    ))
    
    fig.update_layout(
        title={
            'text': 'Margin Control Chart (Statistical Process Control)<br><sub>KPI: Gross Margin Stability - Signal vs Noise Detection</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Year" if 'year' in df.columns else "Period",
        yaxis_title="Gross Margin (%)",
        height=500,
        plot_bgcolor='white',
        showlegend=True
    )
    
    return fig


def create_revenue_volatility_risk_fan(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Revenue Volatility Risk Fan
    KPI: Enterprise Risk Exposure
    Purpose: Quantifies downside risk, not optimism
    """
    
    if 'year' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Year data required for volatility analysis", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate yearly revenue
    yearly_revenue = df.groupby('year')['sales_eur'].sum().sort_index()
    
    # Calculate trend line (linear regression)
    years_numeric = np.arange(len(yearly_revenue))
    slope, intercept = np.polyfit(years_numeric, yearly_revenue.values, 1)
    trend = slope * years_numeric + intercept
    
    # Calculate standard deviation of residuals
    residuals = yearly_revenue.values - trend
    std_residual = np.std(residuals)
    
    # Create risk fan (confidence intervals)
    # Project forward one year
    years_extended = np.arange(len(yearly_revenue) + 1)
    trend_extended = slope * years_extended + intercept
    
    # Risk bands (1σ, 2σ, 3σ)
    upper_1sigma = trend_extended + std_residual
    lower_1sigma = trend_extended - std_residual
    upper_2sigma = trend_extended + 2 * std_residual
    lower_2sigma = trend_extended - 2 * std_residual
    upper_3sigma = trend_extended + 3 * std_residual
    lower_3sigma = trend_extended - 3 * std_residual
    
    years_labels = list(yearly_revenue.index) + [yearly_revenue.index[-1] + 1]
    
    fig = go.Figure()
    
    # 3σ band (99.7% confidence)
    fig.add_trace(go.Scatter(
        x=years_labels, y=upper_3sigma,
        fill=None, mode='lines', line_color='rgba(239, 68, 68, 0)',
        showlegend=False, hoverinfo='skip'
    ))
    fig.add_trace(go.Scatter(
        x=years_labels, y=lower_3sigma,
        fill='tonexty', mode='lines', line_color='rgba(239, 68, 68, 0)',
        fillcolor='rgba(239, 68, 68, 0.1)', name='99.7% CI (±3σ)',
        hovertemplate='3σ Range: €%{y:,.0f}<extra></extra>'
    ))
    
    # 2σ band (95% confidence)
    fig.add_trace(go.Scatter(
        x=years_labels, y=upper_2sigma,
        fill=None, mode='lines', line_color='rgba(251, 191, 36, 0)',
        showlegend=False, hoverinfo='skip'
    ))
    fig.add_trace(go.Scatter(
        x=years_labels, y=lower_2sigma,
        fill='tonexty', mode='lines', line_color='rgba(251, 191, 36, 0)',
        fillcolor='rgba(251, 191, 36, 0.15)', name='95% CI (±2σ)',
        hovertemplate='2σ Range: €%{y:,.0f}<extra></extra>'
    ))
    
    # 1σ band (68% confidence)
    fig.add_trace(go.Scatter(
        x=years_labels, y=upper_1sigma,
        fill=None, mode='lines', line_color='rgba(16, 185, 129, 0)',
        showlegend=False, hoverinfo='skip'
    ))
    fig.add_trace(go.Scatter(
        x=years_labels, y=lower_1sigma,
        fill='tonexty', mode='lines', line_color='rgba(16, 185, 129, 0)',
        fillcolor='rgba(16, 185, 129, 0.2)', name='68% CI (±1σ)',
        hovertemplate='1σ Range: €%{y:,.0f}<extra></extra>'
    ))
    
    # Trend line
    fig.add_trace(go.Scatter(
        x=years_labels, y=trend_extended,
        mode='lines', name='Trend',
        line=dict(color='#667eea', width=3, dash='dash'),
        hovertemplate='<b>Year %{x}</b><br>Trend: €%{y:,.0f}<extra></extra>'
    ))
    
    # Actual data
    fig.add_trace(go.Scatter(
        x=list(yearly_revenue.index),
        y=yearly_revenue.values,
        mode='markers',
        name='Actual Revenue',
        marker=dict(size=12, color='#764ba2', symbol='diamond'),
        hovertemplate='<b>Year %{x}</b><br>Revenue: €%{y:,.0f}<extra></extra>'
    ))
    
    # Calculate risk metrics
    cv = (std_residual / yearly_revenue.mean()) * 100
    
    fig.update_layout(
        title={
            'text': f'Revenue Volatility Risk Fan<br><sub>KPI: Enterprise Risk Exposure (CoV: {cv:.1f}%) - Downside Risk Quantification</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Year",
        yaxis_title="Revenue (EUR)",
        height=550,
        plot_bgcolor='white',
        hovermode='x unified',
        legend=dict(orientation="v", yanchor="top", y=0.99, xanchor="left", x=0.01)
    )
    
    return fig


# ==================== GEOGRAPHIC INTELLIGENCE ANALYTICS ====================

def calculate_geographic_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate geographic intelligence KPIs"""
    
    kpis = {}
    
    if 'region' not in df.columns:
        return kpis
    
    # Regional Revenue Share (Herfindahl Index for concentration)
    regional_sales = df.groupby('region')['sales_eur'].sum()
    total_sales = regional_sales.sum()
    shares = (regional_sales / total_sales)
    kpis['regional_concentration_hhi'] = (shares ** 2).sum() * 100
    
    # Regional Growth Rate (weighted average)
    if 'year' in df.columns:
        regional_growth = df.groupby(['region', 'year'])['sales_eur'].sum().unstack(fill_value=0)
        if regional_growth.shape[1] >= 2:
            growth_rates = regional_growth.pct_change(axis=1).iloc[:, -1] * 100
            weights = regional_sales / total_sales
            kpis['weighted_regional_growth'] = (growth_rates * weights).sum()
        else:
            kpis['weighted_regional_growth'] = 0
    else:
        kpis['weighted_regional_growth'] = 0
    
    # Regional Margin Volatility (coefficient of variation across regions)
    if 'net_revenue' in df.columns:
        df_temp = df.copy()
        df_temp['margin'] = ((df_temp['net_revenue'] - df_temp['sales_eur']) / df_temp['sales_eur'] * 100)
        regional_margins = df_temp.groupby('region')['margin'].mean()
        kpis['margin_volatility'] = (regional_margins.std() / regional_margins.mean()) * 100 if regional_margins.mean() != 0 else 0
    else:
        kpis['margin_volatility'] = 0
    
    # Market Maturity Index (composite score)
    # Based on size and growth - placeholder calculation
    kpis['market_maturity_index'] = 50.0  # Placeholder
    
    return kpis


def create_geographic_cartogram(df: pd.DataFrame, metric: str = 'sales_eur', year: int = None) -> go.Figure:
    """
    Chart: Geographic Revenue Intelligence Dashboard
    KPI: Regional Revenue Share with Growth Indicators
    Purpose: Interactive regional performance visualization
    """
    
    if 'country' not in df.columns or metric not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Geographic data not available", showarrow=False, font=dict(size=20))
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        return fig
    
    # Filter by year if specified
    df_filtered = df[df['year'] == year] if year and 'year' in df.columns else df
    
    # Aggregate by country
    group_cols = ['region', 'country'] if 'region' in df.columns else ['country']
    agg_map = {
        metric: 'sum',
        'units_sold': 'sum' if 'units_sold' in df.columns else lambda x: len(x)
    }
    country_data = df_filtered.groupby(group_cols).agg(agg_map).reset_index()
    if 'region' not in df.columns:
        country_data.columns = ['country', 'value', 'units']
        country_data['region'] = 'Global'
    else:
        country_data.columns = ['region', 'country', 'value', 'units']
    country_data['units'] = country_data['units'].fillna(0)
    
    total_value = country_data['value'].sum()
    if total_value == 0:
        fig = go.Figure()
        fig.add_annotation(text="No geographic revenue available", showarrow=False, font=dict(size=20))
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        return fig
    country_data['market_share'] = (country_data['value'] / total_value * 100).round(1)
    
    # Year-over-year growth
    if year and 'year' in df.columns:
        prev_year = year - 1
        prev_data = df[df['year'] == prev_year].groupby('country')[metric].sum() if prev_year in df['year'].values else pd.Series(dtype=float)
        country_data['growth'] = country_data.apply(
            lambda row: ((row['value'] - prev_data.get(row['country'], row['value'])) / prev_data.get(row['country'], row['value']) * 100)
            if row['country'] in prev_data.index and prev_data.get(row['country'], 0) > 0 else 0,
            axis=1
        ).round(1)
    else:
        country_data['growth'] = 0
    
    year_text = f' – {year}' if year else ''
    color_scale = [
        [0.0, '#e0f2fe'],
        [0.35, '#7dd3fc'],
        [0.7, '#38bdf8'],
        [1.0, '#0f172a']
    ]
    
    try:
        custom = country_data[['value', 'market_share', 'growth', 'units']].to_numpy()
        fig = go.Figure()
        fig.add_trace(
            go.Choropleth(
                locations=country_data['country'],
                locationmode='country names',
                z=country_data['market_share'],
                colorscale=color_scale,
                text=country_data['country'],
                customdata=custom,
                colorbar=dict(title="Market Share %", tickformat='.1f', len=0.45),
                marker_line_color='rgba(255,255,255,0.6)',
                marker_line_width=0.5,
                hovertemplate=(
                    '<b>%{text}</b><br>'
                    'Revenue: €%{customdata[0]:,.0f}<br>'
                    'Market Share: %{customdata[1]:.1f}%<br>'
                    'YoY Growth: %{customdata[2]:+.1f}%<br>'
                    'Units: %{customdata[3]:,.0f}<extra></extra>'
                )
            )
        )
        
        fig.update_geos(
            projection_type='natural earth',
            showcountries=True,
            showcoastlines=True,
            coastlinecolor='rgba(15,23,42,0.3)',
            landcolor='rgba(226,232,240,0.65)',
            oceancolor='rgba(15,23,42,0.9)',
            lakecolor='rgba(15,23,42,0.9)',
            bgcolor='rgba(0,0,0,0)'
        )
        
        top_notes = country_data.nlargest(3, 'value')
        insights = '<br>'.join([
            f"<span style='color:#38bdf8'><b>{row.country}</b></span>: €{row.value:,.0f} ({row.market_share:.1f}% share, {row.growth:+.1f}% YoY)"
            for row in top_notes.itertuples()
        ])
        
        fig.update_layout(
            title={
                'text': f"<b>Geographic Revenue Distribution{year_text}</b><br><span style='font-size:12px;color:#38bdf8'>World Market Share & Growth Signals</span>",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 18, 'color': '#38bdf8'}
            },
            height=560,
            margin=dict(t=100, b=10, l=10, r=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e2e8f0')
        )
        
        fig.add_annotation(
            text=f"<b>Top Contributors</b><br>{insights}",
            align='left',
            showarrow=False,
            bgcolor='rgba(8,11,20,0.55)',
            bordercolor='rgba(56,189,248,0.4)',
            borderwidth=1,
            x=0.02,
            y=0.05,
            xref='paper',
            yref='paper',
            font=dict(size=11, color='#f8fafc')
        )
        
        return fig
    
    except Exception:
        fig = go.Figure()
        top_countries = country_data.nlargest(10, 'value')
        fig.add_trace(go.Bar(
            x=top_countries['country'],
            y=top_countries['value'],
            marker_color='#38bdf8',
            text=[f'€{v:,.0f}' for v in top_countries['value']],
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Revenue: €%{y:,.0f}<extra></extra>'
        ))
        fig.update_layout(
            title={
                'text': f'<b>Top 10 Countries by Revenue{year_text}</b>',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'color': '#38bdf8'}
            },
            xaxis_title='Country',
            yaxis_title='Revenue (€)',
            height=550,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#38bdf8')
        )
        return fig


def create_region_growth_scatter(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Regional Performance Quadrant Analysis
    KPI: Regional Growth Rate vs Market Size
    Purpose: Strategic classification of markets for investment decisions
    """
    
    if 'region' not in df.columns or 'year' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Regional year data required", showarrow=False, font=dict(size=20))
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return fig
    
    # Calculate current year size and growth
    years = sorted(df['year'].unique())
    if len(years) < 2:
        fig = go.Figure()
        fig.add_annotation(text="Multiple years required for growth analysis", showarrow=False, font=dict(size=20))
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return fig
    
    current_year = years[-1]
    previous_year = years[-2]
    
    # Calculate metrics by region
    current_sales = df[df['year'] == current_year].groupby('region')['sales_eur'].sum()
    previous_sales = df[df['year'] == previous_year].groupby('region')['sales_eur'].sum()
    
    # Growth rate calculation
    growth_rate = ((current_sales - previous_sales) / previous_sales * 100).fillna(0)
    
    # Create scatter plot data
    scatter_data = pd.DataFrame({
        'region': current_sales.index,
        'size': current_sales.values,
        'growth': growth_rate.values
    })
    
    # Calculate market share for bubble size
    scatter_data['market_share'] = (scatter_data['size'] / scatter_data['size'].sum()) * 100
    
    # Quadrant analysis
    median_size = scatter_data['size'].median()
    median_growth = scatter_data['growth'].median()
    
    # Classify each region into quadrants
    def classify_region(row):
        if row['size'] >= median_size and row['growth'] >= median_growth:
            return 'Stars'
        elif row['size'] >= median_size and row['growth'] < median_growth:
            return 'Cash Cows'
        elif row['size'] < median_size and row['growth'] >= median_growth:
            return 'Rising Stars'
        else:
            return 'Question Marks'
    
    scatter_data['quadrant'] = scatter_data.apply(classify_region, axis=1)
    
    # Color mapping for quadrants
    quadrant_colors = {
        'Stars': '#10b981',
        'Cash Cows': '#3b82f6',
        'Rising Stars': '#f59e0b',
        'Question Marks': '#ef4444'
    }
    
    scatter_data['color'] = scatter_data['quadrant'].map(quadrant_colors)
    
    # Create figure with subplots for better layout
    fig = make_subplots(
        rows=1, cols=2,
        column_widths=[0.7, 0.3],
        specs=[[{"type": "scatter"}, {"type": "bar"}]],
        horizontal_spacing=0.08
    )
    
    # Build custom hover texts
    hover_texts = [
        f'<b>{row["region"]}</b><br>Revenue: €{row["size"]:,.0f}<br>Growth: {row["growth"]:+.1f}%<br>Share: {row["market_share"]:.1f}%<br>Status: {row["quadrant"]}'
        for _, row in scatter_data.iterrows()
    ]
    
    # Main scatter plot
    fig.add_trace(
        go.Scatter(
            x=scatter_data['size'],
            y=scatter_data['growth'],
            mode='markers+text',
            marker=dict(
                size=scatter_data['market_share'] * 3 + 20,
                color=scatter_data['color'],
                line=dict(width=2, color='white'),
                opacity=0.85
            ),
            text=scatter_data['region'],
            textposition='middle center',
            textfont=dict(size=9, color='white', family='Arial Black'),
            hovertemplate='%{customdata}<extra></extra>',
            customdata=hover_texts,
            showlegend=False
        ),
        row=1, col=1
    )
    
    # Add quadrant divider lines
    fig.add_hline(y=median_growth, line_dash="dot", line_color="#999", line_width=1.5, row=1, col=1)
    fig.add_vline(x=median_size, line_dash="dot", line_color="#999", line_width=1.5, row=1, col=1)
    
    # Add quadrant labels as annotations
    max_x = scatter_data['size'].max() * 1.1
    min_x = scatter_data['size'].min() * 0.9
    max_y = scatter_data['growth'].max()
    min_y = scatter_data['growth'].min()
    
    # Bar chart for market share breakdown
    share_data = scatter_data.sort_values('market_share', ascending=True)
    fig.add_trace(
        go.Bar(
            y=share_data['region'],
            x=share_data['market_share'],
            orientation='h',
            marker=dict(
                color=share_data['color'],
                line=dict(width=1, color='white')
            ),
            text=[f'{v:.1f}%' for v in share_data['market_share']],
            textposition='inside',
            textfont=dict(color='white', size=10),
            hovertemplate='<b>%{y}</b><br>Market Share: %{x:.1f}%<extra></extra>',
            showlegend=False
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title={
            'text': f'<b>Regional Strategic Portfolio Analysis</b><br><span style="font-size:12px;color:#666">{previous_year} → {current_year} | Size vs Growth Quadrant Matrix</span>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': '#333'}
        },
        height=520,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        margin=dict(t=80, b=60, l=80, r=40),
        annotations=[
            dict(x=min_x + (median_size - min_x) * 0.5, y=max_y * 0.92, text="🚀 Rising Stars", showarrow=False, font=dict(size=10, color='#f59e0b'), xref='x', yref='y'),
            dict(x=median_size + (max_x - median_size) * 0.5, y=max_y * 0.92, text="⭐ Stars", showarrow=False, font=dict(size=10, color='#10b981'), xref='x', yref='y'),
            dict(x=min_x + (median_size - min_x) * 0.5, y=min_y * 1.1, text="❓ Question Marks", showarrow=False, font=dict(size=10, color='#ef4444'), xref='x', yref='y'),
            dict(x=median_size + (max_x - median_size) * 0.5, y=min_y * 1.1, text="💰 Cash Cows", showarrow=False, font=dict(size=10, color='#3b82f6'), xref='x', yref='y'),
        ]
    )
    
    fig.update_xaxes(title_text="Market Size (€)", gridcolor='#eee', row=1, col=1)
    fig.update_yaxes(title_text="Growth Rate (%)", gridcolor='#eee', row=1, col=1)
    fig.update_xaxes(title_text="Market Share %", gridcolor='#eee', row=1, col=2)
    fig.update_yaxes(title_text="", row=1, col=2)
    
    return fig


def create_margin_distribution_boxplot(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Margin Distribution Box Plot by Region
    KPI: Regional Margin Volatility
    Purpose: Reveals operational instability hidden by averages
    """
    
    if 'region' not in df.columns or 'sales_eur' not in df.columns or 'net_revenue' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Margin data not available", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate margin percentage
    df_temp = df.copy()
    df_temp['margin_pct'] = ((df_temp['net_revenue'] - df_temp['sales_eur']) / df_temp['sales_eur'] * 100).replace([np.inf, -np.inf], np.nan).fillna(0)
    
    # Filter extreme outliers for better visualization
    q1 = df_temp['margin_pct'].quantile(0.05)
    q3 = df_temp['margin_pct'].quantile(0.95)
    df_temp = df_temp[(df_temp['margin_pct'] >= q1) & (df_temp['margin_pct'] <= q3)]
    
    # Get regions sorted by median margin
    region_margins = df_temp.groupby('region')['margin_pct'].median().sort_values(ascending=False)
    
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set2
    
    for idx, region in enumerate(region_margins.index):
        region_data = df_temp[df_temp['region'] == region]['margin_pct']
        
        fig.add_trace(go.Box(
            y=region_data,
            name=region,
            marker_color=colors[idx % len(colors)],
            boxmean='sd',  # Show mean and standard deviation
            hovertemplate='<b>' + region + '</b><br>Margin: %{y:.2f}%<extra></extra>'
        ))
    
    # Add overall mean line
    overall_mean = df_temp['margin_pct'].mean()
    fig.add_hline(y=overall_mean, line_dash="dash", line_color="red", 
                  annotation_text=f"Overall Mean: {overall_mean:.2f}%", annotation_position="right")
    
    fig.update_layout(
        title={
            'text': 'Margin Distribution Box Plot by Region<br><sub>KPI: Regional Margin Volatility - Operational Stability Analysis</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        yaxis_title="Gross Margin (%)",
        xaxis_title="Region",
        height=550,
        plot_bgcolor='white',
        showlegend=True
    )
    
    return fig


def create_market_maturity_scurve(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Market Maturity S-Curve
    KPI: Market Maturity Index
    Purpose: Aligns strategy with lifecycle stage
    """
    
    if 'country' not in df.columns or 'year' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Country and year data required", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate market metrics
    years = sorted(df['year'].unique())
    if len(years) < 2:
        fig = go.Figure()
        fig.add_annotation(text="Multiple years required", showarrow=False, font=dict(size=20))
        return fig
    
    # For each country, calculate maturity score based on:
    # 1. Market size (current revenue)
    # 2. Growth rate
    # 3. Revenue stability
    
    country_metrics = []
    
    for country in df['country'].unique():
        country_df = df[df['country'] == country]
        
        # Current size
        current_revenue = country_df[country_df['year'] == years[-1]]['sales_eur'].sum()
        
        # Growth rate
        if len(years) >= 2:
            prev_revenue = country_df[country_df['year'] == years[-2]]['sales_eur'].sum()
            growth_rate = ((current_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else 0
        else:
            growth_rate = 0
        
        # Revenue stability (coefficient of variation over time)
        yearly_revenue = country_df.groupby('year')['sales_eur'].sum()
        cv = (yearly_revenue.std() / yearly_revenue.mean()) if yearly_revenue.mean() > 0 else 0
        
        # Maturity score: high size + low growth + low volatility = mature market
        # Normalize to 0-100 scale
        size_score = min(100, (current_revenue / df['sales_eur'].sum()) * 1000)  # Normalize
        growth_score = max(0, min(100, 100 - growth_rate))  # Inverse of growth
        stability_score = max(0, min(100, (1 - cv) * 100))  # Inverse of volatility
        
        maturity_index = (size_score * 0.4 + growth_score * 0.4 + stability_score * 0.2)
        
        country_metrics.append({
            'country': country,
            'revenue': current_revenue,
            'growth': growth_rate,
            'maturity_index': maturity_index
        })
    
    maturity_df = pd.DataFrame(country_metrics).sort_values('maturity_index')
    
    # Categorize markets
    maturity_df['stage'] = pd.cut(
        maturity_df['maturity_index'],
        bins=[0, 25, 50, 75, 100],
        labels=['Emerging', 'Growing', 'Mature', 'Saturated']
    )
    
    # Create S-curve visualization
    fig = go.Figure()
    
    # Color by stage
    stage_colors = {
        'Emerging': '#10b981',
        'Growing': '#fbbf24',
        'Mature': '#667eea',
        'Saturated': '#ef4444'
    }
    
    for stage in ['Emerging', 'Growing', 'Mature', 'Saturated']:
        stage_data = maturity_df[maturity_df['stage'] == stage]
        
        if len(stage_data) > 0:
            # Build custom hover text list
            hover_texts = [f'<b>{row["country"]}</b><br>Maturity: {row["maturity_index"]:.1f}<br>Revenue: €{row["revenue"]:,.0f}<br>Growth: {row["growth"]:.1f}%' for _, row in stage_data.iterrows()]
            
            fig.add_trace(go.Scatter(
                x=stage_data['maturity_index'],
                y=stage_data['revenue'],
                mode='markers+text',
                name=stage,
                marker=dict(
                    size=(stage_data['revenue'] / maturity_df['revenue'].max() * 50 + 10).tolist(),
                    color=stage_colors[stage],
                    line=dict(width=2, color='white'),
                    opacity=0.85
                ),
                text=stage_data['country'],
                textposition='top center',
                textfont=dict(size=9, color='#333'),
                hovertemplate='%{customdata}<extra></extra>',
                customdata=hover_texts
            ))
    
    # Add stage boundaries
    fig.add_vline(x=25, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=50, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=75, line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title={
            'text': '<b>Market Maturity S-Curve</b><br><span style="font-size:12px;color:#666">Lifecycle Stage Classification by Market</span>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': '#333'}
        },
        xaxis_title="Market Maturity Index (0=Emerging, 100=Saturated)",
        yaxis_title="Market Size (Revenue EUR)",
        yaxis_type="log",
        height=550,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        showlegend=True,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='center',
            x=0.5,
            bgcolor='rgba(255,255,255,0.9)',
            bordercolor='#ddd',
            borderwidth=1
        ),
        margin=dict(t=100, b=60, l=80, r=40),
        xaxis=dict(gridcolor='#eee', zerolinecolor='#ddd'),
        yaxis=dict(gridcolor='#eee', zerolinecolor='#ddd')
    )
    
    return fig
