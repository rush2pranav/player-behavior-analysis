"""
Synthetic Player Telemetry Generator
=====================================
Generates realistic player behavior data for a free-to-play multiplayer game.
Players are generated with distinct behavioral profiles (archetypes) that
mirror real-world player distributions.

Output: CSV file with one row per player containing aggregated behavior metrics.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# Seed for reproducibility
np.random.seed(42)

# =============================================================
# CONFIGURATION SECTION
# =============================================================
NUM_PLAYERS = 2000
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
OUTPUT_FILE = os.path.join(OUTPUT_DIR, 'player_telemetry.csv')

# =============================================================
# PLAYER ARCHETYPES
# These mirrors real free-to-play game distributions:
#   - Casual: ~45% of players (low engagement, rarely spend)
#   - Regular: ~30% of players (moderate engagement, occasional spenders)
#   - Hardcore: ~15% of players (high engagement, frequent spenders)
#   - Whale: ~5% of players (variable engagement, very high spending)
#   - Churned: ~5% of players (signed up but barely played)
# =============================================================
ARCHETYPES = {
    'Casual': {
        'weight': 0.45,
        'total_sessions': (5, 80),
        'avg_session_minutes': (5, 25),
        'days_active': (3, 60),
        'total_spend_usd': (0, 5),
        'spend_probability': 0.10,
        'pvp_match_pct': (0.05, 0.25),
        'actions_per_minute': (2, 8),
        'friend_count': (0, 5),
        'achievements_earned': (0, 5),
        'avg_level': (1, 15),
        'support_tickets': (0, 1),
    },
    'Regular': {
        'weight': 0.30,
        'total_sessions': (50, 250),
        'avg_session_minutes': (20, 60),
        'days_active': (30, 150),
        'total_spend_usd': (0, 50),
        'spend_probability': 0.35,
        'pvp_match_pct': (0.15, 0.50),
        'actions_per_minute': (6, 15),
        'friend_count': (2, 20),
        'achievements_earned': (5, 25),
        'avg_level': (10, 35),
        'support_tickets': (0, 3),
    },
    'Hardcore': {
        'weight': 0.15,
        'total_sessions': (200, 600),
        'avg_session_minutes': (45, 180),
        'days_active': (100, 300),
        'total_spend_usd': (10, 200),
        'spend_probability': 0.60,
        'pvp_match_pct': (0.30, 0.70),
        'actions_per_minute': (12, 25),
        'friend_count': (10, 50),
        'achievements_earned': (20, 50),
        'avg_level': (30, 50),
        'support_tickets': (0, 5),
    },
    'Whale': {
        'weight': 0.05,
        'total_sessions': (30, 400),
        'avg_session_minutes': (15, 120),
        'days_active': (20, 250),
        'total_spend_usd': (200, 5000),
        'spend_probability': 1.0,
        'pvp_match_pct': (0.10, 0.60),
        'actions_per_minute': (5, 20),
        'friend_count': (3, 30),
        'achievements_earned': (5, 40),
        'avg_level': (10, 50),
        'support_tickets': (1, 8),
    },
    'Churned': {
        'weight': 0.05,
        'total_sessions': (1, 5),
        'avg_session_minutes': (2, 15),
        'days_active': (1, 5),
        'total_spend_usd': (0, 0),
        'spend_probability': 0.0,
        'pvp_match_pct': (0.0, 0.10),
        'actions_per_minute': (1, 5),
        'friend_count': (0, 1),
        'achievements_earned': (0, 1),
        'avg_level': (1, 3),
        'support_tickets': (0, 1),
    },
}


def random_between(low, high, size=1):
    """Generate random floats between low and high."""
    return np.random.uniform(low, high, size)


def random_int_between(low, high, size=1):
    """Generate random integers between low and high."""
    return np.random.randint(low, high + 1, size)


def generate_signup_date(days_active):
    """Generate a signup date based on how active the player has been."""
    max_days_ago = max(days_active + 30, 60)
    days_ago = np.random.randint(days_active, max_days_ago + 1)
    return datetime.now() - timedelta(days=int(days_ago))


def generate_players(num_players):
    """Generate synthetic player telemetry data."""
    
    players = []
    player_id = 1
    
    # Determine archetype for each player
    archetype_names = list(ARCHETYPES.keys())
    archetype_weights = [ARCHETYPES[a]['weight'] for a in archetype_names]
    assigned_archetypes = np.random.choice(
        archetype_names, size=num_players, p=archetype_weights
    )
    
    countries = [
        'United States', 'United Kingdom', 'Germany', 'France', 'Brazil',
        'Japan', 'South Korea', 'Canada', 'Australia', 'Mexico',
        'India', 'Sweden', 'Poland', 'Netherlands', 'Spain',
        'Italy', 'Turkey', 'Russia', 'Indonesia', 'Philippines'
    ]
    country_weights = [
        0.25, 0.08, 0.07, 0.06, 0.06,
        0.05, 0.05, 0.04, 0.03, 0.03,
        0.05, 0.02, 0.02, 0.02, 0.03,
        0.03, 0.02, 0.03, 0.03, 0.03
    ]
    
    platforms = ['PC', 'PlayStation', 'Xbox', 'Mobile']
    platform_weights = [0.35, 0.25, 0.20, 0.20]
    
    for i in range(num_players):
        archetype = assigned_archetypes[i]
        config = ARCHETYPES[archetype]
        
        # Core engagement metrics
        total_sessions = int(random_int_between(*config['total_sessions'])[0])
        avg_session_min = round(float(random_between(*config['avg_session_minutes'])[0]), 1)
        days_active = int(random_int_between(*config['days_active'])[0])
        
        # Calculating the derived metrics
        total_playtime_hours = round((total_sessions * avg_session_min) / 60, 1)
        sessions_per_day = round(total_sessions / max(days_active, 1), 2)
        
        # Monetization section
        if np.random.random() < config['spend_probability']:
            total_spend = round(float(random_between(*config['total_spend_usd'])[0]), 2)
            num_purchases = max(1, int(total_spend / np.random.uniform(1, 20)))
        else:
            total_spend = 0.0
            num_purchases = 0
        
        # Gameplay section
        pvp_ratio = round(float(random_between(*config['pvp_match_pct'])[0]), 2)
        pvp_matches = int(total_sessions * pvp_ratio)
        pve_sessions = total_sessions - pvp_matches
        actions_per_min = round(float(random_between(*config['actions_per_minute'])[0]), 1)
        
        # PvP performance which is being correlated with actions_per_minute
        if pvp_matches > 0:
            base_winrate = 0.35 + (actions_per_min / 25) * 0.30
            win_rate = round(min(0.85, max(0.15, base_winrate + np.random.normal(0, 0.08))), 2)
            avg_kills = round(max(0, actions_per_min * 0.3 + np.random.normal(0, 1)), 1)
            avg_deaths = round(max(0.5, 4 - actions_per_min * 0.08 + np.random.normal(0, 0.8)), 1)
        else:
            win_rate = 0.0
            avg_kills = 0.0
            avg_deaths = 0.0
        
        # Social section
        friend_count = int(random_int_between(*config['friend_count'])[0])
        achievements = int(random_int_between(*config['achievements_earned'])[0])
        player_level = int(random_int_between(*config['avg_level'])[0])
        
        # Dates section
        signup_date = generate_signup_date(days_active)
        last_login_days_ago = np.random.randint(0, max(2, days_active // 3))
        if archetype == 'Churned':
            last_login_days_ago = np.random.randint(30, 180)
        last_login = datetime.now() - timedelta(days=int(last_login_days_ago))
        
        # Support section
        support_tickets = int(random_int_between(*config['support_tickets'])[0])
        
        # Platform section
        platform = np.random.choice(platforms, p=platform_weights)
        country = np.random.choice(countries, p=country_weights)
        
        players.append({
            'player_id': f'P{player_id:05d}',
            'signup_date': signup_date.strftime('%Y-%m-%d'),
            'last_login_date': last_login.strftime('%Y-%m-%d'),
            'country': country,
            'platform': platform,
            'player_level': player_level,
            'total_sessions': total_sessions,
            'avg_session_minutes': avg_session_min,
            'total_playtime_hours': total_playtime_hours,
            'sessions_per_day': sessions_per_day,
            'days_active': days_active,
            'pvp_matches': pvp_matches,
            'pve_sessions': pve_sessions,
            'pvp_win_rate': win_rate,
            'avg_kills_per_match': avg_kills,
            'avg_deaths_per_match': avg_deaths,
            'actions_per_minute': actions_per_min,
            'total_spend_usd': total_spend,
            'num_purchases': num_purchases,
            'friend_count': friend_count,
            'achievements_earned': achievements,
            'support_tickets': support_tickets,
            'archetype': archetype, #for validation purposes 
        })
        
        player_id += 1
    
    return pd.DataFrame(players)


# =============================================================
# MAIN EXECUTION SECTION
# =============================================================
if __name__ == '__main__':
    print("Generating synthetic player telemetry...")
    print(f"  Players: {NUM_PLAYERS}")
    print(f"  Archetypes: {list(ARCHETYPES.keys())}")
    print()
    
    df = generate_players(NUM_PLAYERS)
    
    # Creating the output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Saving this to a CSV file for use in the Streamlit app
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Data saved to: {OUTPUT_FILE}")
    print(f"Shape: {df.shape}")
    print()
    
    # Print summary statistics
    print("=== Archetype Distribution ===")
    print(df['archetype'].value_counts().to_string())
    print()
    
    print("=== Key Metrics by Archetype ===")
    summary = df.groupby('archetype').agg({
        'total_sessions': 'mean',
        'avg_session_minutes': 'mean',
        'total_spend_usd': 'mean',
        'pvp_win_rate': 'mean',
        'player_level': 'mean',
    }).round(1)
    print(summary.to_string())
    print()
    print("Generation complete!")