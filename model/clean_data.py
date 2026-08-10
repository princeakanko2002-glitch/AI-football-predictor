import sqlite3
import pandas as pd

# Connect to database
conn = sqlite3.connect('data/database.sqlite')

# Load Match table into pandas DataFrame
matches = pd.read_sql_query("SELECT * FROM Match", conn)

# Close connection
conn.close()

print(matches.head())

columns_to_keep = [
    'season',
    'date',
    'league_id',
    'country_id',
    'home_team_api_id',
    'away_team_api_id',
    'home_team_goal',
    'away_team_goal',
    'B365H',
    'B365D',
    'B365A',
    'BWH',
    'BWD',
    'BWA',
    'VCH',
    'VCD',
    'VCA'
]

clean_matches = matches[columns_to_keep]

print(clean_matches.head())
print(clean_matches.shape)

def get_result(row):
    if row["home_team_goal"] > row["away_team_goal"]:
        return "H"
    elif row["home_team_goal"] < row["away_team_goal"]:
        return "A"
    else:
        return "D"

clean_matches["Result"] = clean_matches.apply(get_result, axis=1)

clean_matches.to_csv('data/clean_matches.csv', index=False)

print(clean_matches.isnull().sum())

print("Cleaning complete!")
print(clean_matches.shape)