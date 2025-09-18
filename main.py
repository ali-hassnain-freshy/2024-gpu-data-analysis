import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# Page configuration
st.set_page_config(
    page_title="GPU Price Dashboard",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .category-header {
        font-size: 1.5rem;
        font-weight: bold;
        margin: 1rem 0;
        padding: 0.5rem;
        border-left: 4px solid #1f77b4;
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# Load and prepare data
@st.cache_data
def load_data():
    # For demo purposes, I'll create the data based on your notebook
    # In practice, you'd load from your CSV file
    data = {
        'GPU Model': [
            'GeForce RTX 4090', 'GeForce RTX 4080 Super', 'GeForce RTX 4080', 
            'GeForce RTX 4070 Ti Super', 'GeForce RTX 4070 Ti', 'GeForce RTX 4070 Super',
            'GeForce RTX 4070', 'GeForce RTX 4060 Ti 16GB', 'GeForce RTX 4060 Ti',
            'GeForce RTX 4060', 'GeForce RTX 3090', 'GeForce RTX 3080 Ti',
            'GeForce RTX 3080 12GB', 'GeForce RTX 3080', 'GeForce RTX 3070 Ti',
            'GeForce RTX 3070', 'GeForce RTX 3060 Ti', 'GeForce RTX 3060 12GB',
            'GeForce RTX 3050', 'Radeon RX 7900 XTX', 'Radeon RX 7900 XT',
            'Radeon RX 7900 GRE', 'Radeon RX 7800 XT', 'Radeon RX 7700 XT',
            'Radeon RX 7600 XT', 'Radeon RX 7600', 'Radeon RX 6950 XT',
            'Radeon RX 6900 XT', 'Radeon RX 6800 XT', 'Radeon RX 6800',
            'Radeon RX 6750 XT', 'Radeon RX 6700 XT', 'Radeon RX 6650 XT',
            'Radeon RX 6600 XT', 'Radeon RX 6600', 'Radeon RX 6500 XT',
            'Radeon RX 6400', 'Intel Arc A770 16GB', 'Intel Arc A770 8GB',
            'Intel Arc A750', 'Intel Arc A580', 'Intel Arc A380'
        ],
        'Best US Price': [
            1699, 982, 1029, 749, 699, 569, 544, 439, 374, 279, 949, 920,
            930, 761, 499, 464, 391, 288, 209, 899, 699, 540, 479, 379,
            319, 259, 549, 699, 489, 359, 299, 439, 219, 234, 189, 139,
            119, 279, None, 199, 164, 109
        ],
        'Lowest-Ever US Price': [
            1599, 982, 989, 749, 649, 569, 514, 419, 329, 279, 949, 899,
            869, 749, 399, 354, 299, 249, 169, 879, 689, 539, 479, 379,
            319, 239, 549, 529, 439, 359, 294, 299, 209, 219, 174, 129,
            119, 249, 199, 169, 164, 99
        ]
    }
    
    df = pd.DataFrame(data)
    
    # Add manufacturer column
    def get_manufacturer(model):
        if 'GeForce' in model:
            return 'NVIDIA'
        elif 'Radeon' in model:
            return 'AMD'
        elif 'Intel Arc' in model:
            return 'Intel'
        else:
            return 'Other'
    
    df['Manufacturer'] = df['GPU Model'].apply(get_manufacturer)
    
    # Add generation column for NVIDIA cards
    def get_generation(model):
        if 'RTX 40' in model:
            return 'RTX 40 Series'
        elif 'RTX 30' in model:
            return 'RTX 30 Series'
        elif 'RX 79' in model:
            return 'RX 7000 Series'
        elif 'RX 69' in model or 'RX 68' in model or 'RX 67' in model or 'RX 66' in model or 'RX 65' in model or 'RX 64' in model:
            return 'RX 6000 Series'
        elif 'Arc' in model:
            return 'Arc Series'
        else:
            return 'Other'
    
    df['Generation'] = df['GPU Model'].apply(get_generation)
    
    # Add price categories
    def categorize_price(price):
        if pd.isna(price):
            return 'N/A'
        elif price < 300:
            return 'Budget (< $300)'
        elif price <= 600:
            return 'Mid-Range ($300-$600)'
        else:
            return 'High-End (> $600)'
    
    df['Price Category'] = df['Best US Price'].apply(categorize_price)
    
    # Calculate savings
    df['Potential Savings'] = df['Best US Price'] - df['Lowest-Ever US Price']
    df['Savings Percentage'] = (df['Potential Savings'] / df['Best US Price'] * 100).round(1)
    
    return df

# Load data
df = load_data()

# Main title
st.markdown('<h1 class="main-header">🎮 GPU Price Dashboard</h1>', unsafe_allow_html=True)

# Sidebar filters
st.sidebar.header("🔧 Filters")

# Manufacturer filter
manufacturers = ['All'] + list(df['Manufacturer'].unique())
selected_manufacturer = st.sidebar.selectbox("Select Manufacturer", manufacturers)

# Price range filter
price_range = st.sidebar.slider(
    "Price Range ($)", 
    int(df['Best US Price'].min()), 
    int(df['Best US Price'].max()), 
    (int(df['Best US Price'].min()), int(df['Best US Price'].max()))
)

# Generation filter
generations = ['All'] + list(df['Generation'].unique())
selected_generation = st.sidebar.selectbox("Select Generation", generations)

# Filter data based on selections
filtered_df = df.copy()

if selected_manufacturer != 'All':
    filtered_df = filtered_df[filtered_df['Manufacturer'] == selected_manufacturer]

if selected_generation != 'All':
    filtered_df = filtered_df[filtered_df['Generation'] == selected_generation]

filtered_df = filtered_df[
    (filtered_df['Best US Price'] >= price_range[0]) & 
    (filtered_df['Best US Price'] <= price_range[1])
]

# Remove rows with NaN prices for visualization
filtered_df_clean = filtered_df.dropna(subset=['Best US Price'])

# Key Metrics
st.header("📊 Key Metrics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total GPUs", 
        len(filtered_df_clean),
        delta=f"{len(filtered_df_clean) - len(df.dropna(subset=['Best US Price']))}" if selected_manufacturer != 'All' or selected_generation != 'All' else None
    )

with col2:
    avg_price = filtered_df_clean['Best US Price'].mean()
    st.metric("Average Price", f"${avg_price:.0f}")

with col3:
    max_savings = filtered_df_clean['Potential Savings'].max()
    st.metric("Max Potential Savings", f"${max_savings:.0f}")

with col4:
    avg_savings_pct = filtered_df_clean['Savings Percentage'].mean()
    st.metric("Avg Savings %", f"{avg_savings_pct:.1f}%")

# Main content area
tab1, tab2, tab3, tab4 = st.tabs(["📈 Price Analysis", "🏷️ Price Categories", "💰 Savings Analysis", "📋 Data Table"])

with tab1:
    st.subheader("GPU Price Comparison")
    
    # Price comparison chart
    fig = px.bar(
        filtered_df_clean.sort_values('Best US Price', ascending=True),
        x='Best US Price',
        y='GPU Model',
        color='Manufacturer',
        title="Current GPU Prices by Model",
        labels={'Best US Price': 'Price ($)', 'GPU Model': 'GPU Model'},
        height=800
    )
    fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig, use_container_width=True)
    
    # Price distribution by manufacturer
    col1, col2 = st.columns(2)
    
    with col1:
        manufacturer_avg = filtered_df_clean.groupby('Manufacturer')['Best US Price'].mean().reset_index()
        fig2 = px.bar(
            manufacturer_avg,
            x='Manufacturer',
            y='Best US Price',
            title="Average Price by Manufacturer",
            color='Manufacturer'
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        fig3 = px.box(
            filtered_df_clean,
            x='Manufacturer',
            y='Best US Price',
            title="Price Distribution by Manufacturer",
            color='Manufacturer'
        )
        st.plotly_chart(fig3, use_container_width=True)

with tab2:
    st.subheader("GPU Price Categories")
    
    # Price category distribution
    category_counts = filtered_df_clean['Price Category'].value_counts()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig4 = px.pie(
            values=category_counts.values,
            names=category_counts.index,
            title="GPU Distribution by Price Category"
        )
        st.plotly_chart(fig4, use_container_width=True)
    
    with col2:
        # Category breakdown by manufacturer
        category_manufacturer = filtered_df_clean.groupby(['Price Category', 'Manufacturer']).size().reset_index(name='Count')
        fig5 = px.bar(
            category_manufacturer,
            x='Price Category',
            y='Count',
            color='Manufacturer',
            title="GPU Count by Price Category and Manufacturer"
        )
        st.plotly_chart(fig5, use_container_width=True)
    
    # Detailed breakdown
    st.subheader("Category Breakdown")
    
    categories = ['Budget (< $300)', 'Mid-Range ($300-$600)', 'High-End (> $600)']
    
    for category in categories:
        if category in filtered_df_clean['Price Category'].values:
            st.markdown(f'<div class="category-header">{category}</div>', unsafe_allow_html=True)
            category_data = filtered_df_clean[filtered_df_clean['Price Category'] == category]
            
            cols = st.columns(3)
            with cols[0]:
                st.metric("Count", len(category_data))
            with cols[1]:
                st.metric("Avg Price", f"${category_data['Best US Price'].mean():.0f}")
            with cols[2]:
                st.metric("Price Range", f"${category_data['Best US Price'].min():.0f} - ${category_data['Best US Price'].max():.0f}")
            
            # Show top 5 GPUs in this category
            top_gpus = category_data.nsmallest(5, 'Best US Price')[['GPU Model', 'Best US Price', 'Manufacturer']]
            st.dataframe(top_gpus, hide_index=True)

# Fix for your main.py file - Replace the savings analysis section with this:

with tab3:
    st.subheader("Potential Savings Analysis")
    
    # FIXED: Include Manufacturer column in savings_df
    savings_df = filtered_df_clean[['GPU Model', 'Best US Price', 'Lowest-Ever US Price', 
                                   'Potential Savings', 'Savings Percentage', 'Manufacturer']].copy()
    savings_df = savings_df.sort_values('Potential Savings', ascending=False)
    
    # Top savings opportunities
    fig6 = px.bar(
        savings_df.head(15),
        x='Potential Savings',
        y='GPU Model',
        title="Top 15 GPUs with Highest Potential Savings",
        labels={'Potential Savings': 'Potential Savings ($)'},
        color='Potential Savings',
        color_continuous_scale='Reds'
    )
    fig6.update_layout(yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig6, use_container_width=True)
    
    # Savings percentage
    col1, col2 = st.columns(2)
    
    with col1:
        # FIXED: Now savings_df includes Manufacturer column
        fig7 = px.scatter(
            savings_df,
            x='Best US Price',
            y='Savings Percentage',
            size='Potential Savings',
            color='Manufacturer',  # This will now work!
            hover_data=['GPU Model'],
            title="Savings Percentage vs Current Price"
        )
        st.plotly_chart(fig7, use_container_width=True)
    
    with col2:
        # Average savings by manufacturer - using filtered_df_clean instead
        manufacturer_savings = filtered_df_clean.groupby('Manufacturer').agg({
            'Potential Savings': 'mean',
            'Savings Percentage': 'mean'
        }).reset_index()
        
        fig8 = px.bar(
            manufacturer_savings,
            x='Manufacturer',
            y='Savings Percentage',
            title="Average Savings Percentage by Manufacturer",
            color='Manufacturer'
        )
        st.plotly_chart(fig8, use_container_width=True)
with tab4:
    st.subheader("Complete GPU Data")
    
    # Search functionality
    search_term = st.text_input("🔍 Search GPU Models", placeholder="Type to search...")
    
    display_df = filtered_df_clean.copy()
    if search_term:
        display_df = display_df[display_df['GPU Model'].str.contains(search_term, case=False)]
    
    # Sort options
    sort_options = {
        'Price (Low to High)': ('Best US Price', True),
        'Price (High to Low)': ('Best US Price', False),
        'GPU Model (A-Z)': ('GPU Model', True),
        'Potential Savings (High to Low)': ('Potential Savings', False),
        'Savings Percentage (High to Low)': ('Savings Percentage', False)
    }
    
    sort_choice = st.selectbox("Sort by", list(sort_options.keys()))
    sort_column, ascending = sort_options[sort_choice]
    display_df = display_df.sort_values(sort_column, ascending=ascending)
    
    # Display dataframe
    st.dataframe(
        display_df[['GPU Model', 'Manufacturer', 'Generation', 'Best US Price', 
                   'Lowest-Ever US Price', 'Potential Savings', 'Savings Percentage', 'Price Category']],
        hide_index=True,
        use_container_width=True
    )
    
    # Download button
    csv = display_df.to_csv(index=False)
    st.download_button(
        label="📥 Download filtered data as CSV",
        data=csv,
        file_name="gpu_prices_filtered.csv",
        mime="text/csv"
    )

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p>🎮 GPU Price Dashboard | Built with Streamlit & Plotly</p>
        <p>Data reflects current market prices and historical lows</p>
    </div>
    """,
    unsafe_allow_html=True
)