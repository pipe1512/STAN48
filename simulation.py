


"""
I will be using Monte Carlo method to get the expected value of the table position of a football team in a league

Concept
1. There will be M matchweeks
2. There are N teams in the league
3. Each matchweek the teams are paired and play against each other. Winning is 3 points, drawing 1, losing 0
4. The matchweeks points are aggregated into a league table
5. The table position of the team in question can be observed at the end of each simulation

Assumptions
1. We can set the teams strength from a Poisson distribution, which determines how many goals they score per game
2. We can randomly sample from a poisson distr for both teams to see the score of the game
3. We can then use importance sampling to reduce the variance within a set number of simulations. 
4. Alternatively, we can reduce the number of simulations and see if the variance stays the same by introducing importance sampling

"""

from league_class import League
from team_class import Team


n_simulations = 100
n_teams = 10
n_matchweeks = 30

# Create Teams
team_names = [f'team_{i+1}' for i in range(n_teams)]
team_strengths = [3-0.2*i for i in range(n_teams)]
teams = []
for name, strength in zip(team_names, team_strengths):
    teams.append(Team(name=name, strength=strength))


team_positions = []
for i in range(n_simulations):
    if i % 10 == 0:
        print(f'Running simulation {i+1}/{n_simulations}...')


    # Create league
    league = League()

    # Creating teams and appending them to league 
    for team in teams:
        league.add_team(team)


    # Simulating one matchweek and checking table
    league.simulate_matchweek()
    table = league.get_table()
    league.reset_table()

    # Simulating remaining matchweeks
    for _ in range(n_matchweeks):
        league.simulate_matchweek()


    table = league.get_table()
    pos = table.index[table['name'] == 'team_5'][0] + 1
    team_positions.append(pos)

    del league, team


#%%
import numpy as np
import matplotlib.pyplot as plt

fig, ax = plt.subplots()

ax.hist(team_positions)
ax.axvline(x=5, color='firebrick')
ax.axvline(x=np.mean(team_positions), color='orange')






