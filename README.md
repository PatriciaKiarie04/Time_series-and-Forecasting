# Time Series and Forecasting Assignment
## Australian Tourism Dashboard

### Files Included:
1. analysis.ipynb - Jupyter notebook with complete analysis
2. tourism_dashboard.py - Interactive Streamlit dashboard
3. Readme.md - dashboard screenshots

### How to Run:
1. Install requirements: pip install streamlit pandas plotly
2. Run dashboard: streamlit run tourism_dashboard.py
3. Open browser to http://localhost:8501

### Key Findings:
- Strong Q1 seasonality in tourism
- NSW receives highest visitor numbers
- Holiday travel dominates (~50% of all trips)
- Hierarchical forecasting needed for consistency

### Requirements:
streamlit>=1.28.0
pandas>=1.5.0
plotly>=5.13.0
numpy>=1.23.0
matplotlib>=3.6.0
seaborn>=0.12.0
statsmodels>=0.13.0

### Dashboard screenshots:
dashboard_overview.png - Full dashboard view
![alt text](image.png)
tab1_trends.png - Trends Over Time tab
![alt text](image-1.png)
tab2_geographic.png - Geographic Analysis tab
![alt text](image-2.png)
tab3_patterns.png - Pattern Analysis tab
![alt text](image-3.png)
![alt text](image-4.png)
tab4_forecasting.png - Forecasting Insights tab
![alt text](image-5.png)
![alt text](image-6.png)
![alt text](image-7.png)

