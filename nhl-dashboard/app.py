import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import requests
from datetime import datetime, timedelta

st.set_page_config(page_title="NHL Analytics Dashboard", layout="wide")

st.title("🏒 NHL Analytics Dashboard")
st.write("Basic trends given recent NHL game data")

# Sidebar for navigation
st.sidebar.header("Dashboard Controls")
data_source = st.sidebar.radio("Select Data Source:", ["Sample Data", "Live NHL API"])

# Function to fetch live NHL data
@st.cache_data
def fetch_nhl_data():
    """Fetch recent NHL games from the official NHL API"""
    try:
        # Get games from the last 7 days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        url = f"https://statsapi.web.nhl.com/api/v1/schedule?startDate={start_date.strftime('%Y-%m-%d')}&endDate={end_date.strftime('%Y-%m-%d')}"
        response = requests.get(url)
        games = response.json()['dates']
        
        data = []
        for date_entry in games:
            for game in date_entry['games']:
                data.append({
                    'Date': game['gameDate'],
                    'Home Team': game['teams']['home']['team']['name'],
                    'Away Team': game['teams']['away']['team']['name'],
                    'Home Score': game['teams']['home']['score'],
                    'Away Score': game['teams']['away']['score'],
                    'Status': game['status']['abstractGameState']
                })
        
        return pd.DataFrame(data)
    except Exception as e:
        st.error(f"Error fetching NHL data: {e}")
        return None

# Function to create sample data
def create_sample_data():
    """Create sample NHL game data for demonstration"""
    data = {
        'Date': pd.date_range('2026-06-01', periods=10, freq='D'),
        'Home Team': ['Maple Leafs', 'Canadiens', 'Bruins', 'Rangers', 'Islanders',
                      'Avalanche', 'Kings', 'Ducks', 'Sharks', 'Canucks'],
        'Away Team': ['Bruins', 'Senators', 'Maple Leafs', 'Capitals', 'Hurricanes',
                      'Wild', 'Oilers', 'Flames', 'Golden Knights', 'Oilers'],
        'Home Score': [3, 2, 4, 5, 2, 3, 1, 4, 2, 3],
        'Away Score': [2, 1, 3, 3, 4, 2, 2, 2, 3, 1]
    }
    return pd.DataFrame(data)

# Load data
if data_source == "Live NHL API":
    df = fetch_nhl_data()
    if df is None:
        st.info("Using sample data instead...")
        df = create_sample_data()
else:
    df = create_sample_data()

if df is not None and not df.empty:
    # Display recent games
    st.header("📊 Recent Games")
    st.dataframe(df.head(10), use_container_width=True)
    
    # Calculate trends
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_home_score = df['Home Score'].mean()
        st.metric("Avg Home Score", f"{avg_home_score:.2f}")
    
    with col2:
        avg_away_score = df['Away Score'].mean()
        st.metric("Avg Away Score", f"{avg_away_score:.2f}")
    
    with col3:
        total_games = len(df)
        st.metric("Total Games", total_games)
    
    # Visualizations
    st.header("📈 Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Score distribution
        fig_score = px.histogram(
            x=list(df['Home Score']) + list(df['Away Score']),
            nbins=10,
            title="Score Distribution",
            labels={'x': 'Score', 'count': 'Frequency'}
        )
        st.plotly_chart(fig_score, use_container_width=True)
    
    with col2:
        # Home vs Away average
        avg_scores = pd.DataFrame({
            'Type': ['Home Team', 'Away Team'],
            'Average Score': [df['Home Score'].mean(), df['Away Score'].mean()]
        })
        fig_avg = px.bar(
            avg_scores,
            x='Type',
            y='Average Score',
            title="Home vs Away Average Score",
            color='Type'
        )
        st.plotly_chart(fig_avg, use_container_width=True)
    
    # Team performance
    st.subheader("🏆 Team Performance")
    
    # Count wins for each team
    home_wins = df[df['Home Score'] > df['Away Score']]['Home Team'].value_counts()
    away_wins = df[df['Away Score'] > df['Home Score']]['Away Team'].value_counts()
    
    all_teams = pd.concat([home_wins, away_wins]).groupby(level=0).sum().sort_values(ascending=False)
    
    if not all_teams.empty:
        fig_teams = px.bar(
            x=all_teams.index,
            y=all_teams.values,
            title="Wins by Team",
            labels={'x': 'Team', 'y': 'Wins'}
        )
        st.plotly_chart(fig_teams, use_container_width=True)

else:
    st.warning("No data available. Please check your data source.")