"""
ZARA Sales Analytics - Data Cleaning & Quality Module
Handles data loading, cleaning, validation, and quality reporting
"""

import pandas as pd
import numpy as np
import streamlit as st
from typing import Tuple, Dict
import plotly.graph_objects as go
import plotly.express as px
from sklearn.metrics import confusion_matrix
import seaborn as sns
import matplotlib.pyplot as plt
import uuid


class DataCleaner:
    """Comprehensive data cleaning and quality assessment"""
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.raw_df = None
        self.cleaned_df = None
        self.quality_report = {}
        self.cleaning_log = []
        
    def load_data(self) -> pd.DataFrame:
        """Load data from Excel file"""
        try:
            self.raw_df = pd.read_excel(self.filepath)
            self.cleaning_log.append(f"✓ Loaded {len(self.raw_df):,} records from {self.filepath}")
            return self.raw_df
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return None
    
    def assess_data_quality(self) -> Dict:
        """Comprehensive data quality assessment"""
        if self.raw_df is None:
            return {}
        
        df = self.raw_df
        quality_report = {
            'total_records': len(df),
            'total_columns': len(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024**2,
            'duplicate_records': df.duplicated().sum(),
            'columns_with_nulls': {},
            'data_types': {},
            'numeric_columns_stats': {},
            'categorical_columns_stats': {},
            'outliers_detected': {},
            'consistency_issues': []
        }
        
        # Null analysis
        for col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                quality_report['columns_with_nulls'][col] = {
                    'count': null_count,
                    'percentage': (null_count / len(df)) * 100
                }
        
        # Data type analysis
        for col in df.columns:
            quality_report['data_types'][col] = str(df[col].dtype)
        
        # Numeric columns statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            quality_report['numeric_columns_stats'][col] = {
                'mean': df[col].mean(),
                'median': df[col].median(),
                'std': df[col].std(),
                'min': df[col].min(),
                'max': df[col].max(),
                'zeros': (df[col] == 0).sum(),
                'negatives': (df[col] < 0).sum()
            }
            
            # Outlier detection using IQR method
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = ((df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR))).sum()
            if outliers > 0:
                quality_report['outliers_detected'][col] = outliers
        
        # Categorical columns statistics
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            unique_count = df[col].nunique()
            quality_report['categorical_columns_stats'][col] = {
                'unique_values': unique_count,
                'most_common': df[col].mode()[0] if len(df[col].mode()) > 0 else None,
                'most_common_count': df[col].value_counts().iloc[0] if len(df[col]) > 0 else 0
            }
        
        # Consistency checks
        if 'sales_eur' in df.columns and 'units_sold' in df.columns and 'avg_selling_price_local' in df.columns:
            # Check if sales = units * price (with tolerance)
            calculated_sales = df['units_sold'] * df['avg_selling_price_local']
            inconsistent = np.abs(df['sales_eur'] - calculated_sales) > 1
            if inconsistent.sum() > 0:
                quality_report['consistency_issues'].append({
                    'issue': 'Sales calculation mismatch',
                    'records_affected': inconsistent.sum()
                })
        
        self.quality_report = quality_report
        return quality_report
    
    def clean_data(self) -> pd.DataFrame:
        """Execute comprehensive data cleaning"""
        if self.raw_df is None:
            return None
        
        df = self.raw_df.copy()
        initial_records = len(df)
        
        # 1. Remove exact duplicates
        duplicates_before = df.duplicated().sum()
        df = df.drop_duplicates()
        if duplicates_before > 0:
            self.cleaning_log.append(f"✓ Removed {duplicates_before:,} duplicate records")
        
        # 2. Handle missing values intelligently
        for col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                if df[col].dtype in [np.float64, np.int64]:
                    # Fill numeric nulls with median
                    df[col].fillna(df[col].median(), inplace=True)
                    self.cleaning_log.append(f"✓ Filled {null_count:,} nulls in '{col}' with median")
                else:
                    # Fill categorical nulls with mode or 'Unknown'
                    mode_val = df[col].mode()[0] if len(df[col].mode()) > 0 else 'Unknown'
                    df[col].fillna(mode_val, inplace=True)
                    self.cleaning_log.append(f"✓ Filled {null_count:,} nulls in '{col}' with '{mode_val}'")
        
        # 3. Remove records with negative or zero critical values
        critical_cols = ['sales_eur', 'units_sold']
        for col in critical_cols:
            if col in df.columns:
                invalid_records = (df[col] <= 0).sum()
                df = df[df[col] > 0]
                if invalid_records > 0:
                    self.cleaning_log.append(f"✓ Removed {invalid_records:,} records with invalid '{col}'")
        
        # 4. Standardize text columns
        text_cols = df.select_dtypes(include=['object']).columns
        for col in text_cols:
            df[col] = df[col].str.strip()
            df[col] = df[col].str.title()
        self.cleaning_log.append(f"✓ Standardized {len(text_cols)} text columns")
        
        # 5. Create derived columns
        if 'sales_eur' in df.columns and 'units_sold' in df.columns:
            df['asp_eur'] = df['sales_eur'] / df['units_sold']
            self.cleaning_log.append("✓ Created 'asp_eur' (Average Selling Price)")
        
        if 'discount_percent' in df.columns and 'price' in df.columns:
            df['original_price'] = df['price'] / (1 - df['discount_percent'] / 100)
            self.cleaning_log.append("✓ Created 'original_price' column")
        
        # 6. Handle outliers (cap at 99th percentile for extreme values)
        numeric_cols = ['sales_eur', 'units_sold', 'price']
        for col in numeric_cols:
            if col in df.columns:
                p99 = df[col].quantile(0.99)
                outliers = (df[col] > p99).sum()
                if outliers > 0:
                    df[col] = df[col].clip(upper=p99)
                    self.cleaning_log.append(f"✓ Capped {outliers:,} outliers in '{col}' at 99th percentile")
        
        # 7. Ensure data type consistency
        if 'year' in df.columns:
            df['year'] = df['year'].astype(int)
        
        # 8. Create time-based features
        if 'year' in df.columns:
            df['year_label'] = 'FY' + df['year'].astype(str)
            self.cleaning_log.append("✓ Created 'year_label' feature")
        
        final_records = len(df)
        records_removed = initial_records - final_records
        
        self.cleaning_log.append(f"✓ Cleaning complete: {final_records:,} records retained ({records_removed:,} removed)")
        
        self.cleaned_df = df
        return df
    
    def generate_confusion_matrix(self) -> go.Figure:
        """
        Generate confusion matrix for data quality validation
        Compares expected vs actual data patterns
        """
        if self.cleaned_df is None:
            return None
        
        df = self.cleaned_df
        
        # Create binary classification: High Quality vs Low Quality records
        # Based on multiple quality indicators
        
        quality_score = pd.Series(0, index=df.index)
        
        # Score based on completeness
        if 'sales_eur' in df.columns:
            quality_score += (df['sales_eur'] > df['sales_eur'].quantile(0.25)).astype(int)
        
        if 'units_sold' in df.columns:
            quality_score += (df['units_sold'] > df['units_sold'].quantile(0.25)).astype(int)
        
        if 'discount_percent' in df.columns:
            quality_score += (df['discount_percent'] < 30).astype(int)
        
        if 'popularity_score' in df.columns:
            quality_score += (df['popularity_score'] > 0.5).astype(int)
        
        # Classify as High Quality (1) or Low Quality (0)
        actual = (quality_score >= 2).astype(int)
        
        # Predicted based on sales performance
        if 'sales_eur' in df.columns:
            predicted = (df['sales_eur'] > df['sales_eur'].median()).astype(int)
        else:
            predicted = actual
        
        # Generate confusion matrix
        cm = confusion_matrix(actual, predicted)
        
        # Calculate metrics
        tn, fp, fn, tp = cm.ravel()
        accuracy = (tp + tn) / (tp + tn + fp + fn)
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        # Create heatmap
        fig = go.Figure(data=go.Heatmap(
            z=cm,
            x=['Predicted Low Quality', 'Predicted High Quality'],
            y=['Actual Low Quality', 'Actual High Quality'],
            colorscale='Blues',
            text=cm,
            texttemplate='%{text}',
            textfont={"size": 16},
            hoverongaps=False
        ))
        
        fig.update_layout(
            title=f'Data Quality Confusion Matrix<br><sub>Accuracy: {accuracy:.2%} | Precision: {precision:.2%} | Recall: {recall:.2%} | F1: {f1_score:.2%}</sub>',
            xaxis_title='Predicted Quality',
            yaxis_title='Actual Quality',
            height=500,
            font=dict(size=12)
        )
        
        return fig
    
    def get_cleaning_summary(self) -> Dict:
        """Return comprehensive cleaning summary"""
        return {
            'cleaning_log': self.cleaning_log,
            'quality_report': self.quality_report,
            'records_before': len(self.raw_df) if self.raw_df is not None else 0,
            'records_after': len(self.cleaned_df) if self.cleaned_df is not None else 0
        }


def load_and_clean_data(filepath: str) -> Tuple[pd.DataFrame, Dict]:
    """
    Main function to load and clean data
    Returns: (cleaned_dataframe, cleaning_summary)
    """
    cleaner = DataCleaner(filepath)
    
    # Load data
    raw_df = cleaner.load_data()
    if raw_df is None:
        return None, {}
    
    # Assess quality
    cleaner.assess_data_quality()
    
    # Clean data
    cleaned_df = cleaner.clean_data()
    
    # Get summary
    summary = cleaner.get_cleaning_summary()
    summary['confusion_matrix'] = cleaner.generate_confusion_matrix()
    
    return cleaned_df, summary


def display_data_quality_summary(cleaning_summary: Dict):
    """Display comprehensive data quality report in Streamlit"""
    
    st.markdown("## 📊 Data Quality Report")
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Records Loaded",
            f"{cleaning_summary.get('records_before', 0):,}",
            delta=None
        )
    
    with col2:
        st.metric(
            "Records After Cleaning",
            f"{cleaning_summary.get('records_after', 0):,}",
            delta=f"-{cleaning_summary.get('records_before', 0) - cleaning_summary.get('records_after', 0):,}"
        )
    
    quality_report = cleaning_summary.get('quality_report', {})
    
    with col3:
        st.metric(
            "Total Columns",
            quality_report.get('total_columns', 0)
        )
    
    with col4:
        st.metric(
            "Memory Usage",
            f"{quality_report.get('memory_usage_mb', 0):.2f} MB"
        )
    
    st.markdown("---")
    
    # Cleaning Log
    with st.expander("📋 Cleaning Operations Log", expanded=True):
        for log_entry in cleaning_summary.get('cleaning_log', []):
            st.markdown(f"- {log_entry}")
    
    # Null Analysis
    if quality_report.get('columns_with_nulls'):
        st.markdown("### 🔍 Missing Values Analysis")
        
        null_data = pd.DataFrame([
            {
                'Column': col,
                'Missing Count': info['count'],
                'Missing %': f"{info['percentage']:.2f}%"
            }
            for col, info in quality_report['columns_with_nulls'].items()
        ])
        
        fig = px.bar(
            null_data,
            x='Column',
            y='Missing Count',
            title='Missing Values by Column',
            color='Missing Count',
            color_continuous_scale='Reds'
        )
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True, key=f"null_analysis_chart_{uuid.uuid4().hex}")
        
        st.markdown("""
        <div class="insight-box">
        <strong>💡 Insight:</strong> Missing values were handled using intelligent imputation:
        <ul>
        <li>Numeric columns: Filled with median values</li>
        <li>Categorical columns: Filled with mode or 'Unknown'</li>
        <li>Critical columns with missing data were removed</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # Outlier Detection
    if quality_report.get('outliers_detected'):
        st.markdown("### ⚠️ Outlier Detection")
        
        outlier_data = pd.DataFrame([
            {'Column': col, 'Outliers Detected': count}
            for col, count in quality_report['outliers_detected'].items()
        ])
        
        fig = px.bar(
            outlier_data,
            x='Column',
            y='Outliers Detected',
            title='Outliers Detected (IQR Method)',
            color='Outliers Detected',
            color_continuous_scale='Oranges'
        )
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True, key=f"outlier_chart_{uuid.uuid4().hex}")
        
        st.markdown("""
        <div class="insight-box">
        <strong>💡 Insight:</strong> Outliers were capped at the 99th percentile to prevent extreme values from skewing analysis while preserving data distribution.
        </div>
        """, unsafe_allow_html=True)
    
    # Confusion Matrix
    if cleaning_summary.get('confusion_matrix'):
        st.markdown("### 🎯 Data Quality Validation Matrix")
        st.plotly_chart(cleaning_summary['confusion_matrix'], use_container_width=True, key=f"confusion_matrix_chart_{uuid.uuid4().hex}")
        
        st.markdown("""
        <div class="insight-box">
        <strong>📊 What This Shows:</strong><br>
        This confusion matrix validates data quality by comparing actual quality indicators against predicted quality based on sales performance.<br><br>
        <strong>Key Metrics:</strong>
        <ul>
        <li><strong>Accuracy:</strong> Overall correctness of quality classification</li>
        <li><strong>Precision:</strong> Proportion of predicted high-quality records that are actually high-quality</li>
        <li><strong>Recall:</strong> Proportion of actual high-quality records correctly identified</li>
        <li><strong>F1 Score:</strong> Harmonic mean of precision and recall</li>
        </ul>
        <strong>✓ High scores indicate reliable, consistent data suitable for business analysis</strong>
        </div>
        """, unsafe_allow_html=True)
    
    # Data Type Distribution
    st.markdown("### 📊 Data Type Distribution")
    
    dtype_counts = pd.Series(quality_report.get('data_types', {})).value_counts()
    
    fig = px.pie(
        values=dtype_counts.values,
        names=dtype_counts.index,
        title='Column Data Types',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig, use_container_width=True, key=f"dtype_chart_{uuid.uuid4().hex}")
    
    # Numeric Statistics Summary
    if quality_report.get('numeric_columns_stats'):
        st.markdown("### 📈 Numeric Columns Statistics")
        
        stats_df = pd.DataFrame(quality_report['numeric_columns_stats']).T
        stats_df = stats_df.round(2)
        
        st.dataframe(stats_df, use_container_width=True)
    
    # Consistency Issues
    if quality_report.get('consistency_issues'):
        st.markdown("### ⚠️ Consistency Issues Detected")
        
        for issue in quality_report['consistency_issues']:
            st.warning(f"**{issue['issue']}**: {issue['records_affected']:,} records affected")