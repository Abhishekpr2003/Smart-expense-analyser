import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc

# =============================================================================
# 1️⃣ DATA LOADING AND VALIDATION SECTION
# =============================================================================

# Define the file path for the expense dataset
file_path = r"C:\Users\abhis\OneDrive\Desktop\smart expense analyser\daily_expenses.csv"

# Load dataset with error handling
try:
    # Read CSV file into pandas DataFrame
    df = pd.read_csv(file_path, parse_dates=['Date'], dayfirst=True)


    print('✅ Dataset loaded successfully...')
except FileNotFoundError:
    # Handle case where file is not found
    print('❌ File not found. Please check the file path.')
except Exception as e:
    # Handle other potential errors
    print(f'❌ Error loading dataset: {e}')

# =============================================================================
# 2️⃣ DATA PROCESSING AND FEATURE ENGINEERING SECTION
# =============================================================================

# Convert Date column to datetime format for time-based analysis
df['Date'] = pd.to_datetime(df['Date'])

# Extract month and day names for categorical analysis
df['Month'] = df['Date'].dt.month_name()  # Get full month names
df['Day'] = df['Date'].dt.day_name()      # Get full day names

# Calculate savings by subtracting cumulative expense from daily budget
df['savings'] = df['Daily_Budget'] - df['Cumulative_Expense']

# Create budget status flag - identifies over/under budget categories
df['Flag'] = np.where(
    df['Cumulative_Expense'] > df['Daily_Budget'], 
    'Over Budget ⚠️', 
    'Within Budget ✅'
)

# =============================================================================
# 3️⃣ DATA AGGREGATION FOR VISUALIZATIONS SECTION
# =============================================================================

# Group data by category and calculate total amount spent per category
# Sort in descending order for better visualization
cat_amount = df.groupby('Category')['Amount'].sum().sort_values(ascending=False).reset_index()

# Group data by payment mode and calculate total amount per payment method
# Sort in descending order
pay_amount = df.groupby('Payment_Mode')['Amount'].sum().sort_values(ascending=False).reset_index()

# Calculate average spending per category for comparative analysis
avg_cat = df.groupby('Category')['Amount'].mean().sort_values(ascending=False).reset_index()

# Analyze total savings per category for budget performance
bud_analysis = df.groupby('Category')['savings'].sum().reset_index()
bud_analysis.rename(columns={'savings': 'Total Savings'}, inplace=True)  # Rename for clarity

# =============================================================================
# 4️⃣ TOP PERFORMERS ANALYSIS SECTION
# =============================================================================

# Aggregate category-level metrics for savings analysis
category_savings = df.groupby('Category').agg({
    'savings': 'sum',              # Total savings per category
    'Daily_Budget': 'sum',         # Total budget allocated per category
    'Cumulative_Expense': 'sum'    # Total actual spending per category
}).reset_index()

# Identify top 5 categories with highest savings (positive savings)
top_savers = category_savings.nlargest(5, 'savings')[['Category', 'savings', 'Daily_Budget', 'Cumulative_Expense']]
# Calculate savings rate as percentage of budget
top_savers['Savings Rate'] = (top_savers['savings'] / top_savers['Daily_Budget'] * 100).round(2)

# Identify top 5 categories with lowest savings (negative savings = overspending)
top_overspenders = category_savings.nsmallest(5, 'savings')[['Category', 'savings', 'Daily_Budget', 'Cumulative_Expense']]
# Calculate overspend rate as percentage of budget
top_overspenders['Overspend Rate'] = (abs(top_overspenders['savings']) / top_overspenders['Daily_Budget'] * 100).round(2)

# =============================================================================
# 5️⃣ THEME CONFIGURATION SECTION
# =============================================================================

# Define custom dark theme color palette
dark_theme = {
    'background': '#0e1a2b',      # Main background color
    'card_bg': 'rgba(30, 40, 60, 0.7)',  # Card background with transparency
    'text': '#ffffff',            # Primary text color
    'accent': '#4cc9f0',         # Primary accent color (cyan)
    'secondary': '#4361ee',      # Secondary accent color (blue)
    'success': '#4ade80',        # Success color (green)
    'warning': '#f59e0b',        # Warning color (amber)
    'danger': '#ef4444'          # Danger/error color (red)
}

# Create and apply custom dark theme to Plotly
pio.templates["dark_custom"] = go.layout.Template(
    layout=dict(
        paper_bgcolor=dark_theme['background'],  # Chart background color
        plot_bgcolor=dark_theme['background'],   # Plot area background color
        font=dict(color=dark_theme['text']),     # Default text color
        colorscale=dict(sequential=px.colors.sequential.Viridis)  # Color scale for charts
    )
)
pio.templates.default = "dark_custom"  # Set as default template

# =============================================================================
# 6️⃣ CHART CREATION SECTION
# =============================================================================

# 📊 CHART 1: Category Distribution Pie Chart
# Shows proportion of total spending across different categories
fig1 = px.pie(
    cat_amount,
    names='Category',        # Category labels
    values='Amount',         # Values for each category
    title='💰 Total Amount by Category',
    color_discrete_sequence=px.colors.sequential.Viridis,  # Color scheme
    hover_name='Category',   # Hover label
    hover_data={'Amount': ':.2f'}  # Format hover data
)
# Customize pie chart appearance
fig1.update_traces(
    textinfo='percent+label',  # Show percentage and label on slices
    marker=dict(line=dict(color=dark_theme['background'], width=2)),  # Slice borders
    hovertemplate='<b>%{label}</b><br>Amount: ₹%{value:.2f}<br>Percentage: %{percent}<extra></extra>'
)
# Configure chart layout
fig1.update_layout(
    title_x=0.5,           # Center the title
    title_font_size=18,    # Title font size
    showlegend=True,       # Show legend
    legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.1)  # Legend position
)

# 💳 CHART 2: Payment Method Distribution Pie Chart
# Shows spending distribution across different payment methods
fig2 = px.pie(
    pay_amount,
    names='Payment_Mode',
    values='Amount',
    title='💳 Total Amount by Payment Method',
    color_discrete_sequence=px.colors.sequential.Plasma,  # Different color scheme
    hover_name='Payment_Mode',
    hover_data={'Amount': ':.2f'}
)
# Apply similar customization as first pie chart
fig2.update_traces(
    textinfo='percent+label',
    marker=dict(line=dict(color=dark_theme['background'], width=2)),
    hovertemplate='<b>%{label}</b><br>Amount: ₹%{value:.2f}<br>Percentage: %{percent}<extra></extra>'
)
fig2.update_layout(
    title_x=0.5,
    title_font_size=18,
    showlegend=True,
    legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.1)
)

# 📈 CHART 3: Average Spending by Category Bar Chart
# Compares average spending across different categories
fig3 = px.bar(
    avg_cat, 
    x='Category', 
    y='Amount', 
    title='📊 Average Spends Per Category', 
    color='Amount',        # Color bars by amount value
    color_continuous_scale=px.colors.sequential.Viridis,
    hover_name='Category',
    hover_data={'Amount': ':.2f'}
)
# Customize bar chart
fig3.update_traces(
    hovertemplate='<b>%{x}</b><br>Average: ₹%{y:.2f}<extra></extra>',
    marker=dict(line=dict(color=dark_theme['background'], width=1))  # Bar borders
)
fig3.update_layout(
    title_x=0.5,
    title_font_size=18,
    xaxis_title='Category',           # X-axis label
    yaxis_title='Average Spend (₹)',  # Y-axis label
    coloraxis_showscale=False         # Hide color scale legend
)

# 💰 CHART 4: Savings Analysis Bar Chart
# Shows total savings (positive) or overspending (negative) per category
fig4 = px.bar(
    bud_analysis,
    x='Category',
    y='Total Savings',
    title='💰 Total Savings by Category',
    color='Total Savings',  # Color by savings amount
    color_continuous_scale=px.colors.diverging.RdYlGn,  # Red-Yellow-Green diverging scale
    hover_name='Category'
)
fig4.update_traces(
    hovertemplate='<b>%{x}</b><br>Savings: ₹%{y:.2f}<extra></extra>',
    marker=dict(line=dict(color=dark_theme['background'], width=1))
)
fig4.update_layout(
    title_x=0.5,
    title_font_size=18,
    xaxis_title='Category',
    yaxis_title='Total Savings (₹)',
    coloraxis_showscale=False
)

# ⚖️ CHART 5: Budget Status Chart
# Visualizes budget compliance with color-coded status
fig5 = px.bar(
    df,
    x='Category',
    y='savings',
    color='Flag',        # Color bars by budget status
    text='savings',      # Display savings values on bars
    title='⚖️ Budget Status by Category',
    color_discrete_map={  # Custom color mapping for status
        'Over Budget ⚠️': dark_theme['danger'],
        'Within Budget ✅': dark_theme['success']
    }
)
# Customize bar chart with value labels
fig5.update_traces(
    texttemplate='₹%{text:.0f}',  # Format text on bars
    hovertemplate='<b>%{x}</b><br>Status: %{marker.color}<br>Amount: ₹%{y:.2f}<extra></extra>',
    marker=dict(line=dict(color=dark_theme['background'], width=1))
)
fig5.update_layout(
    yaxis_title='Savings (₹)',
    xaxis_title='Category',
    title_x=0.5,
    title_font_size=18
)

# =============================================================================
# 7️⃣ DASH APPLICATION SETUP SECTION
# =============================================================================

# Initialize Dash application with Darkly Bootstrap theme
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])

# Custom CSS for glass morphism effect and hover animations
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>Expense Dashboard</title>
        {%favicon%}
        {%css%}
        <style>
            /* Glass morphism card style with blur effect */
            .glass-card {
                background: rgba(30, 40, 60, 0.7);
                backdrop-filter: blur(10px);
                border-radius: 15px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                padding: 20px;
                margin: 10px;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.36);
                transition: all 0.3s ease;
            }
            /* Hover effect for glass cards */
            .glass-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5);
                border: 1px solid rgba(76, 201, 240, 0.3);
            }
            
            /* Metric card style for KPI displays */
            .metric-card {
                background: rgba(30, 40, 60, 0.7);
                backdrop-filter: blur(10px);
                border-radius: 12px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                padding: 15px;
                margin: 5px;
                text-align: center;
                transition: all 0.3s ease;
            }
            /* Scale effect on metric card hover */
            .metric-card:hover {
                transform: scale(1.05);
                border: 1px solid rgba(76, 201, 240, 0.5);
            }
            /* Styling for metric values */
            .metric-value {
                font-size: 24px;
                font-weight: bold;
                color: #4cc9f0;
            }
            /* Styling for metric labels */
            .metric-label {
                font-size: 14px;
                color: #a0aec0;
            }
            
            /* Header section styling */
            .header {
                background: rgba(14, 26, 43, 0.9);
                backdrop-filter: blur(10px);
                padding: 20px;
                border-radius: 0 0 20px 20px;
                margin-bottom: 20px;
                box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.3);
            }
            /* Main dashboard title with gradient text */
            .dashboard-title {
                font-size: 32px;
                font-weight: bold;
                background: linear-gradient(90deg, #4cc9f0, #4361ee);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                text-align: center;
                margin-bottom: 10px;
            }
            /* Dashboard subtitle styling */
            .dashboard-subtitle {
                text-align: center;
                color: #a0aec0;
                margin-bottom: 20px;
            }
            
            /* Global body styling with gradient background */
            body {
                background: linear-gradient(135deg, #0e1a2b 0%, #1a2b3c 100%);
                margin: 0;
                padding: 0;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            
            /* Table container styling */
            .table-container {
                background: rgba(30, 40, 60, 0.7);
                backdrop-filter: blur(10px);
                border-radius: 15px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                padding: 20px;
                margin: 10px;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.36);
                transition: all 0.3s ease;
            }
            /* Hover effect for table containers */
            .table-container:hover {
                transform: translateY(-3px);
                box-shadow: 0 10px 35px 0 rgba(0, 0, 0, 0.4);
            }
            
            /* Full width chart container */
            .full-width-chart {
                background: rgba(30, 40, 60, 0.7);
                backdrop-filter: blur(10px);
                border-radius: 15px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                padding: 20px;
                margin: 10px;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.36);
                transition: all 0.3s ease;
            }
            /* Hover effect for full width charts */
            .full-width-chart:hover {
                transform: translateY(-5px);
                box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5);
                border: 1px solid rgba(76, 201, 240, 0.3);
            }
            
            /* Title styling for top savers table */
            .savers-table-title {
                background: linear-gradient(90deg, #4ade80, #22c55e);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-weight: bold;
                text-align: center;
                margin-bottom: 15px;
                font-size: 20px;
            }
            
            /* Title styling for overspenders table */
            .overspenders-table-title {
                background: linear-gradient(90deg, #ef4444, #dc2626);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-weight: bold;
                text-align: center;
                margin-bottom: 15px;
                font-size: 20px;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# =============================================================================
# 8️⃣ SUMMARY METRICS CALCULATION SECTION
# =============================================================================

# Calculate key performance indicators for dashboard metrics
total_spent = df['Amount'].sum()                    # Total amount spent across all transactions
total_budget = df['Daily_Budget'].sum()             # Total budget allocated
avg_daily_spend = df['Amount'].mean()               # Average daily spending
savings_total = df['savings'].sum()                 # Net savings (can be negative if overspent)
# Count unique categories that are over budget
overspent_categories = len(df[df['Flag'] == 'Over Budget ⚠️']['Category'].unique())
total_categories = df['Category'].nunique()         # Total number of spending categories
payment_methods = df['Payment_Mode'].nunique()      # Number of payment methods used

# =============================================================================
# 9️⃣ DASHBOARD LAYOUT DEFINITION SECTION
# =============================================================================

# Create the main dashboard layout
app.layout = dbc.Container(fluid=True, children=[
    # ==================== HEADER SECTION ====================
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H1("💰 Expense Analytics Dashboard", className="dashboard-title"),
                html.P("Track, Analyze, and Optimize Your Spending", className="dashboard-subtitle"),
            ], className="header")
        ], width=12)
    ]),
    
    # ==================== SUMMARY METRICS SECTION ====================
    dbc.Row([
        # Total Spent Metric Card
        dbc.Col([
            html.Div([
                html.Div([
                    html.Div(f"₹{total_spent:,.2f}", className="metric-value"),
                    html.Div("Total Spent", className="metric-label")
                ], className="metric-card")
            ])
        ], xs=12, sm=6, md=4, lg=2),
        
        # Total Budget Metric Card
        dbc.Col([
            html.Div([
                html.Div([
                    html.Div(f"₹{total_budget:,.2f}", className="metric-value"),
                    html.Div("Total Budget", className="metric-label")
                ], className="metric-card")
            ])
        ], xs=12, sm=6, md=4, lg=2),
        
        # Average Daily Spend Metric Card
        dbc.Col([
            html.Div([
                html.Div([
                    html.Div(f"₹{avg_daily_spend:,.2f}", className="metric-value"),
                    html.Div("Avg Daily Spend", className="metric-label")
                ], className="metric-card")
            ])
        ], xs=12, sm=6, md=4, lg=2),
        
        # Total Savings Metric Card
        dbc.Col([
            html.Div([
                html.Div([
                    html.Div(f"₹{savings_total:,.2f}", className="metric-value"),
                    html.Div("Total Savings", className="metric-label")
                ], className="metric-card")
            ])
        ], xs=12, sm=6, md=4, lg=2),
        
        # Over-Budget Categories Metric Card
        dbc.Col([
            html.Div([
                html.Div([
                    html.Div(f"{overspent_categories}", className="metric-value"),
                    html.Div("Over-Budget Categories", className="metric-label")
                ], className="metric-card")
            ])
        ], xs=12, sm=6, md=4, lg=2),
        
        # Total Categories Metric Card
        dbc.Col([
            html.Div([
                html.Div([
                    html.Div(f"{total_categories}", className="metric-value"),
                    html.Div("Total Categories", className="metric-label")
                ], className="metric-card")
            ])
        ], xs=12, sm=6, md=4, lg=2),
    ]),
    
    # ==================== PIE CHARTS ROW ====================
    dbc.Row([
        # Category Distribution Pie Chart
        dbc.Col([
            html.Div([
                dcc.Graph(figure=fig1, config={'displayModeBar': True, 'displaylogo': False})
            ], className="glass-card")
        ], xs=12, lg=6),
        
        # Payment Method Distribution Pie Chart
        dbc.Col([
            html.Div([
                dcc.Graph(figure=fig2, config={'displayModeBar': True, 'displaylogo': False})
            ], className="glass-card")
        ], xs=12, lg=6),
    ]),
    
    # ==================== BAR CHARTS ROW ====================
    dbc.Row([
        # Average Spending Bar Chart
        dbc.Col([
            html.Div([
                dcc.Graph(figure=fig3, config={'displayModeBar': True, 'displaylogo': False})
            ], className="glass-card")
        ], xs=12, lg=6),
        
        # Savings Analysis Bar Chart
        dbc.Col([
            html.Div([
                dcc.Graph(figure=fig4, config={'displayModeBar': True, 'displaylogo': False})
            ], className="glass-card")
        ], xs=12, lg=6),
    ]),
    
    # ==================== FULL WIDTH CHART ROW ====================
    dbc.Row([
        dbc.Col([
            html.Div([
                dcc.Graph(figure=fig5, config={'displayModeBar': True, 'displaylogo': False})
            ], className="full-width-chart")
        ], xs=12),
    ]),
    
    # ==================== TOP PERFORMERS TABLES ROW ====================
    dbc.Row([
        # Top 5 Budget Savers Table
        dbc.Col([
            html.Div([
                html.Div("🏆 Top 5 Budget Savers", className="savers-table-title"),
                dash_table.DataTable(
                    id='top-savers-table',
                    columns=[
                        {"name": "Category", "id": "Category"},
                        {"name": "Savings (₹)", "id": "savings", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Total Budget (₹)", "id": "Daily_Budget", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Actual Spend (₹)", "id": "Cumulative_Expense", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Savings Rate (%)", "id": "Savings Rate", "type": "numeric", "format": {"specifier": ".2f"}}
                    ],
                    data=top_savers.to_dict('records'),
                    style_table={'overflowX': 'auto'},
                    style_cell={
                        'backgroundColor': 'rgba(30, 40, 60, 0.7)',
                        'color': 'white',
                        'border': '1px solid rgba(255, 255, 255, 0.1)',
                        'textAlign': 'center',
                        'padding': '10px',
                        'fontFamily': 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif'
                    },
                    style_header={
                        'backgroundColor': 'rgba(20, 50, 30, 0.9)',  # Green tint for savers header
                        'fontWeight': 'bold',
                        'border': '1px solid rgba(255, 255, 255, 0.2)',
                        'fontSize': '14px',
                        'color': 'white'
                    },
                    style_data={
                        'fontSize': '13px'
                    },
                    style_data_conditional=[
                        {
                            'if': {'row_index': 'odd'},
                            'backgroundColor': 'rgba(40, 60, 50, 0.5)',  # Alternate row color
                        },
                        {
                            'if': {'column_id': 'savings'},
                            'color': '#4ade80',  # Green color for savings values
                            'fontWeight': 'bold'
                        },
                        {
                            'if': {'column_id': 'Savings Rate'},
                            'color': '#4ade80',  # Green color for savings rate
                            'fontWeight': 'bold'
                        }
                    ]
                )
            ], className="table-container")
        ], xs=12, lg=6),
        
        # Top 5 Budget Overspenders Table
        dbc.Col([
            html.Div([
                html.Div("⚠️ Top 5 Budget Overspenders", className="overspenders-table-title"),
                dash_table.DataTable(
                    id='top-overspenders-table',
                    columns=[
                        {"name": "Category", "id": "Category"},
                        {"name": "Overspend (₹)", "id": "savings", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Total Budget (₹)", "id": "Daily_Budget", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Actual Spend (₹)", "id": "Cumulative_Expense", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Overspend Rate (%)", "id": "Overspend Rate", "type": "numeric", "format": {"specifier": ".2f"}}
                    ],
                    data=top_overspenders.to_dict('records'),
                    style_table={'overflowX': 'auto'},
                    style_cell={
                        'backgroundColor': 'rgba(30, 40, 60, 0.7)',
                        'color': 'white',
                        'border': '1px solid rgba(255, 255, 255, 0.1)',
                        'textAlign': 'center',
                        'padding': '10px',
                        'fontFamily': 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif'
                    },
                    style_header={
                        'backgroundColor': 'rgba(50, 20, 30, 0.9)',  # Red tint for overspenders header
                        'fontWeight': 'bold',
                        'border': '1px solid rgba(255, 255, 255, 0.2)',
                        'fontSize': '14px',
                        'color': 'white'
                    },
                    style_data={
                        'fontSize': '13px'
                    },
                    style_data_conditional=[
                        {
                            'if': {'row_index': 'odd'},
                            'backgroundColor': 'rgba(60, 40, 50, 0.5)',  # Alternate row color
                        },
                        {
                            'if': {'column_id': 'savings'},
                            'color': '#ef4444',  # Red color for overspend values
                            'fontWeight': 'bold'
                        },
                        {
                            'if': {'column_id': 'Overspend Rate'},
                            'color': '#ef4444',  # Red color for overspend rate
                            'fontWeight': 'bold'
                        }
                    ]
                )
            ], className="table-container")
        ], xs=12, lg=6),
    ]),
    
    # ==================== TRANSACTION DETAILS TABLE ====================
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H3("📋 Transaction Details", style={
                    'textAlign': 'center', 
                    'marginBottom': '20px',
                    'background': 'linear-gradient(90deg, #4cc9f0, #4361ee)',
                    '-webkit-background-clip': 'text',
                    '-webkit-text-fill-color': 'transparent',
                    'fontWeight': 'bold'
                }),
                dash_table.DataTable(
                    id='expense-table',
                    columns=[
                        {"name": "Date", "id": "Date"},
                        {"name": "Category", "id": "Category"},
                        {"name": "Description", "id": "Description"},
                        {"name": "Amount (₹)", "id": "Amount", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Payment Mode", "id": "Payment_Mode"},
                        {"name": "Daily Budget (₹)", "id": "Daily_Budget", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Cumulative Expense (₹)", "id": "Cumulative_Expense", "type": "numeric", "format": {"specifier": ".2f"}},
                        {"name": "Status", "id": "Flag"}
                    ],
                    data=df.to_dict('records'),
                    page_size=10,           # Show 10 rows per page
                    sort_action="native",   # Enable column sorting
                    filter_action="native", # Enable column filtering
                    style_table={'overflowX': 'auto'},  # Horizontal scrolling for wide tables
                    style_cell={
                        'backgroundColor': 'rgba(30, 40, 60, 0.7)',
                        'color': 'white',
                        'border': '1px solid rgba(255, 255, 255, 0.1)',
                        'textAlign': 'left',
                        'padding': '10px',
                        'fontFamily': 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif'
                    },
                    style_header={
                        'backgroundColor': 'rgba(20, 30, 50, 0.9)',
                        'fontWeight': 'bold',
                        'border': '1px solid rgba(255, 255, 255, 0.2)',
                        'fontSize': '14px'
                    },
                    style_data={
                        'fontSize': '13px'
                    },
                    style_data_conditional=[
                        {
                            'if': {'row_index': 'odd'},
                            'backgroundColor': 'rgba(40, 50, 70, 0.5)',  # Zebra striping
                        },
                        {
                            'if': {'filter_query': '{Flag} = "Over Budget ⚠️"'},
                            'backgroundColor': 'rgba(239, 68, 68, 0.3)',  # Red background for over budget
                            'color': 'white',
                            'fontWeight': 'bold'
                        },
                        {
                            'if': {'filter_query': '{Flag} = "Within Budget ✅"'},
                            'backgroundColor': 'rgba(34, 197, 94, 0.3)',  # Green background for within budget
                            'color': 'white'
                        },
                        {
                            'if': {'state': 'active'},  # Active cell styling
                            'backgroundColor': 'rgba(76, 201, 240, 0.4)',
                            'border': '1px solid rgba(76, 201, 240, 0.8)'
                        }
                    ]
                )
            ], className="table-container")
        ], width=12)
    ])
])

# =============================================================================
# 🔟 APPLICATION EXECUTION SECTION
# =============================================================================

# Run the Dash application
if __name__ == '__main__':
    # Start the development server
    # debug=True enables hot reloading and debug information
    # port=8050 specifies the port to run on
    app.run(debug=True, port=8050)