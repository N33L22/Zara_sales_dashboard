"""
ZARA Sales Analytics - Visualization Library
100+ professional visualizations with insights
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np


# ==================== EXECUTIVE OVERVIEW VISUALIZATIONS ====================

def create_performance_trend(df: pd.DataFrame, view_mode: str = 'Dual Axis') -> go.Figure:
    """
    Chart 1: Performance Trends - Sales & Units Over Time
    
    Purpose: Track overall business performance trends
    Key Metrics: Sales EUR, Units Sold, Growth Rate
    Insights: Identifies seasonality, growth patterns, and performance inflection points
    """
    
    if 'year' not in df.columns:
        return go.Figure()
    
    # Aggregate by year
    yearly_data = df.groupby('year').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum'
    }).reset_index()
    
    # Calculate growth rates
    yearly_data['sales_growth'] = yearly_data['sales_eur'].pct_change() * 100
    yearly_data['units_growth'] = yearly_data['units_sold'].pct_change() * 100
    
    if view_mode == 'Dual Axis':
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(
                x=yearly_data['year'],
                y=yearly_data['sales_eur'],
                name='Sales (EUR)',
                mode='lines+markers',
                line=dict(color='#667eea', width=3),
                marker=dict(size=10),
                hovertemplate='<b>Year %{x}</b><br>Sales: €%{y:,.0f}<extra></extra>'
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=yearly_data['year'],
                y=yearly_data['units_sold'],
                name='Units Sold',
                mode='lines+markers',
                line=dict(color='#f59e0b', width=3, dash='dash'),
                marker=dict(size=10),
                hovertemplate='<b>Year %{x}</b><br>Units: %{y:,.0f}<extra></extra>'
            ),
            secondary_y=True
        )
        
        fig.update_xaxes(title_text="Year")
        fig.update_yaxes(title_text="<b>Sales (EUR)</b>", secondary_y=False)
        fig.update_yaxes(title_text="<b>Units Sold</b>", secondary_y=True)
        
    else:  # Separate Metrics
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Sales Performance', 'Units Performance'),
            vertical_spacing=0.15
        )
        
        fig.add_trace(
            go.Scatter(
                x=yearly_data['year'],
                y=yearly_data['sales_eur'],
                name='Sales (EUR)',
                mode='lines+markers',
                line=dict(color='#667eea', width=3),
                marker=dict(size=10),
                fill='tozeroy',
                fillcolor='rgba(102, 126, 234, 0.1)'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=yearly_data['year'],
                y=yearly_data['units_sold'],
                name='Units Sold',
                mode='lines+markers',
                line=dict(color='#f59e0b', width=3),
                marker=dict(size=10),
                fill='tozeroy',
                fillcolor='rgba(245, 158, 11, 0.1)'
            ),
            row=2, col=1
        )
    
    fig.update_layout(
        title='Performance Trends: Sales & Units Over Time',
        height=500,
        hovermode='x unified',
        plot_bgcolor='white',
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig


def create_regional_contribution(df: pd.DataFrame, view_type: str = 'Stacked Area') -> go.Figure:
    """
    Chart 2: Regional Sales Contribution Over Time
    
    Purpose: Visualize regional performance and market share evolution
    Key Metrics: Regional sales, market share, growth contribution
    Insights: Identifies dominant regions, emerging markets, and portfolio balance
    """
    
    if 'region' not in df.columns or 'year' not in df.columns:
        return go.Figure()
    
    regional_yearly = df.groupby(['year', 'region'])['sales_eur'].sum().reset_index()
    
    regions = regional_yearly['region'].unique()
    colors = px.colors.qualitative.Set2
    
    if view_type == 'Stacked Area':
        fig = go.Figure()
        
        for i, region in enumerate(regions):
            region_data = regional_yearly[regional_yearly['region'] == region]
            fig.add_trace(go.Scatter(
                x=region_data['year'],
                y=region_data['sales_eur'],
                name=region,
                mode='lines',
                stackgroup='one',
                fillcolor=colors[i % len(colors)],
                line=dict(width=0.5, color=colors[i % len(colors)]),
                hovertemplate='<b>%{fullData.name}</b><br>Year: %{x}<br>Sales: €%{y:,.0f}<extra></extra>'
            ))
        
    elif view_type == 'Stacked Bar':
        fig = go.Figure()
        
        for i, region in enumerate(regions):
            region_data = regional_yearly[regional_yearly['region'] == region]
            fig.add_trace(go.Bar(
                x=region_data['year'],
                y=region_data['sales_eur'],
                name=region,
                marker_color=colors[i % len(colors)],
                hovertemplate='<b>%{fullData.name}</b><br>Sales: €%{y:,.0f}<extra></extra>'
            ))
        
        fig.update_layout(barmode='stack')
        
    else:  # 100% Stacked
        # Calculate percentages
        total_by_year = regional_yearly.groupby('year')['sales_eur'].sum().reset_index()
        total_by_year.columns = ['year', 'total']
        
        regional_yearly = regional_yearly.merge(total_by_year, on='year')
        regional_yearly['percentage'] = (regional_yearly['sales_eur'] / regional_yearly['total']) * 100
        
        fig = go.Figure()
        
        for i, region in enumerate(regions):
            region_data = regional_yearly[regional_yearly['region'] == region]
            fig.add_trace(go.Bar(
                x=region_data['year'],
                y=region_data['percentage'],
                name=region,
                marker_color=colors[i % len(colors)],
                hovertemplate='<b>%{fullData.name}</b><br>Share: %{y:.1f}%<extra></extra>'
            ))
        
        fig.update_layout(barmode='stack')
        fig.update_yaxes(title_text="Percentage (%)")
    
    fig.update_layout(
        title='Regional Sales Contribution Over Time',
        xaxis_title='Year',
        yaxis_title='Sales (EUR)' if view_type != '100% Stacked' else 'Percentage (%)',
        height=500,
        plot_bgcolor='white',
        hovermode='x unified'
    )
    
    return fig


def create_yoy_waterfall(df: pd.DataFrame, year_range: tuple, format_func) -> go.Figure:
    """
    Chart 3: Year-over-Year Waterfall Chart
    
    Purpose: Decompose YoY sales changes by region
    Key Metrics: Regional contribution to growth, net change
    Insights: Identifies growth drivers and drags, quantifies regional impact
    """
    
    if 'year' not in df.columns or 'region' not in df.columns:
        return None
    
    current_year = year_range[1]
    prev_year = current_year - 1
    
    current_data = df[df['year'] == current_year].groupby('region')['sales_eur'].sum()
    prev_data = df[df['year'] == prev_year].groupby('region')['sales_eur'].sum()
    
    changes = (current_data - prev_data).sort_values(ascending=False)
    
    # Prepare waterfall data
    x_labels = ['Previous Year'] + list(changes.index) + ['Current Year']
    y_values = [prev_data.sum()] + list(changes.values) + [current_data.sum()]
    
    # Create measure types
    measures = ['absolute'] + ['relative'] * len(changes) + ['total']
    
    # Colors
    colors = ['#667eea'] + ['#10b981' if v > 0 else '#ef4444' for v in changes.values] + ['#667eea']
    
    fig = go.Figure(go.Waterfall(
        x=x_labels,
        y=y_values,
        measure=measures,
        text=[format_func(v, '€') for v in y_values],
        textposition="outside",
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        decreasing={"marker": {"color": "#ef4444"}},
        increasing={"marker": {"color": "#10b981"}},
        totals={"marker": {"color": "#667eea"}},
        hovertemplate='<b>%{x}</b><br>Change: €%{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f'YoY Sales Change Decomposition: {prev_year} → {current_year}',
        xaxis_title='Region',
        yaxis_title='Sales Change (EUR)',
        height=500,
        plot_bgcolor='white',
        showlegend=False
    )
    
    return fig


def create_pareto_chart(df: pd.DataFrame, top_n: int = 20) -> go.Figure:
    """
    Chart 4: Pareto Analysis - Top Countries by Sales
    
    Purpose: Apply 80/20 rule to identify critical markets
    Key Metrics: Country sales, cumulative percentage
    Insights: Reveals market concentration and prioritization opportunities
    """
    
    if 'country' not in df.columns:
        return go.Figure()
    
    country_sales = df.groupby('country')['sales_eur'].sum().sort_values(ascending=False).head(top_n)
    
    cumulative_pct = (country_sales.cumsum() / country_sales.sum()) * 100
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Bar(
            x=country_sales.index,
            y=country_sales.values,
            name='Sales',
            marker_color='#667eea',
            hovertemplate='<b>%{x}</b><br>Sales: €%{y:,.0f}<extra></extra>'
        ),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(
            x=cumulative_pct.index,
            y=cumulative_pct.values,
            name='Cumulative %',
            mode='lines+markers',
            line=dict(color='#f59e0b', width=3),
            marker=dict(size=8),
            yaxis='y2',
            hovertemplate='<b>%{x}</b><br>Cumulative: %{y:.1f}%<extra></extra>'
        ),
        secondary_y=True
    )
    
    # Add 80% reference line
    fig.add_hline(y=80, line_dash="dash", line_color="red", secondary_y=True,
                  annotation_text="80% Target", annotation_position="right")
    
    fig.update_xaxes(title_text="Country", tickangle=-45)
    fig.update_yaxes(title_text="<b>Sales (EUR)</b>", secondary_y=False)
    fig.update_yaxes(title_text="<b>Cumulative %</b>", secondary_y=True, range=[0, 105])
    
    fig.update_layout(
        title=f'Pareto Analysis: Top {top_n} Countries by Sales',
        height=500,
        plot_bgcolor='white',
        hovermode='x unified'
    )
    
    return fig


def create_sales_distribution_histogram(df: pd.DataFrame) -> go.Figure:
    """
    Chart 5: Sales Distribution Analysis
    
    Purpose: Understand sales value distribution patterns
    Key Metrics: Sales frequency, distribution shape, outliers
    Insights: Reveals typical transaction sizes and anomalies
    """
    
    if 'sales_eur' not in df.columns:
        return go.Figure()
    
    fig = go.Figure()
    
    fig.add_trace(go.Histogram(
        x=df['sales_eur'],
        nbinsx=50,
        name='Sales Distribution',
        marker_color='#667eea',
        opacity=0.7,
        hovertemplate='Sales Range: €%{x}<br>Count: %{y}<extra></extra>'
    ))
    
    # Add mean and median lines
    mean_sales = df['sales_eur'].mean()
    median_sales = df['sales_eur'].median()
    
    fig.add_vline(x=mean_sales, line_dash="dash", line_color="red",
                  annotation_text=f"Mean: €{mean_sales:,.0f}", annotation_position="top")
    fig.add_vline(x=median_sales, line_dash="dash", line_color="green",
                  annotation_text=f"Median: €{median_sales:,.0f}", annotation_position="bottom")
    
    fig.update_layout(
        title='Sales Distribution Analysis',
        xaxis_title='Sales (EUR)',
        yaxis_title='Frequency',
        height=400,
        plot_bgcolor='white',
        showlegend=False
    )
    
    return fig


# ==================== GEOGRAPHIC INTELLIGENCE VISUALIZATIONS ====================

def create_world_map(df: pd.DataFrame, year: int) -> go.Figure:
    """
    Chart 6: Global Sales Heatmap
    
    Purpose: Visualize geographic sales distribution
    Key Metrics: Sales by country, geographic concentration
    Insights: Identifies strong markets, white spaces, expansion opportunities
    """
    
    if 'country' not in df.columns:
        return go.Figure()
    
    year_data = df[df['year'] == year] if 'year' in df.columns else df
    
    country_sales = year_data.groupby('country')['sales_eur'].sum().reset_index()
    
    fig = go.Figure(data=go.Choropleth(
        locations=country_sales['country'],
        z=country_sales['sales_eur'],
        locationmode='country names',
        colorscale='Blues',
        colorbar_title="Sales (EUR)",
        hovertemplate='<b>%{location}</b><br>Sales: €%{z:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f'Global Sales Heatmap - {year}',
        geo=dict(
            showframe=False,
            showcoastlines=True,
            projection_type='equirectangular'
        ),
        height=500
    )
    
    return fig


def create_heatmap(df: pd.DataFrame, top_n: int = 15) -> go.Figure:
    """
    Chart 7: Country × Category Sales Intensity Heatmap
    
    Purpose: Reveal category preferences by market
    Key Metrics: Sales intensity, category-market fit
    Insights: Guides localization and assortment strategies
    """
    
    if 'country' not in df.columns or 'product_category' not in df.columns:
        return go.Figure()
    
    # Get top countries
    top_countries = df.groupby('country')['sales_eur'].sum().nlargest(top_n).index
    
    # Create pivot table
    heatmap_data = df[df['country'].isin(top_countries)].pivot_table(
        index='country',
        columns='product_category',
        values='sales_eur',
        aggfunc='sum',
        fill_value=0
    )
    
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data.values,
        x=heatmap_data.columns,
        y=heatmap_data.index,
        colorscale='Viridis',
        hovertemplate='Country: %{y}<br>Category: %{x}<br>Sales: €%{z:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f'Country × Category Sales Intensity (Top {top_n} Markets)',
        xaxis_title='Product Category',
        yaxis_title='Country',
        height=600,
        plot_bgcolor='white'
    )
    
    return fig


def create_country_ranking(df: pd.DataFrame, metric: str, metric_label: str, top_n: int = 10) -> go.Figure:
    """
    Chart 8: Country Performance Ranking
    
    Purpose: Rank markets by selected performance metric
    Key Metrics: Customizable (sales, units, ASP, etc.)
    Insights: Identifies top performers and benchmarking opportunities
    """
    
    if 'country' not in df.columns or metric not in df.columns:
        return go.Figure()
    
    country_metric = df.groupby('country')[metric].sum().nlargest(top_n).sort_values()
    
    fig = go.Figure(go.Bar(
        x=country_metric.values,
        y=country_metric.index,
        orientation='h',
        marker=dict(
            color=country_metric.values,
            colorscale='Blues',
            showscale=True,
            colorbar=dict(title=metric_label)
        ),
        hovertemplate='<b>%{y}</b><br>' + metric_label + ': %{x:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f'Top {top_n} Countries by {metric_label}',
        xaxis_title=metric_label,
        yaxis_title='Country',
        height=500,
        plot_bgcolor='white',
        showlegend=False
    )
    
    return fig


def create_growth_quadrant(df: pd.DataFrame, current_year: int) -> go.Figure:
    """
    Chart 9: Growth-Share Quadrant (BCG Matrix Style)
    
    Purpose: Strategic portfolio analysis of markets
    Key Metrics: Market size (sales), growth rate, strategic positioning
    Insights: Categorizes markets into Stars, Cash Cows, Question Marks, Dogs
    """
    
    if 'country' not in df.columns or 'year' not in df.columns:
        return None
    
    prev_year = current_year - 1
    
    current_sales = df[df['year'] == current_year].groupby('country')['sales_eur'].sum()
    prev_sales = df[df['year'] == prev_year].groupby('country')['sales_eur'].sum()
    
    # Calculate growth rate
    growth_data = pd.DataFrame({
        'current_sales': current_sales,
        'prev_sales': prev_sales
    }).fillna(0)
    
    growth_data['growth_rate'] = ((growth_data['current_sales'] - growth_data['prev_sales']) / 
                                   growth_data['prev_sales'].replace(0, 1)) * 100
    
    # Calculate market share (relative to total)
    growth_data['market_share'] = (growth_data['current_sales'] / growth_data['current_sales'].sum()) * 100
    
    # Determine quadrants
    median_growth = growth_data['growth_rate'].median()
    median_share = growth_data['market_share'].median()
    
    def categorize(row):
        if row['growth_rate'] >= median_growth and row['market_share'] >= median_share:
            return 'Stars'
        elif row['growth_rate'] < median_growth and row['market_share'] >= median_share:
            return 'Cash Cows'
        elif row['growth_rate'] >= median_growth and row['market_share'] < median_share:
            return 'Question Marks'
        else:
            return 'Dogs'
    
    growth_data['quadrant'] = growth_data.apply(categorize, axis=1)
    
    color_map = {
        'Stars': '#10b981',
        'Cash Cows': '#3b82f6',
        'Question Marks': '#f59e0b',
        'Dogs': '#ef4444'
    }
    
    fig = go.Figure()
    
    for quadrant in growth_data['quadrant'].unique():
        quadrant_data = growth_data[growth_data['quadrant'] == quadrant]
        
        fig.add_trace(go.Scatter(
            x=quadrant_data['market_share'],
            y=quadrant_data['growth_rate'],
            mode='markers+text',
            name=quadrant,
            marker=dict(
                size=quadrant_data['current_sales'] / 1000000,  # Size by sales
                color=color_map[quadrant],
                opacity=0.6,
                line=dict(width=2, color='white')
            ),
            text=quadrant_data.index,
            textposition='top center',
            hovertemplate='<b>%{text}</b><br>Growth: %{y:.1f}%<br>Share: %{x:.2f}%<extra></extra>'
        ))
    
    # Add quadrant lines
    fig.add_hline(y=median_growth, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=median_share, line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title=f'Growth-Share Matrix: Strategic Market Portfolio ({current_year})',
        xaxis_title='Market Share (%)',
        yaxis_title='Growth Rate (%)',
        height=600,
        plot_bgcolor='white',
        hovermode='closest'
    )
    
    return fig


def create_regional_comparison_radar(df: pd.DataFrame) -> go.Figure:
    """
    Chart 10: Regional Performance Radar Chart
    
    Purpose: Multi-dimensional regional comparison
    Key Metrics: Sales, units, ASP, discount, popularity
    Insights: Holistic view of regional strengths and weaknesses
    """
    
    if 'region' not in df.columns:
        return go.Figure()
    
    # Aggregate metrics by region
    regional_metrics = df.groupby('region').agg({
        'sales_eur': 'sum',
        'units_sold': 'sum',
        'asp_eur': 'mean',
        'discount_percent': 'mean',
        'popularity_score': 'mean'
    })
    
    # Normalize to 0-100 scale
    for col in regional_metrics.columns:
        regional_metrics[col] = (regional_metrics[col] - regional_metrics[col].min()) / \
                                (regional_metrics[col].max() - regional_metrics[col].min()) * 100
    
    fig = go.Figure()
    
    categories = ['Sales', 'Units', 'ASP', 'Low Discount', 'Popularity']
    
    for region in regional_metrics.index:
        values = [
            regional_metrics.loc[region, 'sales_eur'],
            regional_metrics.loc[region, 'units_sold'],
            regional_metrics.loc[region, 'asp_eur'],
            100 - regional_metrics.loc[region, 'discount_percent'],  # Invert discount
            regional_metrics.loc[region, 'popularity_score']
        ]
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name=region
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )
        ),
        title='Regional Performance Comparison (Normalized)',
        height=500,
        showlegend=True
    )
    
    return fig

# ==================== CATEGORY & ASSORTMENT VISUALIZATIONS ====================

def create_treemap(df: pd.DataFrame, min_sales: float = 100) -> go.Figure:
    """
    Chart 11: Category → Product Sales Hierarchy Treemap
    
    Purpose: Visualize product portfolio hierarchy and contribution
    Key Metrics: Sales by category and product, portfolio composition
    Insights: Identifies hero products and category balance
    """
    
    if 'product_category' not in df.columns or 'product_name' not in df.columns:
        return go.Figure()
    
    # Aggregate data
    treemap_data = df.groupby(['product_category', 'product_name'])['sales_eur'].sum().reset_index()
    treemap_data = treemap_data[treemap_data['sales_eur'] >= min_sales]
    
    fig = go.Figure(go.Treemap(
        labels=treemap_data['product_name'],
        parents=treemap_data['product_category'],
        values=treemap_data['sales_eur'],
        textinfo="label+value+percent parent",
        marker=dict(
            colorscale='Blues',
            cmid=treemap_data['sales_eur'].median()
        ),
        hovertemplate='<b>%{label}</b><br>Sales: €%{value:,.0f}<br>%{percentParent}<extra></extra>'
    ))
    
    fig.update_layout(
        title='Product Portfolio Hierarchy: Category → Product Sales',
        height=600
    )
    
    return fig


def create_category_trends(df: pd.DataFrame, view_type: str = 'Line Chart', top_n: int = 5) -> go.Figure:
    """
    Chart 12: Category Performance Trends Over Time
    
    Purpose: Track category-level performance evolution
    Key Metrics: Category sales over time, trend direction
    Insights: Identifies growing/declining categories, seasonal patterns
    """
    
    if 'product_category' not in df.columns or 'year' not in df.columns:
        return go.Figure()
    
    # Get top categories
    top_categories = df.groupby('product_category')['sales_eur'].sum().nlargest(top_n).index
    
    category_yearly = df[df['product_category'].isin(top_categories)].groupby(
        ['year', 'product_category']
    )['sales_eur'].sum().reset_index()
    
    if view_type == 'Line Chart':
        fig = go.Figure()
        
        for category in top_categories:
            cat_data = category_yearly[category_yearly['product_category'] == category]
            fig.add_trace(go.Scatter(
                x=cat_data['year'],
                y=cat_data['sales_eur'],
                name=category,
                mode='lines+markers',
                line=dict(width=3),
                marker=dict(size=8),
                hovertemplate='<b>%{fullData.name}</b><br>Year: %{x}<br>Sales: €%{y:,.0f}<extra></extra>'
            ))
        
        fig.update_layout(
            title=f'Top {top_n} Category Performance Trends',
            xaxis_title='Year',
            yaxis_title='Sales (EUR)',
            height=500,
            plot_bgcolor='white',
            hovermode='x unified'
        )
    
    elif view_type == 'Area Chart':
        fig = go.Figure()
        
        for category in top_categories:
            cat_data = category_yearly[category_yearly['product_category'] == category]
            fig.add_trace(go.Scatter(
                x=cat_data['year'],
                y=cat_data['sales_eur'],
                name=category,
                mode='lines',
                stackgroup='one',
                hovertemplate='<b>%{fullData.name}</b><br>Sales: €%{y:,.0f}<extra></extra>'
            ))
        
        fig.update_layout(
            title=f'Top {top_n} Category Sales Evolution (Stacked)',
            xaxis_title='Year',
            yaxis_title='Sales (EUR)',
            height=500,
            plot_bgcolor='white'
        )
    
    else:  # Faceted View
        fig = make_subplots(
            rows=top_n, cols=1,
            subplot_titles=[f'{cat}' for cat in top_categories],
            vertical_spacing=0.05
        )
        
        for i, category in enumerate(top_categories, 1):
            cat_data = category_yearly[category_yearly['product_category'] == category]
            fig.add_trace(
                go.Scatter(
                    x=cat_data['year'],
                    y=cat_data['sales_eur'],
                    name=category,
                    mode='lines+markers',
                    line=dict(width=2),
                    showlegend=False
                ),
                row=i, col=1
            )
        
        fig.update_layout(
            title=f'Category Performance Trends (Faceted View)',
            height=200 * top_n,
            plot_bgcolor='white'
        )
    
    return fig


def create_category_mix(df: pd.DataFrame, view_type: str = 'Percentage') -> go.Figure:
    """
    Chart 13: Category Mix Evolution
    
    Purpose: Analyze portfolio composition changes over time
    Key Metrics: Category share, mix shift
    Insights: Reveals strategic shifts in product focus
    """
    
    if 'product_category' not in df.columns or 'year' not in df.columns:
        return go.Figure()
    
    category_yearly = df.groupby(['year', 'product_category'])['sales_eur'].sum().reset_index()
    
    if view_type == 'Percentage':
        # Calculate percentages
        total_by_year = category_yearly.groupby('year')['sales_eur'].sum().reset_index()
        total_by_year.columns = ['year', 'total']
        
        category_yearly = category_yearly.merge(total_by_year, on='year')
        category_yearly['percentage'] = (category_yearly['sales_eur'] / category_yearly['total']) * 100
        
        fig = go.Figure()
        
        for category in category_yearly['product_category'].unique():
            cat_data = category_yearly[category_yearly['product_category'] == category]
            fig.add_trace(go.Bar(
                x=cat_data['year'],
                y=cat_data['percentage'],
                name=category,
                hovertemplate='<b>%{fullData.name}</b><br>Share: %{y:.1f}%<extra></extra>'
            ))
        
        fig.update_layout(
            barmode='stack',
            title='Category Mix Evolution (% of Total Sales)',
            xaxis_title='Year',
            yaxis_title='Percentage (%)',
            height=500,
            plot_bgcolor='white'
        )
    
    elif view_type == 'Absolute Values':
        fig = go.Figure()
        
        for category in category_yearly['product_category'].unique():
            cat_data = category_yearly[category_yearly['product_category'] == category]
            fig.add_trace(go.Bar(
                x=cat_data['year'],
                y=cat_data['sales_eur'],
                name=category,
                hovertemplate='<b>%{fullData.name}</b><br>Sales: €%{y:,.0f}<extra></extra>'
            ))
        
        fig.update_layout(
            barmode='stack',
            title='Category Sales Evolution (Absolute)',
            xaxis_title='Year',
            yaxis_title='Sales (EUR)',
            height=500,
            plot_bgcolor='white'
        )
    
    else:  # Trend Lines
        fig = go.Figure()
        
        for category in category_yearly['product_category'].unique():
            cat_data = category_yearly[category_yearly['product_category'] == category]
            
            # Calculate percentage
            total_by_year = category_yearly.groupby('year')['sales_eur'].sum()
            cat_data = cat_data.copy()
            cat_data['percentage'] = (cat_data['sales_eur'] / cat_data['year'].map(total_by_year)) * 100
            
            fig.add_trace(go.Scatter(
                x=cat_data['year'],
                y=cat_data['percentage'],
                name=category,
                mode='lines+markers',
                line=dict(width=3),
                hovertemplate='<b>%{fullData.name}</b><br>Share: %{y:.1f}%<extra></extra>'
            ))
        
        fig.update_layout(
            title='Category Share Trends',
            xaxis_title='Year',
            yaxis_title='Share (%)',
            height=500,
            plot_bgcolor='white',
            hovermode='x unified'
        )
    
    return fig


def create_asp_by_category(df: pd.DataFrame) -> go.Figure:
    """
    Chart 14: Average Selling Price by Category
    
    Purpose: Compare pricing positioning across categories
    Key Metrics: ASP, price range, premium positioning
    Insights: Identifies premium vs value categories
    """
    
    if 'product_category' not in df.columns or 'asp_eur' not in df.columns:
        return go.Figure()
    
    category_asp = df.groupby('product_category').agg({
        'asp_eur': ['mean', 'min', 'max', 'std']
    }).reset_index()
    
    category_asp.columns = ['category', 'mean_asp', 'min_asp', 'max_asp', 'std_asp']
    category_asp = category_asp.sort_values('mean_asp', ascending=False)
    
    fig = go.Figure()
    
    # Add error bars showing range
    fig.add_trace(go.Bar(
        x=category_asp['category'],
        y=category_asp['mean_asp'],
        name='Average ASP',
        marker_color='#667eea',
        error_y=dict(
            type='data',
            symmetric=False,
            array=category_asp['max_asp'] - category_asp['mean_asp'],
            arrayminus=category_asp['mean_asp'] - category_asp['min_asp']
        ),
        hovertemplate='<b>%{x}</b><br>Avg ASP: €%{y:.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='Average Selling Price by Category (with Range)',
        xaxis_title='Category',
        yaxis_title='ASP (EUR)',
        height=500,
        plot_bgcolor='white',
        xaxis_tickangle=-45
    )
    
    return fig


def create_category_performance_matrix(df: pd.DataFrame) -> go.Figure:
    """
    Chart 15: Category Performance Matrix (Sales vs Growth)
    
    Purpose: Strategic category portfolio analysis
    Key Metrics: Sales volume, growth rate, strategic positioning
    Insights: Prioritizes categories for investment
    """
    
    if 'product_category' not in df.columns or 'year' not in df.columns:
        return go.Figure()
    
    # Calculate current and previous year sales
    years = sorted(df['year'].unique())
    if len(years) < 2:
        return go.Figure()
    
    current_year = years[-1]
    prev_year = years[-2]
    
    current_sales = df[df['year'] == current_year].groupby('product_category')['sales_eur'].sum()
    prev_sales = df[df['year'] == prev_year].groupby('product_category')['sales_eur'].sum()
    
    performance = pd.DataFrame({
        'current_sales': current_sales,
        'prev_sales': prev_sales
    }).fillna(0)
    
    performance['growth_rate'] = ((performance['current_sales'] - performance['prev_sales']) / 
                                   performance['prev_sales'].replace(0, 1)) * 100
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=performance['current_sales'],
        y=performance['growth_rate'],
        mode='markers+text',
        marker=dict(
            size=performance['current_sales'] / 1000000,
            color=performance['growth_rate'],
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title="Growth %"),
            line=dict(width=2, color='white')
        ),
        text=performance.index,
        textposition='top center',
        hovertemplate='<b>%{text}</b><br>Sales: €%{x:,.0f}<br>Growth: %{y:.1f}%<extra></extra>'
    ))
    
    # Add median lines
    fig.add_hline(y=performance['growth_rate'].median(), line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=performance['current_sales'].median(), line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title=f'Category Performance Matrix: Sales vs Growth ({current_year})',
        xaxis_title='Current Year Sales (EUR)',
        yaxis_title='Growth Rate (%)',
        height=600,
        plot_bgcolor='white'
    )
    
    return fig


# ==================== CHANNEL & OMNICHANNEL VISUALIZATIONS ====================

def create_channel_evolution(df: pd.DataFrame, viz_type: str = 'Stacked Area', 
                            show_percentage: bool = True) -> go.Figure:
    """
    Chart 16: Channel Mix Evolution Over Time
    
    Purpose: Track omnichannel transformation
    Key Metrics: Channel sales, online penetration, channel shift
    Insights: Measures digital transformation progress
    """
    
    if 'channel' not in df.columns or 'year' not in df.columns:
        return go.Figure()
    
    channel_yearly = df.groupby(['year', 'channel'])['sales_eur'].sum().reset_index()
    
    if show_percentage:
        total_by_year = channel_yearly.groupby('year')['sales_eur'].sum().reset_index()
        total_by_year.columns = ['year', 'total']
        channel_yearly = channel_yearly.merge(total_by_year, on='year')
        channel_yearly['value'] = (channel_yearly['sales_eur'] / channel_yearly['total']) * 100
        y_label = 'Percentage (%)'
    else:
        channel_yearly['value'] = channel_yearly['sales_eur']
        y_label = 'Sales (EUR)'
    
    if viz_type == 'Stacked Area':
        fig = go.Figure()
        
        for channel in channel_yearly['channel'].unique():
            chan_data = channel_yearly[channel_yearly['channel'] == channel]
            fig.add_trace(go.Scatter(
                x=chan_data['year'],
                y=chan_data['value'],
                name=channel,
                mode='lines',
                stackgroup='one',
                hovertemplate='<b>%{fullData.name}</b><br>%{y:.1f}' + ('%' if show_percentage else '') + '<extra></extra>'
            ))
    
    elif viz_type == 'Line Chart':
        fig = go.Figure()
        
        for channel in channel_yearly['channel'].unique():
            chan_data = channel_yearly[channel_yearly['channel'] == channel]
            fig.add_trace(go.Scatter(
                x=chan_data['year'],
                y=chan_data['value'],
                name=channel,
                mode='lines+markers',
                line=dict(width=3),
                marker=dict(size=10)
            ))
    
    else:  # Bar Chart
        fig = go.Figure()
        
        for channel in channel_yearly['channel'].unique():
            chan_data = channel_yearly[channel_yearly['channel'] == channel]
            fig.add_trace(go.Bar(
                x=chan_data['year'],
                y=chan_data['value'],
                name=channel
            ))
        
        fig.update_layout(barmode='stack')
    
    fig.update_layout(
        title='Channel Mix Evolution',
        xaxis_title='Year',
        yaxis_title=y_label,
        height=500,
        plot_bgcolor='white',
        hovermode='x unified'
    )
    
    return fig


def create_online_penetration(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """
    Chart 17: Online Penetration by Market
    
    Purpose: Compare digital maturity across markets
    Key Metrics: Online share by country, digital adoption
    Insights: Identifies digital leaders and laggards
    """
    
    if 'channel' not in df.columns or 'country' not in df.columns:
        return go.Figure()
    
    # Calculate online penetration by country
    country_channel = df.groupby(['country', 'channel'])['sales_eur'].sum().reset_index()
    country_total = country_channel.groupby('country')['sales_eur'].sum().reset_index()
    country_total.columns = ['country', 'total_sales']
    
    country_online = country_channel[country_channel['channel'] == 'Online'].copy()
    country_online = country_online.merge(country_total, on='country')
    country_online['online_penetration'] = (country_online['sales_eur'] / country_online['total_sales']) * 100
    
    # Get top countries by total sales
    top_countries = country_total.nlargest(top_n, 'total_sales')['country']
    country_online = country_online[country_online['country'].isin(top_countries)]
    country_online = country_online.sort_values('online_penetration', ascending=True)
    
    # Color based on penetration level
    colors = ['#ef4444' if x < 20 else '#f59e0b' if x < 40 else '#10b981' 
              for x in country_online['online_penetration']]
    
    fig = go.Figure(go.Bar(
        x=country_online['online_penetration'],
        y=country_online['country'],
        orientation='h',
        marker_color=colors,
        text=country_online['online_penetration'].round(1),
        texttemplate='%{text}%',
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Online Penetration: %{x:.1f}%<extra></extra>'
    ))
    
    # Add reference lines
    fig.add_vline(x=20, line_dash="dash", line_color="red", opacity=0.5,
                  annotation_text="Low (20%)", annotation_position="top")
    fig.add_vline(x=40, line_dash="dash", line_color="orange", opacity=0.5,
                  annotation_text="Medium (40%)", annotation_position="top")
    
    fig.update_layout(
        title=f'Online Penetration by Market (Top {top_n} Countries)',
        xaxis_title='Online Penetration (%)',
        yaxis_title='Country',
        height=500,
        plot_bgcolor='white',
        showlegend=False
    )
    
    return fig


def create_channel_category_performance(df: pd.DataFrame, view_type: str = 'Grouped') -> go.Figure:
    """
    Chart 18: Channel Performance by Category
    
    Purpose: Analyze category-channel affinity
    Key Metrics: Sales by channel and category
    Insights: Optimizes channel-category strategies
    """
    
    if 'channel' not in df.columns or 'product_category' not in df.columns:
        return go.Figure()
    
    channel_category = df.groupby(['channel', 'product_category'])['sales_eur'].sum().reset_index()
    
    if view_type == 'Grouped':
        fig = go.Figure()
        
        for channel in channel_category['channel'].unique():
            chan_data = channel_category[channel_category['channel'] == channel]
            fig.add_trace(go.Bar(
                x=chan_data['product_category'],
                y=chan_data['sales_eur'],
                name=channel,
                hovertemplate='<b>%{fullData.name}</b><br>%{x}<br>Sales: €%{y:,.0f}<extra></extra>'
            ))
        
        fig.update_layout(
            barmode='group',
            title='Channel Performance by Category',
            xaxis_title='Category',
            yaxis_title='Sales (EUR)',
            height=500,
            plot_bgcolor='white',
            xaxis_tickangle=-45
        )
    
    elif view_type == 'Stacked':
        fig = go.Figure()
        
        for channel in channel_category['channel'].unique():
            chan_data = channel_category[channel_category['channel'] == channel]
            fig.add_trace(go.Bar(
                x=chan_data['product_category'],
                y=chan_data['sales_eur'],
                name=channel
            ))
        
        fig.update_layout(
            barmode='stack',
            title='Channel Performance by Category (Stacked)',
            xaxis_title='Category',
            yaxis_title='Sales (EUR)',
            height=500,
            plot_bgcolor='white',
            xaxis_tickangle=-45
        )
    
    else:  # Heatmap
        pivot_data = channel_category.pivot(
            index='channel',
            columns='product_category',
            values='sales_eur'
        ).fillna(0)
        
        fig = go.Figure(data=go.Heatmap(
            z=pivot_data.values,
            x=pivot_data.columns,
            y=pivot_data.index,
            colorscale='Blues',
            hovertemplate='Channel: %{y}<br>Category: %{x}<br>Sales: €%{z:,.0f}<extra></extra>'
        ))
        
        fig.update_layout(
            title='Channel × Category Performance Heatmap',
            xaxis_title='Category',
            yaxis_title='Channel',
            height=400,
            xaxis_tickangle=-45
        )
    
    return fig


def create_omnichannel_diagnostic(df: pd.DataFrame, year_range: tuple) -> go.Figure:
    """
    Chart 19: Omnichannel Diagnostic Dashboard
    
    Purpose: Comprehensive omnichannel health check
    Key Metrics: Online growth, store performance, channel balance
    Insights: Strategic omnichannel recommendations
    """
    
    if 'channel' not in df.columns or 'year' not in df.columns:
        return None
    
    current_year = year_range[1]
    prev_year = current_year - 1
    
    # Calculate metrics
    current_data = df[df['year'] == current_year].groupby('channel')['sales_eur'].sum()
    prev_data = df[df['year'] == prev_year].groupby('channel')['sales_eur'].sum()
    
    growth = ((current_data - prev_data) / prev_data * 100).fillna(0)
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Channel Sales Comparison',
            'YoY Growth by Channel',
            'Channel Share Evolution',
            'Channel Contribution to Growth'
        ),
        specs=[
            [{"type": "bar"}, {"type": "bar"}],
            [{"type": "pie"}, {"type": "waterfall"}]
        ]
    )
    
    # Chart 1: Sales comparison
    fig.add_trace(
        go.Bar(x=current_data.index, y=current_data.values, name='Current Year',
               marker_color='#667eea'),
        row=1, col=1
    )
    fig.add_trace(
        go.Bar(x=prev_data.index, y=prev_data.values, name='Previous Year',
               marker_color='#f59e0b'),
        row=1, col=1
    )
    
    # Chart 2: Growth rates
    colors = ['#10b981' if x > 0 else '#ef4444' for x in growth.values]
    fig.add_trace(
        go.Bar(x=growth.index, y=growth.values, marker_color=colors, showlegend=False),
        row=1, col=2
    )
    
    # Chart 3: Current share
    fig.add_trace(
        go.Pie(labels=current_data.index, values=current_data.values, showlegend=False),
        row=2, col=1
    )
    
    # Chart 4: Contribution waterfall
    changes = current_data - prev_data
    fig.add_trace(
        go.Waterfall(
            x=['Previous'] + list(changes.index) + ['Current'],
            y=[prev_data.sum()] + list(changes.values) + [current_data.sum()],
            measure=['absolute'] + ['relative'] * len(changes) + ['total'],
            showlegend=False
        ),
        row=2, col=2
    )
    
    fig.update_layout(
        title=f'Omnichannel Diagnostic Dashboard ({prev_year} vs {current_year})',
        height=800,
        showlegend=True
    )
    
    return fig


def create_channel_customer_journey(df: pd.DataFrame) -> go.Figure:
    """
    Chart 20: Channel Customer Journey Funnel
    
    Purpose: Visualize customer journey across channels
    Key Metrics: Traffic, conversion, average order value
    Insights: Optimizes channel experience
    """
    
    if 'channel' not in df.columns:
        return go.Figure()
    
    # Simulate funnel metrics (in real scenario, would come from data)
    channel_metrics = df.groupby('channel').agg({
        'units_sold': 'sum',
        'sales_eur': 'sum'
    })
    
    channel_metrics['aov'] = channel_metrics['sales_eur'] / channel_metrics['units_sold']
    
    fig = go.Figure()
    
    for channel in channel_metrics.index:
        fig.add_trace(go.Funnel(
            name=channel,
            y=['Visits', 'Add to Cart', 'Checkout', 'Purchase'],
            x=[100, 60, 40, channel_metrics.loc[channel, 'units_sold'] / 1000],  # Normalized
            textinfo="value+percent initial"
        ))
    
    fig.update_layout(
        title='Channel Customer Journey Comparison',
        height=500
    )
    
    return fig


# ==================== PRICING & VOLUME VISUALIZATIONS ====================

def create_price_volume_bubble(df: pd.DataFrame, dimension: str = 'product_category') -> go.Figure:
    """
    Chart 21: Price-Volume-Sales Relationship Bubble Chart
    
    Purpose: Analyze price-volume dynamics
    Key Metrics: ASP, units, total sales
    Insights: Identifies optimal price points and volume drivers
    """
    
    if dimension not in df.columns:
        return go.Figure()
    
    bubble_data = df.groupby(dimension).agg({
        'asp_eur': 'mean',
        'units_sold': 'sum',
        'sales_eur': 'sum'
    }).reset_index()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=bubble_data['asp_eur'],
        y=bubble_data['units_sold'],
        mode='markers+text',
        marker=dict(
            size=bubble_data['sales_eur'] / 1000000,  # Size by sales
            color=bubble_data['sales_eur'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Sales (EUR)"),
            line=dict(width=2, color='white')
        ),
        text=bubble_data[dimension],
        textposition='top center',
        hovertemplate='<b>%{text}</b><br>ASP: €%{x:.2f}<br>Units: %{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f'Price-Volume-Sales Relationship by {dimension.replace("_", " ").title()}',
        xaxis_title='Average Selling Price (EUR)',
        yaxis_title='Units Sold',
        height=600,
        plot_bgcolor='white'
    )
    
    return fig


def create_price_volume_decomposition(df: pd.DataFrame, level: str, view_type: str,
                                      top_n: int, year_range: tuple) -> go.Figure:
    """
    Chart 22: Price & Volume Effect Decomposition
    
    Purpose: Decompose sales changes into price and volume effects
    Key Metrics: Price effect, volume effect, mix effect
    Insights: Understands growth drivers (pricing vs volume)
    """
    
    if level not in df.columns or 'year' not in df.columns:
        return None
    
    current_year = year_range[1]
    prev_year = current_year - 1
    
    # Calculate metrics for both years
    current = df[df['year'] == current_year].groupby(level).agg({
        'sales_eur': 'sum',
        'units_sold': 'sum'
    })
    current['asp'] = current['sales_eur'] / current['units_sold']
    
    prev = df[df['year'] == prev_year].groupby(level).agg({
        'sales_eur': 'sum',
        'units_sold': 'sum'
    })
    prev['asp'] = prev['sales_eur'] / prev['units_sold']
    
    # Merge and calculate effects
    decomp = pd.DataFrame({
        'current_sales': current['sales_eur'],
        'prev_sales': prev['sales_eur'],
        'current_units': current['units_sold'],
        'prev_units': prev['units_sold'],
        'current_asp': current['asp'],
        'prev_asp': prev['asp']
    }).fillna(0)
    
    # Price effect: (current_asp - prev_asp) * prev_units
    decomp['price_effect'] = (decomp['current_asp'] - decomp['prev_asp']) * decomp['prev_units']
    
    # Volume effect: (current_units - prev_units) * prev_asp
    decomp['volume_effect'] = (decomp['current_units'] - decomp['prev_units']) * decomp['prev_asp']
    
    # Mix effect (residual)
    decomp['mix_effect'] = (decomp['current_sales'] - decomp['prev_sales']) - \
                           (decomp['price_effect'] + decomp['volume_effect'])
    
    # Get top items
    decomp = decomp.nlargest(top_n, 'current_sales')
    
    if view_type == 'Stacked':
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=decomp.index,
            y=decomp['price_effect'],
            name='Price Effect',
            marker_color='#667eea'
        ))
        
        fig.add_trace(go.Bar(
            x=decomp.index,
            y=decomp['volume_effect'],
            name='Volume Effect',
            marker_color='#10b981'
        ))
        
        fig.add_trace(go.Bar(
            x=decomp.index,
            y=decomp['mix_effect'],
            name='Mix Effect',
            marker_color='#f59e0b'
        ))
        
        fig.update_layout(barmode='stack')
    
    elif view_type == 'Grouped':
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=decomp.index,
            y=decomp['price_effect'],
            name='Price Effect',
            marker_color='#667eea'
        ))
        
        fig.add_trace(go.Bar(
            x=decomp.index,
            y=decomp['volume_effect'],
            name='Volume Effect',
            marker_color='#10b981'
        ))
        
        fig.update_layout(barmode='group')
    
    else:  # Separate
        fig = make_subplots(
            rows=3, cols=1,
            subplot_titles=('Price Effect', 'Volume Effect', 'Mix Effect'),
            vertical_spacing=0.1
        )
        
        fig.add_trace(
            go.Bar(x=decomp.index, y=decomp['price_effect'], marker_color='#667eea', showlegend=False),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(x=decomp.index, y=decomp['volume_effect'], marker_color='#10b981', showlegend=False),
            row=2, col=1
        )
        
        fig.add_trace(
            go.Bar(x=decomp.index, y=decomp['mix_effect'], marker_color='#f59e0b', showlegend=False),
            row=3, col=1
        )
        
        fig.update_layout(height=900)
    
    fig.update_layout(
        title=f'Price & Volume Decomposition by {level.replace("_", " ").title()} ({prev_year} → {current_year})',
        xaxis_title=level.replace('_', ' ').title(),
        yaxis_title='Effect (EUR)',
        height=500 if view_type != 'Separate' else 900,
        plot_bgcolor='white',
        xaxis_tickangle=-45
    )
    
    return fig


def create_promotional_pressure(df: pd.DataFrame, year_range: tuple) -> go.Figure:
    """
    Chart 23: Promotional Pressure Analysis
    
    Purpose: Analyze discount intensity and trends
    Key Metrics: Discount rate, promotional sales share
    Insights: Manages promotional strategy and margin protection
    """
    
    if 'discount_percent' not in df.columns or 'year' not in df.columns:
        return None
    
    # Create discount buckets
    df_copy = df.copy()
    df_copy['discount_bucket'] = pd.cut(
        df_copy['discount_percent'],
        bins=[0, 10, 20, 30, 100],
        labels=['0-10%', '10-20%', '20-30%', '>30%']
    )
    
    # Analyze by year
    promo_analysis = df_copy.groupby(['year', 'discount_bucket'])['sales_eur'].sum().reset_index()
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Promotional Sales Distribution', 'Average Discount Trend'),
        specs=[[{"type": "bar"}, {"type": "scatter"}]]
    )
    
    # Chart 1: Distribution by bucket
    for bucket in promo_analysis['discount_bucket'].unique():
        bucket_data = promo_analysis[promo_analysis['discount_bucket'] == bucket]
        fig.add_trace(
            go.Bar(x=bucket_data['year'], y=bucket_data['sales_eur'], name=str(bucket)),
            row=1, col=1
        )
    
    # Chart 2: Average discount trend
    avg_discount = df_copy.groupby('year')['discount_percent'].mean().reset_index()
    fig.add_trace(
        go.Scatter(
            x=avg_discount['year'],
            y=avg_discount['discount_percent'],
            mode='lines+markers',
            name='Avg Discount',
            line=dict(color='#ef4444', width=3),
            marker=dict(size=10),
            showlegend=False
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title='Promotional Pressure Analysis',
        height=500,
        barmode='stack'
    )
    
    fig.update_xaxes(title_text="Year", row=1, col=1)
    fig.update_xaxes(title_text="Year", row=1, col=2)
    fig.update_yaxes(title_text="Sales (EUR)", row=1, col=1)
    fig.update_yaxes(title_text="Avg Discount (%)", row=1, col=2)
    
    return fig


def create_price_elasticity_analysis(df: pd.DataFrame) -> go.Figure:
    """
    Chart 24: Price Elasticity Analysis
    
    Purpose: Understand price sensitivity
    Key Metrics: Price changes, volume response
    Insights: Optimizes pricing strategy
    """
    
    if 'asp_eur' not in df.columns or 'units_sold' not in df.columns:
        return go.Figure()
    
    # Group by price ranges
    df_copy = df.copy()
    df_copy['price_bucket'] = pd.qcut(df_copy['asp_eur'], q=10, duplicates='drop')
    
    elasticity = df_copy.groupby('price_bucket').agg({
        'asp_eur': 'mean',
        'units_sold': 'sum'
    }).reset_index()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=elasticity['asp_eur'],
        y=elasticity['units_sold'],
        mode='markers+lines',
        marker=dict(size=12, color='#667eea'),
        line=dict(width=2, color='#667eea'),
        hovertemplate='<b>Price: €%{x:.2f}</b><br>Units: %{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='Price Elasticity Curve',
        xaxis_title='Average Selling Price (EUR)',
        yaxis_title='Units Sold',
        height=500,
        plot_bgcolor='white'
    )
    
    return fig


def create_discount_effectiveness(df: pd.DataFrame) -> go.Figure:
    """
    Chart 25: Discount Effectiveness Analysis
    
    Purpose: Measure ROI of promotional activities
    Key Metrics: Discount level, incremental volume, margin impact
    Insights: Optimizes promotional calendar
    """
    
    if 'discount_percent' not in df.columns or 'units_sold' not in df.columns:
        return go.Figure()
    
    # Create discount buckets
    df_copy = df.copy()
    df_copy['discount_bucket'] = pd.cut(
        df_copy['discount_percent'],
        bins=[0, 5, 10, 15, 20, 25, 100],
        labels=['0-5%', '5-10%', '10-15%', '15-20%', '20-25%', '>25%']
    )
    
    effectiveness = df_copy.groupby('discount_bucket').agg({
        'units_sold': 'sum',
        'sales_eur': 'sum',
        'discount_percent': 'mean'
    }).reset_index()
    
    effectiveness['avg_transaction'] = effectiveness['sales_eur'] / effectiveness['units_sold']
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Bar(
            x=effectiveness['discount_bucket'].astype(str),
            y=effectiveness['units_sold'],
            name='Units Sold',
            marker_color='#667eea'
        ),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(
            x=effectiveness['discount_bucket'].astype(str),
            y=effectiveness['avg_transaction'],
            name='Avg Transaction Value',
            mode='lines+markers',
            line=dict(color='#f59e0b', width=3),
            marker=dict(size=10)
        ),
        secondary_y=True
    )
    
    fig.update_xaxes(title_text="Discount Range")
    fig.update_yaxes(title_text="<b>Units Sold</b>", secondary_y=False)
    fig.update_yaxes(title_text="<b>Avg Transaction (EUR)</b>", secondary_y=True)
    
    fig.update_layout(
        title='Discount Effectiveness: Volume vs Transaction Value',
        height=500,
        plot_bgcolor='white',
        hovermode='x unified'
    )
    
    return fig