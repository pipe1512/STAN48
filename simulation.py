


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



#%% GATHERING DATA

from league_class import League
from team_class import Team


n_simulations = 200
n_teams = 10

# Create Teams
team_names = [f'team_{i+1}' for i in range(n_teams)]
team_strengths = [3-0.2*i for i in range(n_teams)]
teams = []
for name, strength in zip(team_names, team_strengths):
    teams.append(Team(name=name, strength=strength))


team_positions = []
antith_positions = []
positions_A = []
positions_B = []
for i in range(n_simulations):
    if i % 10 == 0:
        print(f'Running simulation {i+1}/{n_simulations}...')


    # Create league
    league = League()

    # Creating teams and appending them to league 
    for team in teams:
        league.add_team(team)

    # Simulating and storing info
    league.simulate_season()
    table = league.create_table()
    pos = table.index[table['name'] == 'team_5'][0] + 1
    team_positions.append(pos)



    # Antithetic Simulation
    table_A, table_B = league.antithetic_simulate_season()
    pos_A = table_A.index[table_A['name'] == 'team_5'][0] + 1
    pos_B = table_B.index[table_B['name'] == 'team_5'][0] + 1
    antith_pos = (pos_A + pos_B) / 2
    antith_positions.append(antith_pos)
    positions_A.append(pos_A)
    positions_B.append(pos_B)

    del team, table


#%% PLOTTING NORMAL MONTE CARLO

import numpy as np
import matplotlib.pyplot as plt


data = np.array(team_positions)

fig, ax = plt.subplots()

ax.hist(data)
ax.axvline(x=5, color='firebrick')
ax.axvline(x=np.mean(data), color='orange')

estimate = np.mean(data)
std = np.std(data)
variance = std**2

print(f'Estimate: {round(estimate, 4)}')
print(f'Variance: {round(variance, 3)}')



print('Done!')



#%% SCATTERPLOT

import scipy



slope, intercept, r_value, p_value, std_err = scipy.stats.linregress(positions_A, positions_B)


fig, ax = plt.subplots()


ax.scatter(positions_A, positions_B)


x = np.linspace(1, 10, 100)
y = intercept + slope*x

ax.plot(x, y, color='firebrick', label=f'r={round(r_value, 2)}')

ax.legend()






