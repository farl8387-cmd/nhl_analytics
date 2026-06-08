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
page = st.sidebar.radio("Select Page:", ["Games & Trends", "Player Stats", "Team Standings"])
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
        st.error(f"Error fetching NHL games: {e}")
        return None

# Function to fetch team standings
@st.cache_data
def fetch_standings():
    """Fetch current NHL standings"""
    try:
        url = "https://statsapi.web.nhl.com/api/v1/standings"
        response = requests.get(url)
        records = response.json()['records']
        
        data = []
        for division in records:
            for team in division['teamRecords']:
                data.append({
                    'Team': team['team']['name'],
                    'W': team['wins'],
                    'L': team['losses'],
                    'OT': team.get('ot', 0),
                    'Points': team['points'],
                    'GP': team['gamesPlayed']
                })
        
        return pd.DataFrame(data).sort_values('Points', ascending=False)
    except Exception as e:
        st.error(f"Error fetching standings: {e}")
        return None

# Function to fetch player stats
@st.cache_data
def fetch_player_stats(team_id=None):
    """Fetch top scorers from the NHL"""
    try:
        # Get all teams first if no specific team is selected
        teams_url = "https://statsapi.web.nhl.com/api/v1/teams"
        teams_response = requests.get(teams_url)
        teams = teams_response.json()['teams']
        
        all_players = []
        
        # Fetch stats for top 5 teams by points (to avoid too many API calls)
        standings_df = fetch_standings()
        if standings_df is not None:
            top_teams = standings_df.head(5)['Team'].tolist()
        else:
            top_teams = [t['name'] for t in teams[:5]]
        
        for team in teams:
            if team['name'] in top_teams:
                team_id = team['id']
                try:
                    roster_url = f"https://statsapi.web.nhl.com/api/v1/teams/{team_id}/roster"
                    roster_response = requests.get(roster_url)
                    roster = roster_response.json()['roster']
                    
                    for player in roster:
                        person = player['person']
                        position = player['position']['code']
                        
                        # Get detailed player stats
                        player_url = f"https://statsapi.web.nhl.com/api/v1/people/{person['id']}/stats?stats=statsSingleSeason"
                        player_response = requests.get(player_url)
                        player_data = player_response.json()['stats']
                        
                        if player_data and len(player_data) > 0:
                            stats = player_data[0].get('stats', {})
                            all_players.append({
                                'Name': person['fullName'],
                                'Team': team['name'],
                                'Position': position,
                                'Goals': stats.get('goals', 0),
                                'Assists': stats.get('assists', 0),
                                'Points': stats.get('points', 0),
                                'Games': stats.get('games', 0),
                                'Shots': stats.get('shots', 0)
                            })
                except:
                    continue
        
        if all_players:
            return pd.DataFrame(all_players).sort_values('Points', ascending=False)
        return None
    except Exception as e:
        st.error(f"Error fetching player stats: {e}")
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

def create_sample_standings():
    """Create sample standings data"""
    teams = ['Colorado Avalanche', 'Vegas Golden Knights', 'Dallas Stars', 
             'Winnipeg Jets', 'Edmonton Oilers', 'Calgary Flames', 'Anaheim Ducks']
    data = {
        'Team': teams,
        'W': [48, 45, 43, 41, 40, 38, 35],
        'L': [18, 22, 25, 27, 28, 30, 32],
        'OT': [6, 5, 4, 6, 6, 6, 7],
        'Points': [102, 95, 90, 88, 86, 82, 77],
        'GP': [72, 72, 72, 74, 74, 74, 74]
    }
    return pd.DataFrame(data)

def create_sample_players():
    """Create sample player stats data"""
    data = {
        'Name': ['Connor McDavid', 'Auston Matthews', 'Nathan MacKinnon', 'David Pastrnak', 
                 'Artemi Panarin', 'Igor Shesterkin', 'Connor Hellebuyck', 'Josi Shea'],
        'Team': ['Edmonton Oilers', 'Toronto Maple Leafs', 'Colorado Avalanche', 'Boston Bruins',
                 'New York Rangers', 'New York Rangers', 'Winnipeg Jets', 'Nashville Predators'],
        'Position': ['C', 'C', 'C', 'RW', 'LW', 'G', 'G', 'D'],
        'Goals': [64, 69, 50, 61, 49, 0, 0, 8],
        'Assists': [76, 45, 72, 44, 61, 0, 0, 52],
        'Points': [140, 114, 122, 105, 110, 0, 0, 60],
        'Games': [76, 69, 67, 74, 75, 74, 70, 74],
        'Shots': [338, 312, 289, 321, 298, 0, 0, 245]
    }
    return pd.DataFrame(data)

# PAGE 1: Games & Trends
if page == "Games & Trends":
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

# PAGE 2: Player Stats
elif page == "Player Stats":
    st.header("⭐ Top NHL Player Stats")
    
    if data_source == "Live NHL API":
        with st.spinner("Fetching player stats..."):
            player_df = fetch_player_stats()
        if player_df is None:
            st.info("Using sample player data instead...")
            player_df = create_sample_players()
    else:
        player_df = create_sample_players()
    
    if player_df is not None and not player_df.empty:
        # Filter options
        col1, col2 = st.columns(2)
        
        with col1:
            position_filter = st.multiselect(
                "Filter by Position:",
                options=player_df['Position'].unique(),
                default=player_df['Position'].unique()
            )
        
        with col2:
            stat_type = st.selectbox(
                "Sort by:",
                options=['Points', 'Goals', 'Assists', 'Games']
            )
        
        # Apply filters
        filtered_df = player_df[player_df['Position'].isin(position_filter)].sort_values(stat_type, ascending=False)
        
        # Display top players
        st.subheader(f"Top Players by {stat_type}")
        st.dataframe(filtered_df.head(15), use_container_width=True)
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # Top scorers
            top_scorers = filtered_df.nlargest(10, 'Points')
            fig_scorers = px.bar(
                top_scorers,
                x='Name',
                y='Points',
                color='Team',
                title="Top 10 Scorers (Points)",
                labels={'Points': 'Total Points'}
            )
            fig_scorers.update_xaxes(tickangle=45)
            st.plotly_chart(fig_scorers, use_container_width=True)
        
        with col2:
            # Goals vs Assists
            top_players = filtered_df.nlargest(10, 'Points')
            fig_goals_assists = go.Figure()
            fig_goals_assists.add_trace(go.Bar(
                x=top_players['Name'],
                y=top_players['Goals'],
                name='Goals'
            ))
            fig_goals_assists.add_trace(go.Bar(
                x=top_players['Name'],
                y=top_players['Assists'],
                name='Assists'
            ))
            fig_goals_assists.update_layout(
                title="Top 10 Players: Goals vs Assists",
                xaxis_tickangle=45,
                barmode='stack',
                height=500
            )
            st.plotly_chart(fig_goals_assists, use_container_width=True)
        
        # Advanced stats
        st.subheader("Advanced Stats")
        filtered_df['PPG'] = (filtered_df['Points'] / filtered_df['Games']).round(2)
        filtered_df['GPG'] = (filtered_df['Goals'] / filtered_df['Games']).round(2)
        
        advanced_df = filtered_df[['Name', 'Team', 'Games', 'PPG', 'GPG', 'Shots']].sort_values('PPG', ascending=False)
        st.dataframe(advanced_df.head(15), use_container_width=True)
    
    else:
        st.warning("No player data available.")

# PAGE 3: Team Standings
elif page == "Team Standings":
    st.header("🏆 NHL Standings")
    
    if data_source == "Live NHL API":
        standings_df = fetch_standings()
        if standings_df is None:
            st.info("Using sample standings data instead...")
            standings_df = create_sample_standings()
    else:
        standings_df = create_sample_standings()
    
    if standings_df is not None and not standings_df.empty:
        # Display standings table
        st.dataframe(standings_df, use_container_width=True)
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # Points chart
            fig_points = px.bar(
                standings_df.nlargest(15, 'Points'),
                x='Team',
                y='Points',
                color='Points',
                title="Top 15 Teams by Points",
                color_continuous_scale='Viridis'
            )
            fig_points.update_xaxes(tickangle=45)
            st.plotly_chart(fig_points, use_container_width=True)
        
        with col2:
            # Win-Loss ratio
            top_teams = standings_df.nlargest(12, 'Points')
            fig_record = go.Figure()
            fig_record.add_trace(go.Bar(
                x=top_teams['Team'],
                y=top_teams['W'],
                name='Wins'
            ))
            fig_record.add_trace(go.Bar(
                x=top_teams['Team'],
                y=top_teams['L'],
                name='Losses'
            ))
            fig_record.update_layout(
                title="Top 12 Teams: Wins vs Losses",
                xaxis_tickangle=45,
                barmode='stack',
                height=500
            )
            st.plotly_chart(fig_record, use_container_width=True)
    
    else:
        st.warning("No standings data available.")
