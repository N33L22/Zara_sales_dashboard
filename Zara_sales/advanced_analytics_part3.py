"""
ZARA Sales Analytics - Advanced Analytics Module (Part 3)
Pricing, Data Explorer, and Data Quality Analytics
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
from sklearn.decomposition import PCA
import streamlit as st
from typing import Dict, Any, List, Tuple, Optional


# ==================== PRICING & VOLUME DRIVERS ANALYTICS ====================

def calculate_pricing_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate pricing and volume driver KPIs"""
    
    kpis = {}
    
    if 'year' not in df.columns:
        return kpis
    
    years = sorted(df['year'].unique())
    if len(years) < 2:
        return kpis
    
    current_year = years[-1]
    previous_year = years[-2]
    
    # Get data for both years
    current_df = df[df['year'] == current_year]
    previous_df = df[df['year'] == previous_year]
    
    # Calculate components
    current_revenue = current_df['sales_eur'].sum()
    previous_revenue = previous_df['sales_eur'].sum()
    
    current_volume = current_df['units_sold'].sum() if 'units_sold' in df.columns else 1
    previous_volume = previous_df['units_sold'].sum() if 'units_sold' in df.columns else 1
    
    current_price = current_revenue / current_volume if current_volume > 0 else 0
    previous_price = previous_revenue / previous_volume if previous_volume > 0 else 0
    
    # Price Effect: (ΔPrice) × Previous Volume
    kpis['price_effect'] = ((current_price - previous_price) * previous_volume) if previous_volume > 0 else 0
    kpis['price_effect_pct'] = (kpis['price_effect'] / previous_revenue * 100) if previous_revenue > 0 else 0
    
    # Volume Effect: (ΔVolume) × Previous Price
    kpis['volume_effect'] = ((current_volume - previous_volume) * previous_price) if previous_price > 0 else 0
    kpis['volume_effect_pct'] = (kpis['volume_effect'] / previous_revenue * 100) if previous_revenue > 0 else 0
    
    # Mix Effect (residual)
    total_change = current_revenue - previous_revenue
    kpis['mix_effect'] = total_change - kpis['price_effect'] - kpis['volume_effect']
    kpis['mix_effect_pct'] = (kpis['mix_effect'] / previous_revenue * 100) if previous_revenue > 0 else 0
    
    # Price Sensitivity Index
    if 'price' in df.columns and 'units_sold' in df.columns:
        # Calculate correlation between price and units
        price_unit_corr = df.groupby('product_category').apply(
            lambda x: x['price'].corr(x['units_sold']) if len(x) > 3 else 0
        ).mean()
        kpis['price_sensitivity'] = abs(price_unit_corr) * 100
    else:
        kpis['price_sensitivity'] = 50.0  # Placeholder
    
    return kpis


def create_revenue_bridge_waterfall(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Revenue Bridge Waterfall (Price–Volume–Mix)
    KPI: Price Effect
    Purpose: Isolates pricing contribution cleanly
    """
    
    pricing_kpis = calculate_pricing_kpis(df)
    
    if not pricing_kpis:
        fig = go.Figure()
        fig.add_annotation(text="Multiple years required for price-volume decomposition", 
                          showarrow=False, font=dict(size=20))
        return fig
    
    years = sorted(df['year'].unique())
    prev_year = years[-2] if len(years) >= 2 else years[0]
    curr_year = years[-1]
    
    prev_revenue = df[df['year'] == prev_year]['sales_eur'].sum()
    curr_revenue = df[df['year'] == curr_year]['sales_eur'].sum()
    
    # Waterfall components
    x_labels = [
        f'{prev_year}<br>Revenue',
        'Price<br>Effect',
        'Volume<br>Effect',
        'Mix<br>Effect',
        f'{curr_year}<br>Revenue'
    ]
    
    y_values = [
        prev_revenue,
        pricing_kpis['price_effect'],
        pricing_kpis['volume_effect'],
        pricing_kpis['mix_effect'],
        curr_revenue
    ]
    
    measures = ['absolute', 'relative', 'relative', 'relative', 'total']
    
    # Format values
    def fmt(v):
        return f"€{v/1e6:.1f}M" if abs(v) >= 1e6 else f"€{v/1e3:.1f}K"
    
    text_values = [fmt(v) for v in y_values]
    
    fig = go.Figure(go.Waterfall(
        name="Revenue Bridge",
        orientation="v",
        measure=measures,
        x=x_labels,
        textposition="outside",
        text=text_values,
        y=y_values,
        connector={"line": {"color": "rgb(63, 63, 63)", "width": 2}},
        decreasing={"marker": {"color": "#ef4444"}},
        increasing={"marker": {"color": "#10b981"}},
        totals={"marker": {"color": "#667eea"}},
        hovertemplate='<b>%{x}</b><br>Impact: €%{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title={
            'text': f'Revenue Bridge Waterfall: {prev_year} → {curr_year}<br>' +
                    f'<sub>KPI: Price Effect ({pricing_kpis["price_effect_pct"]:+.1f}%) - Clean Price/Volume/Mix Decomposition</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        yaxis_title="Revenue Impact (EUR)",
        height=550,
        plot_bgcolor='white',
        showlegend=False
    )
    
    return fig


def create_volume_impact_decomposition(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Volume Impact Decomposition Chart
    KPI: Volume Effect
    Purpose: Shows demand-driven growth vs noise
    """
    
    if 'year' not in df.columns or 'product_category' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Category and year data required", showarrow=False, font=dict(size=20))
        return fig
    
    years = sorted(df['year'].unique())
    if len(years) < 2:
        fig = go.Figure()
        fig.add_annotation(text="Multiple years required", showarrow=False, font=dict(size=20))
        return fig
    
    curr_year = years[-1]
    prev_year = years[-2]
    
    # Calculate volume changes by category
    curr_volume = df[df['year'] == curr_year].groupby('product_category')['units_sold'].sum()
    prev_volume = df[df['year'] == prev_year].groupby('product_category')['units_sold'].sum()
    
    volume_change = (curr_volume - prev_volume).fillna(0)
    volume_change_pct = ((curr_volume - prev_volume) / prev_volume * 100).fillna(0)
    
    # Sort by absolute change
    volume_change_sorted = volume_change.sort_values(ascending=True)
    
    # Create colors based on positive/negative
    colors = ['#10b981' if v > 0 else '#ef4444' for v in volume_change_sorted.values]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=volume_change_sorted.index,
        x=volume_change_sorted.values,
        orientation='h',
        marker_color=colors,
        text=[f"{v:+,.0f}" for v in volume_change_sorted.values],
        textposition='auto',
        hovertemplate='<b>%{y}</b><br>Volume Change: %{x:+,.0f} units<extra></extra>'
    ))
    
    fig.add_vline(x=0, line_width=2, line_color="black")
    
    fig.update_layout(
        title={
            'text': f'Volume Impact Decomposition by Category ({prev_year} → {curr_year})<br><sub>KPI: Volume Effect - Demand-Driven Growth Analysis</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Volume Change (Units)",
        yaxis_title="Product Category",
        height=600,
        plot_bgcolor='white',
        showlegend=False
    )
    
    return fig


def create_assortment_mix_shift_heatmap(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Assortment Mix Shift Heatmap
    KPI: Mix Effect
    Purpose: Reveals silent revenue cannibalization
    """
    
    if 'year' not in df.columns or 'product_category' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Category and year data required", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate category mix by year
    category_year_revenue = df.groupby(['year', 'product_category'])['sales_eur'].sum().unstack(fill_value=0)
    
    # Calculate percentage mix
    category_year_pct = category_year_revenue.div(category_year_revenue.sum(axis=1), axis=0) * 100
    
    # Calculate year-over-year change in mix
    mix_change = category_year_pct.diff().fillna(0)
    
    fig = go.Figure()
    change_trace = go.Heatmap(
        z=mix_change.T.values,
        x=mix_change.index,
        y=mix_change.columns,
        colorscale=[[0, '#fb7185'], [0.5, '#fef9c3'], [1, '#22c55e']],
        zmid=0,
        text=np.round(mix_change.T.values, 1),
        texttemplate='%{text}pp',
        textfont={"size": 10},
        colorbar=dict(title="Mix Shift (pp)", len=0.7),
        hovertemplate='<b>%{y}</b><br>Year: %{x}<br>Mix Change: %{z:.2f}pp<extra></extra>',
        name='Mix Shift',
        visible=True
    )
    
    level_trace = go.Heatmap(
        z=category_year_pct.T.values,
        x=category_year_pct.index,
        y=category_year_pct.columns,
        colorscale='Blues',
        zmin=0,
        zmax=100,
        text=np.round(category_year_pct.T.values, 1),
        texttemplate='%{text}%',
        textfont={"size": 10},
        colorbar=dict(title="Mix Share (%)", len=0.7),
        hovertemplate='<b>%{y}</b><br>Year: %{x}<br>Mix Share: %{z:.1f}%<extra></extra>',
        name='Mix Share',
        visible=False
    )
    
    fig.add_trace(change_trace)
    fig.add_trace(level_trace)
    
    fig.update_layout(
        updatemenus=[
            dict(
                type='buttons',
                direction='right',
                x=0.5,
                y=1.18,
                xanchor='center',
                buttons=[
                    dict(label='Mix Shift (pp)', method='update',
                         args=[{'visible': [True, False]}, {'coloraxis': None}]),
                    dict(label='Mix Composition (%)', method='update',
                         args=[{'visible': [False, True]}, {'coloraxis': None}])
                ],
                bgcolor='rgba(15,23,42,0.6)',
                bordercolor='#38bdf8',
                font=dict(color='#f8fafc')
            )
        ],
        title={
            'text': 'Assortment Mix Shift Heatmap<br><span style="font-size:12px;color:#38bdf8">KPI: Mix Effect – Portfolio Cannibalization</span>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'color': '#38bdf8'}
        },
        xaxis_title="Year",
        yaxis_title="Product Category",
        height=600,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e2e8f0')
    )
    fig.update_xaxes(gridcolor='rgba(148,163,184,0.3)', tickfont=dict(color='#94a3b8'), title_font=dict(color='#38bdf8'))
    fig.update_yaxes(gridcolor='rgba(148,163,184,0.3)', tickfont=dict(color='#94a3b8'), title_font=dict(color='#38bdf8'))
    fig.add_annotation(
        text='Toggle between mix shift impact (pp) and overall mix composition (%)',
        showarrow=False,
        x=0.5,
        y=1.08,
        xref='paper',
        yref='paper',
        font=dict(color='#94a3b8', size=11)
    )
    
    return fig


def create_price_elasticity_curve(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Price Elasticity Curve
    KPI: Price Sensitivity Index
    Purpose: Identifies where pricing power breaks
    """
    
    if 'price' not in df.columns or 'units_sold' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Price and units data required", showarrow=False, font=dict(size=20))
        return fig
    
    # Create price bins and calculate average units sold
    df_temp = df[df['units_sold'] > 0].copy()
    
    # Create price quantiles
    df_temp['price_bin'] = pd.qcut(df_temp['price'], q=20, duplicates='drop')
    
    # Calculate metrics by price bin
    price_elasticity = df_temp.groupby('price_bin').agg({
        'price': 'mean',
        'units_sold': 'mean',
        'sales_eur': 'sum'
    }).reset_index()
    
    price_elasticity = price_elasticity.sort_values('price')
    
    # Normalize units to show elasticity clearly
    max_units = price_elasticity['units_sold'].max()
    price_elasticity['normalized_units'] = (price_elasticity['units_sold'] / max_units) * 100
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Price line
    fig.add_trace(
        go.Scatter(
            x=price_elasticity['price'],
            y=price_elasticity['normalized_units'],
            mode='lines+markers',
            name='Units Sold (Normalized)',
            line=dict(color='#667eea', width=3),
            marker=dict(size=8),
            hovertemplate='Price: €%{x:.2f}<br>Units Index: %{y:.1f}<extra></extra>'
        ),
        secondary_y=False
    )
    
    # Revenue overlay
    fig.add_trace(
        go.Scatter(
            x=price_elasticity['price'],
            y=price_elasticity['sales_eur'],
            mode='lines+markers',
            name='Revenue',
            line=dict(color='#10b981', width=3, dash='dash'),
            marker=dict(size=8, symbol='diamond'),
            hovertemplate='Price: €%{x:.2f}<br>Revenue: €%{y:,.0f}<extra></extra>'
        ),
        secondary_y=True
    )
    
    # Find optimal price point (maximum revenue)
    optimal_idx = price_elasticity['sales_eur'].idxmax()
    optimal_price = price_elasticity.loc[optimal_idx, 'price']
    optimal_revenue = price_elasticity.loc[optimal_idx, 'sales_eur']
    
    fig.add_vline(
        x=optimal_price,
        line_dash="dot",
        line_color="red",
        annotation_text=f"Revenue Peak: €{optimal_price:.2f}"
    )
    
    fig.update_xaxes(title_text="Average Selling Price (EUR)")
    fig.update_yaxes(title_text="<b>Units Sold Index (normalized)</b>", secondary_y=False)
    fig.update_yaxes(title_text="<b>Total Revenue (EUR)</b>", secondary_y=True)
    
    fig.update_layout(
        title={
            'text': f'Price Elasticity Curve<br><sub>KPI: Price Sensitivity - Optimal Price Point: €{optimal_price:.2f}</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        height=550,
        plot_bgcolor='white',
        hovermode='x unified'
    )
    
    return fig


# ==================== DATA EXPLORER ANALYTICS ====================

def calculate_explorer_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate data explorer KPIs"""
    
    kpis = {}
    
    if 'sales_eur' in df.columns:
        # Metric Distribution Shape (skewness)
        kpis['revenue_skewness'] = df['sales_eur'].skew()
        kpis['revenue_kurtosis'] = df['sales_eur'].kurtosis()
    
    # Outlier Intensity (using IQR method)
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        outlier_pcts = []
        for col in numeric_cols[:5]:  # Check first 5 numeric columns
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = ((df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR))).sum()
            outlier_pcts.append(outliers / len(df) * 100)
        kpis['outlier_intensity'] = np.mean(outlier_pcts)
    else:
        kpis['outlier_intensity'] = 0
    
    # Dimensional Correlation Strength (average absolute correlation)
    if len(numeric_cols) > 1:
        corr_matrix = df[numeric_cols].corr().abs()
        # Get upper triangle (excluding diagonal)
        upper_triangle = corr_matrix.where(
            np.triu(np.ones(corr_matrix.shape), k=1).astype(bool)
        )
        kpis['avg_correlation'] = upper_triangle.stack().mean() * 100
    else:
        kpis['avg_correlation'] = 0
    
    # Temporal Granularity Impact
    kpis['temporal_granularity'] = 100.0  # Placeholder
    
    return kpis


def create_distribution_kernel_density_plot(df: pd.DataFrame, metric: str = 'sales_eur') -> go.Figure:
    """
    Chart: Distribution + Kernel Density Plot
    KPI: Metric Distribution Shape
    Purpose: Prevents false mean-based conclusions
    """
    
    if metric not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text=f"Metric '{metric}' not available", showarrow=False, font=dict(size=20))
        return fig
    
    data = df[df[metric] > 0][metric].copy()
    
    # Remove extreme outliers for better visualization
    q1 = data.quantile(0.01)
    q99 = data.quantile(0.99)
    data_filtered = data[(data >= q1) & (data <= q99)]
    
    fig = go.Figure()
    
    # Histogram
    fig.add_trace(go.Histogram(
        x=data_filtered,
        nbinsx=50,
        name='Distribution',
        marker_color='#667eea',
        opacity=0.6,
        histnorm='probability density',
        hovertemplate='Value: %{x:,.0f}<br>Density: %{y:.4f}<extra></extra>'
    ))
    
    # Kernel Density Estimation
    if len(data_filtered) > 10:
        kde = gaussian_kde(data_filtered)
        x_range = np.linspace(data_filtered.min(), data_filtered.max(), 500)
        kde_values = kde(x_range)
        
        fig.add_trace(go.Scatter(
            x=x_range,
            y=kde_values,
            mode='lines',
            name='KDE',
            line=dict(color='#ef4444', width=3),
            hovertemplate='Value: %{x:,.0f}<br>Density: %{y:.4f}<extra></extra>'
        ))
    
    # Add statistical markers
    mean_val = data_filtered.mean()
    median_val = data_filtered.median()
    mode_val = data_filtered.mode()[0] if len(data_filtered.mode()) > 0 else median_val
    
    fig.add_vline(x=mean_val, line_dash="dash", line_color="green", 
                  annotation_text=f"Mean: {mean_val:,.0f}")
    fig.add_vline(x=median_val, line_dash="dot", line_color="orange",
                  annotation_text=f"Median: {median_val:,.0f}")
    
    # Calculate statistics
    skewness = data_filtered.skew()
    kurtosis = data_filtered.kurtosis()
    
    fig.update_layout(
        title={
            'text': f'Distribution Analysis: {metric.replace("_", " ").title()}<br>' +
                    f'<sub>KPI: Distribution Shape (Skew: {skewness:.2f}, Kurtosis: {kurtosis:.2f}) - Statistical Reality Check</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title=metric.replace('_', ' ').title(),
        yaxis_title="Probability Density",
        height=550,
        plot_bgcolor='white',
        showlegend=True
    )
    
    return fig


def create_outlier_leverage_plot(df: pd.DataFrame, metric: str = 'sales_eur') -> go.Figure:
    """
    Chart: Outlier Leverage Plot
    KPI: Outlier Intensity
    Purpose: Shows how few records distort totals
    """
    
    if metric not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text=f"Metric '{metric}' not available", showarrow=False, font=dict(size=20))
        return fig
    
    # Sort data by metric
    data_sorted = df[df[metric] > 0][metric].sort_values(ascending=False).reset_index(drop=True)
    
    # Calculate cumulative contribution
    cumulative_sum = data_sorted.cumsum()
    cumulative_pct = (cumulative_sum / data_sorted.sum()) * 100
    
    # Calculate percentile of records
    record_pct = (data_sorted.index + 1) / len(data_sorted) * 100
    
    fig = go.Figure()
    
    # Lorenz curve
    fig.add_trace(go.Scatter(
        x=record_pct,
        y=cumulative_pct,
        mode='lines',
        name='Actual Distribution',
        line=dict(color='#667eea', width=3),
        fill='tonexty',
        fillcolor='rgba(102, 126, 234, 0.2)',
        hovertemplate='Records: %{x:.1f}%<br>Contribution: %{y:.1f}%<extra></extra>'
    ))
    
    # Perfect equality line
    fig.add_trace(go.Scatter(
        x=[0, 100],
        y=[0, 100],
        mode='lines',
        name='Perfect Equality',
        line=dict(color='gray', width=2, dash='dash'),
        hovertemplate='Perfect Distribution<extra></extra>'
    ))
    
    # Find top 10% contribution
    idx_10 = int(len(record_pct) * 0.1)
    top_10_contribution = cumulative_pct.iloc[idx_10] if idx_10 < len(cumulative_pct) else 0
    
    fig.add_trace(go.Scatter(
        x=[10],
        y=[top_10_contribution],
        mode='markers',
        name=f'Top 10% Point',
        marker=dict(size=15, color='red', symbol='star'),
        hovertemplate=f'<b>Top 10% of records</b><br>contribute {top_10_contribution:.1f}% of total<extra></extra>'
    ))
    
    fig.update_layout(
        title={
            'text': f'Outlier Leverage Plot: {metric.replace("_", " ").title()}<br>' +
                    f'<sub>KPI: Outlier Intensity (Top 10% = {top_10_contribution:.1f}%) - Concentration Risk</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Cumulative % of Records (sorted by value)",
        yaxis_title=f"Cumulative % of {metric.replace('_', ' ').title()}",
        height=550,
        plot_bgcolor='white',
        xaxis=dict(range=[0, 100]),
        yaxis=dict(range=[0, 105])
    )
    
    return fig


def create_interactive_correlation_heatmap(df: pd.DataFrame, threshold: float = 0.3) -> go.Figure:
    """
    Chart: Interactive Correlation Heatmap
    KPI: Dimensional Correlation Strength
    Purpose: Guides hypothesis formation
    """
    
    # Select numeric columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Limit to key columns for readability
    key_cols = ['sales_eur', 'units_sold', 'price', 'discount_percent', 'popularity_score', 'asp_eur', 'net_revenue']
    available_cols = [col for col in key_cols if col in numeric_cols]
    
    if len(available_cols) < 2:
        # Use all numeric columns if key columns not available
        available_cols = numeric_cols[:15]  # Limit to first 15
    
    if len(available_cols) < 2:
        fig = go.Figure()
        fig.add_annotation(text="Insufficient numeric data for correlation analysis", 
                          showarrow=False, font=dict(size=20))
        return fig
    
    corr_matrix = df[available_cols].corr()
    corr_abs = corr_matrix.abs()
    
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
    corr_masked = corr_matrix.where(mask)
    corr_abs_masked = corr_abs.where(mask)
    
    corr_filtered = corr_masked.where(abs(corr_masked) >= threshold)
    corr_abs_filtered = corr_abs_masked.where(corr_abs_masked >= threshold)
    
    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        z=corr_filtered.values,
        x=corr_filtered.columns,
        y=corr_filtered.columns,
        colorscale='RdBu_r',
        zmid=0,
        zmin=-1,
        zmax=1,
        text=np.round(corr_filtered.values, 2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="Correlation", len=0.75),
        hovertemplate='<b>%{x} vs %{y}</b><br>Correlation: %{z:.3f}<extra></extra>',
        name='Signed',
        visible=True
    ))
    fig.add_trace(go.Heatmap(
        z=corr_abs_filtered.values,
        x=corr_abs_filtered.columns,
        y=corr_abs_filtered.columns,
        colorscale='Tealgrn',
        zmin=0,
        zmax=1,
        text=np.round(corr_abs_filtered.values, 2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="|Correlation|", len=0.75),
        hovertemplate='<b>%{x} vs %{y}</b><br>|Correlation|: %{z:.3f}<extra></extra>',
        name='Absolute',
        visible=False
    ))
    
    fig.update_layout(
        updatemenus=[
            dict(
                type='buttons',
                direction='right',
                x=0.5,
                y=1.15,
                xanchor='center',
                buttons=[
                    dict(label='Signed Correlation', method='update', args=[{'visible': [True, False]}]),
                    dict(label='Absolute Strength', method='update', args=[{'visible': [False, True]}])
                ],
                bgcolor='rgba(15,23,42,0.6)',
                bordercolor='#38bdf8',
                font=dict(color='#f8fafc')
            )
        ],
        title={
            'text': f'Interactive Correlation Heatmap (|r| ≥ {threshold})<br><span style="font-size:12px;color:#38bdf8">KPI: Dimensional Correlation Strength</span>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'color': '#38bdf8'}
        },
        height=620,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e2e8f0')
    )
    fig.update_xaxes(title_text='Feature', tickfont=dict(color='#94a3b8'), title_font=dict(color='#38bdf8'), showgrid=False)
    fig.update_yaxes(title_text='Feature', tickfont=dict(color='#94a3b8'), title_font=dict(color='#38bdf8'), showgrid=False)
    fig.add_annotation(
        text='Use buttons to switch between signed correlation and absolute magnitude views.',
        showarrow=False,
        x=0.5,
        y=1.05,
        xref='paper',
        yref='paper',
        font=dict(color='#94a3b8', size=11)
    )
    
    return fig


def create_granularity_sensitivity_timeline(df: pd.DataFrame, metric: str = 'sales_eur') -> go.Figure:
    """
    Chart: Granularity Sensitivity Timeline
    KPI: Temporal Granularity Impact
    Purpose: Shows how aggregation hides behavior
    """
    
    if 'year' not in df.columns or metric not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Year and metric data required", showarrow=False, font=dict(size=20))
        return fig
    
    fig = go.Figure()
    
    # Yearly aggregation
    yearly_data = df.groupby('year')[metric].sum()
    fig.add_trace(go.Scatter(
        x=yearly_data.index,
        y=yearly_data.values,
        mode='lines+markers',
        name='Yearly',
        line=dict(color='#667eea', width=4),
        marker=dict(size=12),
        hovertemplate='<b>Year %{x}</b><br>Total: €%{y:,.0f}<extra></extra>'
    ))
    
    # Quarterly aggregation if possible
    if 'season' in df.columns:
        season_order = {'Spring': 1, 'Summer': 2, 'Fall': 3, 'Winter': 4}
        df_temp = df.copy()
        df_temp['season_num'] = df_temp['season'].map(season_order)
        df_temp['year_season'] = df_temp['year'] + (df_temp['season_num'] - 1) * 0.25
        
        seasonal_data = df_temp.groupby('year_season')[metric].sum().sort_index()
        
        fig.add_trace(go.Scatter(
            x=seasonal_data.index,
            y=seasonal_data.values,
            mode='lines+markers',
            name='Seasonal',
            line=dict(color='#10b981', width=2),
            marker=dict(size=6),
            hovertemplate='Period: %{x:.2f}<br>Total: €%{y:,.0f}<extra></extra>'
        ))
    
    # Calculate volatility at different granularities
    yearly_cv = (yearly_data.std() / yearly_data.mean()) * 100 if yearly_data.mean() > 0 else 0
    
    fig.update_layout(
        title={
            'text': f'Granularity Sensitivity Timeline<br><sub>KPI: Temporal Granularity Impact (Yearly CV: {yearly_cv:.1f}%) - Aggregation Effects</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Time Period",
        yaxis_title=metric.replace('_', ' ').title(),
        height=550,
        plot_bgcolor='white',
        hovermode='x unified'
    )
    
    return fig


# ==================== DATA QUALITY REPORT ANALYTICS ====================

def calculate_quality_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate data quality KPIs"""
    
    kpis = {}
    
    # Completeness Score
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = df.isnull().sum().sum()
    kpis['completeness_score'] = ((total_cells - missing_cells) / total_cells * 100) if total_cells > 0 else 0
    
    # Consistency Error Rate
    # Check for logical inconsistencies
    errors = 0
    if 'sales_eur' in df.columns and 'units_sold' in df.columns and 'price' in df.columns:
        # Check if sales ≈ units × price
        df_temp = df.dropna(subset=['sales_eur', 'units_sold', 'price'])
        expected_sales = df_temp['units_sold'] * df_temp['price']
        tolerance = 0.05  # 5% tolerance
        errors += ((abs(df_temp['sales_eur'] - expected_sales) / expected_sales) > tolerance).sum()
    
    kpis['consistency_error_rate'] = (errors / len(df) * 100) if len(df) > 0 else 0
    
    # Outlier Contamination Rate
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        outlier_counts = []
        for col in numeric_cols[:5]:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = ((df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR))).sum()
            outlier_counts.append(outliers)
        kpis['outlier_contamination'] = (np.mean(outlier_counts) / len(df) * 100) if len(df) > 0 else 0
    else:
        kpis['outlier_contamination'] = 0
    
    # Data Freshness Index (placeholder)
    kpis['freshness_index'] = 95.0  # Placeholder
    
    return kpis


def create_completeness_matrix(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Completeness Matrix (Field × Time)
    KPI: Completeness Score
    Purpose: Identifies structural data gaps
    """
    
    if 'year' not in df.columns:
        # Show overall completeness
        completeness = (1 - df.isnull().mean()) * 100
        completeness_df = completeness.to_frame('Completeness %').reset_index()
        completeness_df.columns = ['Field', 'Completeness %']
        
        fig = go.Figure(data=[go.Bar(
            y=completeness_df['Field'],
            x=completeness_df['Completeness %'],
            orientation='h',
            marker_color=completeness_df['Completeness %'],
            marker_colorscale='RdYlGn',
            marker_cmin=0,
            marker_cmax=100,
            text=completeness_df['Completeness %'].round(1),
            texttemplate='%{text}%',
            textposition='auto',
            hovertemplate='<b>%{y}</b><br>Completeness: %{x:.1f}%<extra></extra>'
        )])
        
        fig.update_layout(
            title='Field Completeness Overview<br><sub>KPI: Completeness Score - Data Gap Analysis</sub>',
            xaxis_title="Completeness (%)",
            yaxis_title="Field",
            height=600,
            plot_bgcolor='white'
        )
        
        return fig
    
    # Create completeness matrix by year
    fields = df.columns.tolist()
    years = sorted(df['year'].unique())
    
    # Limit fields for readability
    key_fields = ['sales_eur', 'units_sold', 'product_category', 'country', 'channel', 'price', 'discount_percent']
    available_fields = [f for f in key_fields if f in fields] + [f for f in fields if f not in key_fields][:10]
    
    completeness_matrix = []
    
    for year in years:
        year_data = df[df['year'] == year]
        year_completeness = (1 - year_data[available_fields].isnull().mean()) * 100
        completeness_matrix.append(year_completeness.values)
    
    completeness_matrix = np.array(completeness_matrix).T
    
    fig = go.Figure(data=go.Heatmap(
        z=completeness_matrix,
        x=years,
        y=available_fields,
        colorscale='RdYlGn',
        zmin=0,
        zmax=100,
        text=np.round(completeness_matrix, 1),
        texttemplate='%{text}%',
        textfont={"size": 9},
        colorbar=dict(title="Complete %"),
        hovertemplate='<b>%{y}</b><br>Year: %{x}<br>Completeness: %{z:.1f}%<extra></extra>'
    ))
    
    fig.update_layout(
        title={
            'text': 'Completeness Matrix (Field × Time)<br><sub>KPI: Completeness Score - Structural Gap Identification</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Year",
        yaxis_title="Field",
        height=600,
        plot_bgcolor='white'
    )
    
    return fig


def create_rule_violation_frequency_bar(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Rule Violation Frequency Bar
    KPI: Consistency Error Rate
    Purpose: Exposes logic failures, not aesthetics
    """
    
    violations = []
    
    # Rule 1: Sales should not be negative
    if 'sales_eur' in df.columns:
        negative_sales = (df['sales_eur'] < 0).sum()
        violations.append({'rule': 'Negative Sales', 'count': negative_sales})
    
    # Rule 2: Units should not be negative
    if 'units_sold' in df.columns:
        negative_units = (df['units_sold'] < 0).sum()
        violations.append({'rule': 'Negative Units', 'count': negative_units})
    
    # Rule 3: Price should not be zero or negative
    if 'price' in df.columns:
        invalid_price = (df['price'] <= 0).sum()
        violations.append({'rule': 'Invalid Price', 'count': invalid_price})
    
    # Rule 4: Discount should be between 0-100
    if 'discount_percent' in df.columns:
        invalid_discount = ((df['discount_percent'] < 0) | (df['discount_percent'] > 100)).sum()
        violations.append({'rule': 'Invalid Discount', 'count': invalid_discount})
    
    # Rule 5: Sales ≈ Units × Price
    if all(col in df.columns for col in ['sales_eur', 'units_sold', 'price']):
        df_temp = df.dropna(subset=['sales_eur', 'units_sold', 'price'])
        expected_sales = df_temp['units_sold'] * df_temp['price']
        tolerance = 0.10  # 10% tolerance
        calculation_errors = ((abs(df_temp['sales_eur'] - expected_sales) / expected_sales) > tolerance).sum()
        violations.append({'rule': 'Sales Calculation Mismatch', 'count': calculation_errors})
    
    # Rule 6: Missing critical fields
    critical_fields = ['sales_eur', 'product_category', 'country']
    for field in critical_fields:
        if field in df.columns:
            missing = df[field].isnull().sum()
            violations.append({'rule': f'Missing {field}', 'count': missing})
    
    violations_df = pd.DataFrame(violations)
    violations_df = violations_df[violations_df['count'] > 0].sort_values('count', ascending=True)
    
    if len(violations_df) == 0:
        fig = go.Figure()
        fig.add_annotation(text="✓ No validation rule violations detected!", 
                          showarrow=False, font=dict(size=20, color='green'))
        return fig
    
    # Create color scale based on severity
    colors = ['#10b981' if c < len(df)*0.01 else '#fbbf24' if c < len(df)*0.05 else '#ef4444' 
              for c in violations_df['count']]
    
    fig = go.Figure(data=[go.Bar(
        y=violations_df['rule'],
        x=violations_df['count'],
        orientation='h',
        marker_color=colors,
        text=violations_df['count'],
        textposition='auto',
        hovertemplate='<b>%{y}</b><br>Violations: %{x}<br>Rate: %{customdata:.2f}%<extra></extra>',
        customdata=(violations_df['count'] / len(df) * 100)
    )])
    
    fig.update_layout(
        title={
            'text': 'Rule Violation Frequency Bar<br><sub>KPI: Consistency Error Rate - Logic Failure Detection</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis_title="Number of Violations",
        yaxis_title="Validation Rule",
        height=500,
        plot_bgcolor='white'
    )
    
    return fig


def create_outlier_contamination_timeline(df: pd.DataFrame, metric: str = 'sales_eur') -> go.Figure:
    """
    Chart: Outlier Contamination Timeline
    KPI: Outlier Contamination Rate
    Purpose: Shows when data integrity breaks
    """
    
    if 'year' not in df.columns or metric not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Year and metric data required", showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate outliers by year using IQR method
    outlier_data = []
    
    for year in sorted(df['year'].unique()):
        year_df = df[df['year'] == year]
        
        Q1 = year_df[metric].quantile(0.25)
        Q3 = year_df[metric].quantile(0.75)
        IQR = Q3 - Q1
        
        outliers = ((year_df[metric] < (Q1 - 1.5 * IQR)) | (year_df[metric] > (Q3 + 1.5 * IQR))).sum()
        outlier_rate = (outliers / len(year_df) * 100) if len(year_df) > 0 else 0
        
        outlier_data.append({
            'year': year,
            'outlier_count': outliers,
            'outlier_rate': outlier_rate,
            'total_records': len(year_df)
        })
    
    outlier_df = pd.DataFrame(outlier_data)
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Outlier rate line
    fig.add_trace(
        go.Scatter(
            x=outlier_df['year'],
            y=outlier_df['outlier_rate'],
            mode='lines+markers',
            name='Outlier Rate (%)',
            line=dict(color='#ef4444', width=3),
            marker=dict(size=10),
            hovertemplate='<b>Year %{x}</b><br>Outlier Rate: %{y:.2f}%<extra></extra>'
        ),
        secondary_y=False
    )
    
    # Total records bars
    fig.add_trace(
        go.Bar(
            x=outlier_df['year'],
            y=outlier_df['total_records'],
            name='Total Records',
            marker_color='#667eea',
            opacity=0.3,
            hovertemplate='<b>Year %{x}</b><br>Records: %{y}<extra></extra>'
        ),
        secondary_y=True
    )
    
    # Add threshold line
    threshold = 5.0  # 5% outlier threshold
    fig.add_hline(y=threshold, line_dash="dash", line_color="orange", secondary_y=False,
                  annotation_text=f"Threshold: {threshold}%", annotation_position="right")
    
    fig.update_xaxes(title_text="Year")
    fig.update_yaxes(title_text="<b>Outlier Rate (%)</b>", secondary_y=False)
    fig.update_yaxes(title_text="<b>Total Records</b>", secondary_y=True)
    
    fig.update_layout(
        title={
            'text': f'Outlier Contamination Timeline: {metric.replace("_", " ").title()}<br><sub>KPI: Outlier Contamination Rate - Data Integrity Monitoring</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        height=550,
        plot_bgcolor='white',
        hovermode='x unified'
    )
    
    return fig


def create_data_freshness_decay_chart(df: pd.DataFrame) -> go.Figure:
    """
    Chart: Latency & Refresh Decay Chart
    KPI: Data Freshness Index
    Purpose: Proves whether insights are still valid
    """
    
    if 'year' not in df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Year data required for freshness analysis", 
                          showarrow=False, font=dict(size=20))
        return fig
    
    # Calculate record counts by year
    records_by_year = df.groupby('year').size().sort_index()
    
    # Calculate freshness score (inverse exponential decay from most recent year)
    current_year = records_by_year.index.max()
    years_numeric = records_by_year.index.to_numpy()
    years_ago = current_year - years_numeric
    
    # Freshness score: exponential decay with half-life of 2 years
    freshness_values = 100 * np.exp(-0.35 * years_ago)  # 0.35 ≈ ln(2)/2
    freshness_score = pd.Series(freshness_values, index=records_by_year.index)
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Freshness score line
    fig.add_trace(
        go.Scatter(
            x=records_by_year.index,
            y=freshness_score.values,
            mode='lines+markers',
            name='Freshness Score',
            line=dict(color='#10b981', width=3),
            marker=dict(size=10),
            fill='tozeroy',
            fillcolor='rgba(16, 185, 129, 0.2)',
            hovertemplate='<b>Year %{x}</b><br>Freshness: %{y:.1f}%<extra></extra>'
        ),
        secondary_y=False
    )
    
    # Record count bars
    fig.add_trace(
        go.Bar(
            x=records_by_year.index,
            y=records_by_year.values,
            name='Record Count',
            marker_color='#667eea',
            opacity=0.4,
            hovertemplate='<b>Year %{x}</b><br>Records: %{y}<extra></extra>'
        ),
        secondary_y=True
    )
    
    # Add freshness threshold
    fig.add_hline(
        y=70,
        line_dash="dash",
        line_color="orange",
        secondary_y=False,
        annotation_text="Freshness Threshold: 70%",
        annotation_position="right",
        annotation_font=dict(color="#ea580c")
    )
    
    fig.update_xaxes(
        title_text="<b>Year</b>",
        tickfont=dict(color="#4b5563"),
        title_font=dict(color="#111827"),
        gridcolor="#e5e7eb"
    )
    fig.update_yaxes(
        title_text="<b>Freshness Score (%)</b>",
        secondary_y=False,
        range=[0, 105],
        tickfont=dict(color="#4b5563"),
        title_font=dict(color="#111827"),
        gridcolor="#e5e7eb"
    )
    fig.update_yaxes(
        title_text="<b>Record Count</b>",
        secondary_y=True,
        tickfont=dict(color="#4b5563"),
        title_font=dict(color="#111827")
    )
    
    # Calculate overall freshness (weighted by record count)
    counts_array = records_by_year.to_numpy()
    freshness_array = freshness_score.to_numpy()
    total_records = counts_array.sum()
    weighted_freshness = (freshness_array * counts_array).sum()
    overall_freshness = weighted_freshness / total_records if total_records > 0 else 0
    
    fig.update_layout(
        title={
            'text': f'Data Freshness & Recency Analysis<br><sub>KPI: Data Freshness Index ({overall_freshness:.1f}%) - Insight Validity Assessment</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        height=550,
        plot_bgcolor='white',
        paper_bgcolor='white',
        hovermode='x unified',
        font=dict(color='#111827', family='Segoe UI'),
        legend=dict(bgcolor='rgba(255,255,255,0.9)', bordercolor='#e5e7eb', borderwidth=1)
    )
    
    return fig
