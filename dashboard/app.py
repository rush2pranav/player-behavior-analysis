"""
Player Behavior Analytics Dashboard
====================================
Interactive Streamlit dashboard for exploring player telemetry data
and behavioral segments identified through K-Means clustering.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# =============================================================
# PAGE CONFIGURATION
# =============================================================
st.set_page_config(
    page_title="Player Behavior Analytics",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================
# LOADING THE DATA
# =============================================================
@st.cache_data
def load_data():
    """Load the clustered player telemetry data."""
    data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'player_telemetry_clustered.csv')
    df = pd.read_csv(data_path)
    
    # Map cluster numbers for descriptive names
    cluster_names = {
        0: 'Regular Players',
        1: 'Hardcore Gamers',
        2: 'Inactive / Churned',
        3: 'Casual Explorers',
        4: 'Whales (VIPs)'
    }
    df['segment'] = df['cluster'].map(cluster_names)
    return df

df = load_data()

# Color scheme for segments
SEGMENT_COLORS = {
    'Regular Players': '#2196F3',
    'Hardcore Gamers': '#F44336',
    'Inactive / Churned': '#9E9E9E',
    'Casual Explorers': '#4CAF50',
    'Whales (VIPs)': '#FF9800'
}

# =============================================================
# SIDEBAR — FILTERS
# =============================================================
st.sidebar.title("Filters")

# Segment filter section
all_segments = df['segment'].unique().tolist()
selected_segments = st.sidebar.multiselect(
    "Player Segments",
    options=all_segments,
    default=all_segments
)

# Platform filter section
all_platforms = df['platform'].unique().tolist()
selected_platforms = st.sidebar.multiselect(
    "Platforms",
    options=all_platforms,
    default=all_platforms
)

# Country filter (top 10 + Other)
top_countries = df['country'].value_counts().head(10).index.tolist()
selected_countries = st.sidebar.multiselect(
    "Countries (Top 10)",
    options=top_countries,
    default=top_countries
)

# Level range filter section
min_level, max_level = int(df['player_level'].min()), int(df['player_level'].max())
level_range = st.sidebar.slider(
    "Player Level Range",
    min_value=min_level,
    max_value=max_level,
    value=(min_level, max_level)
)

# Applying the filters
mask = (
    (df['segment'].isin(selected_segments)) &
    (df['platform'].isin(selected_platforms)) &
    (df['country'].isin(selected_countries)) &
    (df['player_level'] >= level_range[0]) &
    (df['player_level'] <= level_range[1])
)
df_filtered = df[mask].copy()

st.sidebar.markdown("---")
st.sidebar.metric("Players Shown", f"{len(df_filtered):,}", f"of {len(df):,} total")

# =============================================================
# MAIN DASHBOARD SECTION
# =============================================================
st.title("🎮 Player Behavior Analytics Dashboard")
st.markdown("Interactive exploration of player segments identified through K-Means clustering on synthetic telemetry data.")

# ----- TOP KPI CARDS -----
st.markdown("---")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Players", f"{len(df_filtered):,}")
with col2:
    st.metric("Avg Playtime", f"{df_filtered['total_playtime_hours'].mean():.0f} hrs")
with col3:
    st.metric("Avg Spend", f"${df_filtered['total_spend_usd'].mean():.2f}")
with col4:
    total_revenue = df_filtered['total_spend_usd'].sum()
    st.metric("Total Revenue", f"${total_revenue:,.0f}")
with col5:
    premium_pct = (df_filtered['total_spend_usd'] > 0).mean() * 100
    st.metric("Paying Players", f"{premium_pct:.1f}%")

# ----- SEGMENT OVERVIEW -----
st.markdown("---")
st.subheader("Segment Overview")

col_left, col_right = st.columns(2)

with col_left:
    # Segment distribution pie chart
    seg_counts = df_filtered['segment'].value_counts().reset_index()
    seg_counts.columns = ['segment', 'count']
    
    fig_pie = px.pie(
        seg_counts, values='count', names='segment',
        color='segment', color_discrete_map=SEGMENT_COLORS,
        title='Player Distribution by Segment',
        hole=0.4
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    fig_pie.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig_pie, use_container_width=True)

with col_right:
    # Revenue by segment bar chart
    seg_revenue = df_filtered.groupby('segment')['total_spend_usd'].agg(['sum', 'mean']).reset_index()
    seg_revenue.columns = ['segment', 'total_revenue', 'avg_spend']
    
    fig_rev = px.bar(
        seg_revenue, x='segment', y='total_revenue',
        color='segment', color_discrete_map=SEGMENT_COLORS,
        title='Total Revenue by Segment',
        text=seg_revenue['total_revenue'].apply(lambda x: f'${x:,.0f}')
    )
    fig_rev.update_layout(showlegend=False, height=400, xaxis_title='', yaxis_title='Total Revenue (USD)')
    fig_rev.update_traces(textposition='outside')
    st.plotly_chart(fig_rev, use_container_width=True)

# ----- SEGMENT COMPARISON -----
st.markdown("---")
st.subheader("Segment Deep Dive")

# Metric selector
metric_options = {
    'Total Sessions': 'total_sessions',
    'Avg Session Duration (min)': 'avg_session_minutes',
    'Total Playtime (hours)': 'total_playtime_hours',
    'Total Spend (USD)': 'total_spend_usd',
    'PvP Matches': 'pvp_matches',
    'PvP Win Rate': 'pvp_win_rate',
    'Actions Per Minute': 'actions_per_minute',
    'Friend Count': 'friend_count',
    'Achievements Earned': 'achievements_earned',
    'Player Level': 'player_level',
    'Days Active': 'days_active',
}

col_metric1, col_metric2 = st.columns(2)

with col_metric1:
    selected_metric_name = st.selectbox("Select Metric", list(metric_options.keys()), index=0)
    selected_metric = metric_options[selected_metric_name]

with col_metric2:
    chart_type = st.selectbox("Chart Type", ["Box Plot", "Violin Plot", "Histogram"])

if chart_type == "Box Plot":
    fig_compare = px.box(
        df_filtered, x='segment', y=selected_metric,
        color='segment', color_discrete_map=SEGMENT_COLORS,
        title=f'{selected_metric_name} by Segment'
    )
elif chart_type == "Violin Plot":
    fig_compare = px.violin(
        df_filtered, x='segment', y=selected_metric,
        color='segment', color_discrete_map=SEGMENT_COLORS,
        title=f'{selected_metric_name} by Segment',
        box=True
    )
else:
    fig_compare = px.histogram(
        df_filtered, x=selected_metric, color='segment',
        color_discrete_map=SEGMENT_COLORS,
        title=f'{selected_metric_name} Distribution by Segment',
        barmode='overlay', opacity=0.7
    )

fig_compare.update_layout(height=500, xaxis_title='', showlegend=True)
st.plotly_chart(fig_compare, use_container_width=True)

# ----- SCATTER PLOT EXPLORER -----
st.markdown("---")
st.subheader("Metric Explorer")
st.markdown("Explore relationships between any two metrics, colored by segment.")

col_x, col_y, col_size = st.columns(3)

with col_x:
    x_metric_name = st.selectbox("X Axis", list(metric_options.keys()), index=0, key='x_axis')
    x_metric = metric_options[x_metric_name]

with col_y:
    y_metric_name = st.selectbox("Y Axis", list(metric_options.keys()), index=3, key='y_axis')
    y_metric = metric_options[y_metric_name]

with col_size:
    size_metric_name = st.selectbox("Bubble Size", ['None'] + list(metric_options.keys()), index=0, key='size')

if size_metric_name == 'None':
    fig_scatter = px.scatter(
        df_filtered, x=x_metric, y=y_metric,
        color='segment', color_discrete_map=SEGMENT_COLORS,
        title=f'{x_metric_name} vs {y_metric_name}',
        opacity=0.5, hover_data=['player_id', 'player_level', 'country']
    )
else:
    size_metric = metric_options[size_metric_name]
    fig_scatter = px.scatter(
        df_filtered, x=x_metric, y=y_metric,
        color='segment', color_discrete_map=SEGMENT_COLORS,
        size=size_metric, size_max=20,
        title=f'{x_metric_name} vs {y_metric_name} (sized by {size_metric_name})',
        opacity=0.5, hover_data=['player_id', 'player_level', 'country']
    )

fig_scatter.update_layout(height=600)
st.plotly_chart(fig_scatter, use_container_width=True)

# ----- PLATFORM ANALYSIS -----
st.markdown("---")
st.subheader("Platform Analysis")

col_plat1, col_plat2 = st.columns(2)

with col_plat1:
    plat_seg = df_filtered.groupby(['platform', 'segment']).size().reset_index(name='count')
    fig_plat = px.bar(
        plat_seg, x='platform', y='count', color='segment',
        color_discrete_map=SEGMENT_COLORS,
        title='Segment Distribution by Platform',
        barmode='stack'
    )
    fig_plat.update_layout(height=400, xaxis_title='', yaxis_title='Player Count')
    st.plotly_chart(fig_plat, use_container_width=True)

with col_plat2:
    plat_metrics = df_filtered.groupby('platform').agg({
        'total_spend_usd': 'mean',
        'total_playtime_hours': 'mean',
        'pvp_win_rate': 'mean'
    }).round(1).reset_index()
    
    fig_plat_metrics = make_subplots(specs=[[{"secondary_y": True}]])
    fig_plat_metrics.add_trace(
        go.Bar(x=plat_metrics['platform'], y=plat_metrics['total_spend_usd'],
               name='Avg Spend ($)', marker_color='#FF9800'),
        secondary_y=False
    )
    fig_plat_metrics.add_trace(
        go.Scatter(x=plat_metrics['platform'], y=plat_metrics['total_playtime_hours'],
                   name='Avg Playtime (hrs)', marker_color='#2196F3', mode='lines+markers',
                   line=dict(width=3)),
        secondary_y=True
    )
    fig_plat_metrics.update_layout(title='Avg Spend & Playtime by Platform', height=400)
    fig_plat_metrics.update_yaxes(title_text="Avg Spend (USD)", secondary_y=False)
    fig_plat_metrics.update_yaxes(title_text="Avg Playtime (hours)", secondary_y=True)
    st.plotly_chart(fig_plat_metrics, use_container_width=True)

# ----- GEOGRAPHIC ANALYSIS -----
st.markdown("---")
st.subheader("Geographic Distribution")

geo_data = df_filtered.groupby('country').agg({
    'player_id': 'count',
    'total_spend_usd': ['sum', 'mean'],
    'total_playtime_hours': 'mean'
}).reset_index()
geo_data.columns = ['country', 'player_count', 'total_revenue', 'avg_spend', 'avg_playtime']

fig_geo = px.bar(
    geo_data.sort_values('player_count', ascending=True).tail(10),
    x='player_count', y='country', orientation='h',
    color='avg_spend', color_continuous_scale='YlOrRd',
    title='Top 10 Countries by Player Count (colored by Avg Spend)',
    text='player_count'
)
fig_geo.update_layout(height=400, yaxis_title='', xaxis_title='Player Count')
fig_geo.update_traces(textposition='outside')
st.plotly_chart(fig_geo, use_container_width=True)

# ----- DATA TABLE -----
st.markdown("---")
st.subheader("Player Data Table")
st.markdown("Explore individual player records. Click column headers to sort.")

display_cols = [
    'player_id', 'segment', 'country', 'platform', 'player_level',
    'total_sessions', 'total_playtime_hours', 'total_spend_usd',
    'pvp_matches', 'pvp_win_rate', 'actions_per_minute',
    'friend_count', 'achievements_earned'
]
st.dataframe(
    df_filtered[display_cols].sort_values('total_spend_usd', ascending=False),
    use_container_width=True,
    height=400
)

# ----- FOOTER -----
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #888;'>
        <p>Built with Streamlit & Plotly | Player Behavior Analytics Dashboard</p>
        <p>Data: Synthetic telemetry (2,000 players) | Segmentation: K-Means Clustering (K=5)</p>
    </div>
    """,
    unsafe_allow_html=True
)