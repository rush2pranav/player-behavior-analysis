# Player Behavior Analysis & Segmentation Dashboard

An end-to-end player analytics project: synthetic telemetry generation, K-Means clustering for behavioral segmentation, and an interactive Streamlit dashboard which is built to demonstrate the full workflow of a the workings of game data analyst as per the industry standard practice.

![Dashboard Overview](images/dashboard_overview.png)

## Project Overview

Understanding player behavior is critical for live-service games. This project simulates the complete analytics pipeline:

1. **Generate** realistic synthetic player telemetry (2,000 players with distinct behavioral archetypes)
2. **Analyze** the data using unsupervised machine learning (K-Means clustering) to discover player segments
3. **Visualize** the results through an interactive dashboard that a game team could use to explore their player base

The clustering algorithm successfully identified all five behavioral archetypes with **88–100% accuracy** validating that unsupervised segmentation is viable even without labeled training data.

## Identified Player Segments

| Segment | % of Players | Avg Spend | Avg Playtime | Key Characteristic |
|---------|-------------|-----------|-------------|-------------------|
| **Hardcore Gamers** | 15.2% | $89 | 796 hrs | Highest engagement, competitive PvP focus |
| **Regular Players** | 31.3% | $51 | 106 hrs | Steady core audience, balanced gameplay |
| **Casual Explorers** | 3.8% | $26 | 25 hrs | New players in critical conversion window |
| **Inactive / Churned** | 46.4% | $0.30 | 9 hrs | Largest re-engagement opportunity |
| **Whales (VIPs)** | 3.2% | $3,391 | 217 hrs | 3.2% of players driving outsized revenue |

## Interactive Dashboard

The Streamlit dashboard provides real-time filtering and exploration:

- **KPI Cards** - Total players, avg playtime, avg spend, total revenue, paying player %
- **Segment Overview** - Distribution donut chart and revenue by segment
- **Deep Dive** - Box plots, violin plots, and histograms for any metric by segment
- **Metric Explorer** - Interactive scatter plot with configurable X/Y axes and bubble sizing
- **Platform Analysis** - Segment breakdown and spend/playtime by platform
- **Geographic View** - Player distribution and spend by country
- **Data Table** - Sortable, searchable player-level records

All charts update dynamically based on sidebar filters (segment, platform, country, level range).

![Scatter Explorer](images/dashboard_scatter.png)

## Tools & Technologies

- **Python 3.14** - core language
- **pandas / NumPy** - data manipulation and generation
- **scikit-learn** - K-Means clustering, StandardScaler, PCA, silhouette analysis
- **Streamlit** - interactive dashboard framework
- **Plotly** - interactive visualizations
- **Matplotlib / Seaborn** - static analysis visualizations
- **Jupyter Notebook** - exploratory analysis

## Project Structure

```
player-behavior-analysis/
├── src/
│   └── generate_telemetry.py          # Synthetic data generator with archetype system
├── notebooks/
│   └── player_segmentation_analysis.ipynb  # Full clustering analysis
├── dashboard/
│   └── app.py                         # Interactive Streamlit dashboard
├── data/
│   ├── player_telemetry.csv           # Raw generated data (2,000 players)
│   └── player_telemetry_clustered.csv # Data with cluster assignments
├── images/                            # Screenshots and saved charts
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.10+

### Installation
```bash
# Clone the repository
git clone https://github.com/rush2pranav/player-behavior-analysis.git
cd player-behavior-analysis

# Install dependencies
pip install -r requirements.txt
```

### Generate Data
```bash
python src/generate_telemetry.py
```

### Run the Analysis Notebook
```bash
jupyter notebook notebooks/player_segmentation_analysis.ipynb
```

### Launch the Dashboard
```bash
streamlit run dashboard/app.py
```
The dashboard will open at `http://localhost:8501`

## Methodology

### Data Generation
Players are generated with five distinct behavioral archetypes (Casual, Regular, Hardcore, Whale, Churned) using weighted probability distributions. Metrics are correlated realistically — e.g., higher actions-per-minute correlates with better PvP win rates, and engagement level loosely correlates with spending.

### Clustering Pipeline
1. **Feature Selection** :- 13 behavioral metrics covering engagement, monetization, skill, and social activity
2. **Scaling** :- StandardScaler normalization (critical for distance-based algorithms)
3. **Optimal K Selection** :- Elbow method + silhouette analysis -> K=5
4. **K-Means Clustering** :- Segment assignment
5. **PCA Visualization**:- 2D projection for visual validation
6. **Validation** :- Comparison against ground truth archetypes (88–100% match)

### Key Finding
The unsupervised algorithm recovered the five true archetypes almost perfectly, demonstrating that behavioral telemetry alone contains enough signal to segment players without manual labeling or domain rules.

## What I Learned

- **Synthetic data design is a skill.** Creating realistic, correlated distributions that mirror actual player behavior required understanding both the statistics and the game design domain.
- **Feature scaling is non-negotiable for K-Means.** Without StandardScaler, high-magnitude features like total_spend dominate the distance calculations and produce poor clusters.
- **The dashboard is as important as the analysis.** Stakeholders don't read notebooks whereas they interact with dashboards. Building the Streamlit app forced me to think about what's actionable, not just what's interesting.
- **Validation matters.** Having ground truth labels let me prove the clustering worked. In production, you'd validate through A/B tests on segment-targeted interventions.

## Potential Extensions

- Add a churn prediction model (logistic regression or random forest) using the segment features
- Build a real-time simulation mode where new players are generated and classified live
- Add cohort-based retention analysis within each segment
- Deploy the dashboard to Streamlit Cloud for public access
- Connect to a real game API (Riot, Steam) instead of synthetic data

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

*Built as part of a Game Data Analytics portfolio. Open to feedback, feel free to open an issue or connect with me on [LinkedIn](https://www.linkedin.com/in/phulpagarpranav/).*