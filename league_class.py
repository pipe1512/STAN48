import math
import pandas as pd
import numpy as np

from team_class import Team


class League:

    def __init__(self) -> None:
        self.teams: list[Team] = []
        self.table = pd.DataFrame()
        self.history_rows = []
        self.matchweek = 1

    @property
    def schedule(self):
        if hasattr(self, '_schedule'):
            return self._schedule
        
        if len(self.teams) % 2 != 0:
            raise ValueError("Number of teams must be even to create a schedule.")
        
        n_teams = len(self.teams)
        n_matchweeks = (n_teams-1) * 2
        teams = self.teams.copy()

        rows = []
        for i in range(n_matchweeks):
            reverse_side = i >= n_matchweeks / 2

            # Create pairings in matchweek
            for j in range(n_teams // 2):
                t1 = teams[j]
                t2 = teams[-j - 1]
                row = {
                    'home_team' : t1 if reverse_side else t2,
                    'away_team': t2 if reverse_side else t1,
                    'matchweek': i
                }
                rows.append(row)

            # Rotating Teams
            teams = [teams[0]] + [teams[-1]] + teams[1:-1]

        self._schedule = pd.DataFrame(rows)
        return self._schedule 
    

    @staticmethod 
    def inv_poisson(u: float, lam: float) -> int: #Created by ChatGPT
        # returns smallest k with F(k) >= u
        k = 0
        p = math.exp(-lam)
        cdf = p
        while u > cdf:
            k += 1
            p *= lam / k
            cdf += p
        return k


    def add_team(self, team: Team):
        if any(t.name == team.name for t in self.teams):
            raise NameError("Cannot have two teams with the same name!")

        self.teams.append(team)

    def simulate_match(self, home_team: Team, away_team: Team):
        home_goals = np.random.poisson(home_team.strength)
        away_goals = np.random.poisson(away_team.strength)
        self.history_rows.append({
            "home_team": home_team.name,
            "away_team": away_team.name,
            "home_goals": home_goals,
            "away_goals": away_goals,
            "matchweek": self.matchweek,
        })


    def simulate_matchweek(self):
        assert len(self.teams) % 2 == 0
        pairings = self.schedule[ self.schedule['matchweek'] == self.matchweek ]
        for _, row in pairings.iterrows():
            self.simulate_match(row['home_team'], row['away_team'])
        
        self.matchweek += 1

    def simulate_season(self):
        n_matchweeks = 2 * len(self.teams) - 1
        for _ in range(n_matchweeks):
            self.simulate_matchweek()
            

    def create_table(self, history_rows = None):
        if history_rows is None:
            df = pd.DataFrame(self.history_rows)
        else:
            df = pd.DataFrame(history_rows)

        rows = []
        for team in self.teams:
            mask_home = df["home_team"] == team.name
            team_goals = np.where(mask_home, df["home_goals"], df["away_goals"])
            opp_goals  = np.where(mask_home, df["away_goals"], df["home_goals"])
            wins   = (team_goals > opp_goals).sum()
            draws  = (team_goals == opp_goals).sum()
            losses = (team_goals < opp_goals).sum()
            rows.append({"name": team.name, "wins": wins, "draws": draws, "losses": losses,
                        "points": wins*3 + draws})
        self.table = pd.DataFrame(rows).sort_values("points", ascending=False).reset_index(drop=True)
        return self.table
        

    def antithetic_simulate_season(self):
        history_A = []
        history_B = []

        for _, week in self.schedule.iterrows():
            home_team: Team = week['home_team']
            away_team: Team = week['away_team']

            # League A
            u_h = np.random.rand()
            u_a = np.random.rand()
            h_goals = self.inv_poisson(u_h, lam=home_team.strength)
            a_goals = self.inv_poisson(u_a, lam=away_team.strength)
            row_A = {
                "home_team": home_team.name,
                "away_team": away_team.name,
                "home_goals": h_goals,
                "away_goals": a_goals,
                "matchweek": week['matchweek'],
            }
            history_A.append(row_A)

            # League B
            h_goals_b = self.inv_poisson(1-u_h, lam=home_team.strength)
            a_goals_b = self.inv_poisson(1-u_a, lam=away_team.strength)
            row_B = {
                "home_team": home_team.name,
                "away_team": away_team.name,
                "home_goals": h_goals_b,
                "away_goals": a_goals_b,
                "matchweek": week['matchweek'],
            }
            history_B.append(row_B)


        table_A = self.create_table(history_A)
        table_B = self.create_table(history_B)

        return table_A, table_B


