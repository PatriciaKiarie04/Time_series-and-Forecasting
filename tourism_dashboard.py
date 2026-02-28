"""
Australian Tourism Dashboard
File: C:/Users/flags/Documents/One drive (2)/OneDrive/Desktop/Time series assignmet/tourism_dashboard.py
Run with: streamlit run tourism_dashboard.py
"""

try:
    import streamlit as st
except ImportError:
    raise SystemExit(
        "streamlit is not installed; run "
        "`python -m pip install streamlit` in your active environment."
    )

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page config
st.set_page_config(
    page_title="Australian Tourism Dashboard",
    page_icon="🏝️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("🏝️ Australian Tourism Dashboard")
st.markdown("### Time Series Analysis and Forecasting")
st.markdown("---")

@st.cache_data
def load_data():
    """Load and prepare the tourism dataset"""
    url = (
        "https://raw.githubusercontent.com/Nixtla/transfer-learning-time-series"
        "/main/datasets/tourism.csv"
    )
    df = pd.read_csv(url)
    df = df.rename(columns={"Trips": "visitors", "Quarter": "date"})
    
    # Fix the date parsing
    def parse_quarter(date_str):
        parts = date_str.split()
        year = int(parts[0])
        quarter = int(parts[1].replace('Q', ''))
        month = (quarter - 1) * 3 + 1
        return pd.Timestamp(year=year, month=month, day=1)
    
    df["date"] = df["date"].apply(parse_quarter)
    
    # Add useful columns
    df["year"] = df["date"].dt.year
    df["quarter"] = df["date"].dt.quarter
    df["quarter_name"] = "Q" + df["quarter"].astype(str)
    
    return df

# Load data with progress indicator
with st.spinner("Loading tourism data..."):
    df = load_data()
st.success(f" Data loaded successfully! {len(df):,} records from {df['date'].dt.year.min()} to {df['date'].dt.year.max()}")

# Sidebar filters
st.sidebar.header(" Filters")

# State filter
states = ["All States"] + sorted(df["State"].unique().tolist())
selected_state = st.sidebar.selectbox("Select State", states, index=0)

# Purpose filter
purposes = ["All Purposes"] + sorted(df["Purpose"].unique().tolist())
selected_purpose = st.sidebar.selectbox("Select Purpose of Travel", purposes, index=0)

# Year filter
years = sorted(df["year"].unique().tolist())
year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=min(years),
    max_value=max(years),
    value=(min(years), max(years))
)

# Apply filters
filtered_df = df.copy()
if selected_state != "All States":
    filtered_df = filtered_df[filtered_df["State"] == selected_state]
if selected_purpose != "All Purposes":
    filtered_df = filtered_df[filtered_df["Purpose"] == selected_purpose]
filtered_df = filtered_df[
    (filtered_df["year"] >= year_range[0]) & 
    (filtered_df["year"] <= year_range[1])
]

# Display filter summary
st.sidebar.markdown("---")
st.sidebar.markdown("###  Data Summary")
st.sidebar.markdown(f"- **Records:** {len(filtered_df):,}")
st.sidebar.markdown(f"- **States:** {filtered_df['State'].nunique()}")
st.sidebar.markdown(f"- **Regions:** {filtered_df['Region'].nunique()}")
st.sidebar.markdown(f"- **Purposes:** {filtered_df['Purpose'].nunique()}")

# Main metrics
if not filtered_df.empty:
    total_visitors = filtered_df["visitors"].sum()
    avg_quarterly = filtered_df.groupby("date")["visitors"].sum().mean()
    peak_visitors = filtered_df.groupby("date")["visitors"].sum().max()
    num_regions = filtered_df["Region"].nunique()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Visitors", f"{total_visitors:,.0f}K")
    with col2:
        st.metric("Avg Quarterly", f"{avg_quarterly:,.0f}K")
    with col3:
        st.metric("Peak Quarter", f"{peak_visitors:,.0f}K")
    with col4:
        st.metric("Active Regions", num_regions)

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs([" Trends Over Time", " Geographic Analysis", " Pattern Analysis", " Forecasting Insights"])

with tab1:
    st.header("Tourism Trends Over Time")
    
    if not filtered_df.empty:
        # Aggregate time series
        ts_data = filtered_df.groupby("date")["visitors"].sum().reset_index()
        
        # Main line chart
        fig1 = px.line(
            ts_data,
            x="date",
            y="visitors",
            title=f"Visitor Trends ({year_range[0]}-{year_range[1]})",
            labels={"visitors": "Visitors (thousands)", "date": "Year"},
            template="plotly_white"
        )
        fig1.update_traces(line=dict(width=3, color="#1f77b4"))
        fig1.update_layout(hovermode="x unified")
        st.plotly_chart(fig1, use_container_width=True)
        
        # Year-over-year comparison
        st.subheader("Year-over-Year Comparison")
        
        # Create pivot for YoY
        ts_data["year"] = ts_data["date"].dt.year
        ts_data["quarter"] = ts_data["date"].dt.quarter
        pivot_data = ts_data.pivot_table(
            values="visitors",
            index="quarter",
            columns="year",
            aggfunc="sum"
        )
        
        fig2 = px.line(
            pivot_data.T,
            title="Quarterly Trends by Year",
            labels={"value": "Visitors (thousands)", "year": "Year", "quarter": "Quarter"},
            template="plotly_white"
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.warning("No data available for the selected filters. Please adjust your selection.")

with tab2:
    st.header("Geographic Distribution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if not filtered_df.empty:
            # State breakdown
            state_data = filtered_df.groupby("State")["visitors"].sum().sort_values(ascending=True).reset_index()
            fig3 = px.bar(
                state_data,
                x="visitors",
                y="State",
                orientation="h",
                title="Total Visitors by State",
                labels={"visitors": "Visitors (thousands)", "State": ""},
                color="visitors",
                color_continuous_scale="Blues",
                template="plotly_white"
            )
            st.plotly_chart(fig3, use_container_width=True)
    
    with col2:
        if not filtered_df.empty:
            # Top regions
            region_data = filtered_df.groupby("Region")["visitors"].sum().nlargest(10).reset_index()
            fig4 = px.bar(
                region_data,
                x="Region",
                y="visitors",
                title="Top 10 Regions",
                labels={"visitors": "Visitors (thousands)"},
                color="visitors",
                color_continuous_scale="Greens",
                template="plotly_white"
            )
            fig4.update_xaxes(tickangle=45)
            st.plotly_chart(fig4, use_container_width=True)

with tab3:
    st.header("Pattern Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if not filtered_df.empty:
            # Purpose breakdown
            purpose_data = filtered_df.groupby("Purpose")["visitors"].sum().reset_index()
            fig5 = px.pie(
                purpose_data,
                values="visitors",
                names="Purpose",
                title="Visitors by Purpose of Travel",
                hole=0.3,
                color_discrete_sequence=px.colors.qualitative.Set3,
                template="plotly_white"
            )
            st.plotly_chart(fig5, use_container_width=True)
    
    with col2:
        if not filtered_df.empty:
            # Seasonal pattern
            seasonal_data = filtered_df.groupby("quarter_name")["visitors"].mean().reset_index()
            fig6 = px.bar(
                seasonal_data,
                x="quarter_name",
                y="visitors",
                title="Average Visitors by Quarter",
                labels={"visitors": "Avg Visitors (thousands)", "quarter_name": "Quarter"},
                color="visitors",
                color_continuous_scale="Reds",
                template="plotly_white"
            )
            st.plotly_chart(fig6, use_container_width=True)
    
    # Heatmap
    if selected_state == "All States" and not filtered_df.empty:
        st.subheader("State Performance by Quarter")
        heat_data = filtered_df.groupby(["State", "quarter_name"])["visitors"].mean().unstack()
        fig7 = px.imshow(
            heat_data,
            text_auto=".0f",
            aspect="auto",
            color_continuous_scale="YlOrRd",
            title="Average Visitors by State and Quarter (thousands)",
            labels=dict(x="Quarter", y="State", color="Visitors"),
            template="plotly_white"
        )
        st.plotly_chart(fig7, use_container_width=True)

with tab4:
    st.header("Forecasting Insights")
    
    st.markdown("""
    ###  Time Series Forecasting Considerations
    
    Based on the analysis of Australian tourism data, here are key insights for forecasting:
    
    **1. Strong Seasonal Patterns**
    - Q1 (January-March) shows peak visitation due to summer holidays
    - Q3 (July-September) shows lower activity in southern states
    - Queensland exhibits inverse seasonality (winter school holiday peak)
    
    **2. Hierarchical Structure**
    ```
    National Level
    ├── States (7)
    │   ├── Regions (77)
    │   └── Purpose (4)
    └── Purpose Categories
        ├── Holiday (approx. 50%)
        ├── Business
        ├── Visiting Friends/Relatives
        └── Other
    ```
    
    **3. Recommended Forecasting Methods**
    - **SARIMA**: For capturing seasonal patterns
    - **Holt-Winters**: For trend and seasonality
    - **Hierarchical Reconciliation**: To ensure consistency across levels
    
    **4. External Factors to Consider**
    - School holiday calendars
    - Economic conditions (GDP, employment)
    - Exchange rates (for international tourism)
    - Major events and natural phenomena
    """)
    
    # Simple moving average demonstration
    if not filtered_df.empty:
        st.subheader("Moving Average Smoothing")
        
        ts_data = filtered_df.groupby("date")["visitors"].sum().reset_index()
        window = st.slider("Select moving average window (quarters)", min_value=2, max_value=8, value=4)
        
        ts_data[f"MA_{window}"] = ts_data["visitors"].rolling(window=window, center=True).mean()
        
        fig8 = go.Figure()
        fig8.add_trace(go.Scatter(
            x=ts_data["date"],
            y=ts_data["visitors"],
            mode="lines+markers",
            name="Actual",
            line=dict(color="#1f77b4", width=2),
            marker=dict(size=4)
        ))
        fig8.add_trace(go.Scatter(
            x=ts_data["date"],
            y=ts_data[f"MA_{window}"],
            mode="lines",
            name=f"{window}-Quarter Moving Average",
            line=dict(color="#d62728", width=3)
        ))
        fig8.update_layout(
            title=f"Actual vs {window}-Quarter Moving Average",
            xaxis_title="Year",
            yaxis_title="Visitors (thousands)",
            hovermode="x unified",
            template="plotly_white"
        )
        st.plotly_chart(fig8, use_container_width=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray; padding: 10px;'>"
    " <b>Assignment 1: Time Series and Forecasting</b><br>"
    "Australian Domestic Tourism Dataset (1998-2016)<br>"
    "</div>",
    unsafe_allow_html=True
)