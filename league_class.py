import pandas as pd
import numpy as np

from team_class import Team


class League:

    def __init__(self) -> None:
        self.teams: list[Team] = []
        self.table = pd.DataFrame()
        self.history = pd.DataFrame()
        self.matchweek = 0

    def add_team(self, team: Team):
        if any(t.name == team.name for t in self.teams):
            raise NameError("Cannot have two teams with the same name!")

        self.teams.append(team)

    def simulate_match(self, home_team: Team, away_team: Team):
        home_goals = np.random.poisson(home_team.strength)
        away_goals = np.random.poisson(away_team.strength)
        row = {
            "home_team": home_team.name,
            "away_team": away_team.name,
            "home_goals": home_goals,
            "away_goals": away_goals,
            "matchweek": self.matchweek,
        }
        if self.history.empty:
            self.history = pd.DataFrame([row])
        else:
            self.history = pd.concat([self.history, pd.DataFrame([row])])

    def create_matchweek_pairings(self):
        pairings = []
        taken_teams = []
        for team in self.teams:
            if team in taken_teams:
                continue

            opp: Team = np.random.choice(self.teams)
            if self.history.empty:
                pairings.append((team, opp))
                taken_teams += [team, opp]
                continue

            home_mask = (self.history["home_team"] == team.name) & (
                self.history["away_team"] == opp.name
            )
            away_mask = (self.history["away_team"] == team.name) & (
                self.history["home_team"] == opp.name
            )
            if home_mask.sum() == 0:
                pairings.append((team, opp))
                taken_teams += [team, opp]

            elif away_mask.sum() == 0:
                pairings.append((opp, team))
                taken_teams += [team, opp]

            if len(pairings) == len(self.teams) / 2:
                break

        return pairings

    def simulate_matchweek(self):
        assert len(self.teams) % 2 == 0
        pairings = self.create_matchweek_pairings()
        for home_team, away_team in pairings:
            self.simulate_match(home_team, away_team)
        
        self.matchweek += 1

    def get_table(self):
        rows = []
        for team in self.teams:
            team_mask = (self.history["home_team"] == team.name) | (
                self.history["away_team"] == team.name
            )
            team_matches = self.history[team_mask].copy()
            team_matches["team_goals"] = [
                (
                    row["home_goals"]
                    if row["home_team"] == team.name
                    else row["away_goals"]
                )
                for _, row in team_matches.iterrows()
            ]
            team_matches["opp_goals"] = [
                (
                    row["away_goals"]
                    if row["home_team"] == team.name
                    else row["away_goals"]
                )
                for _, row in team_matches.iterrows()
            ]

            wins = (team_matches["team_goals"] > team_matches["away_goals"]).sum()
            losses = (team_matches["team_goals"] < team_matches["away_goals"]).sum()
            draws = (team_matches["team_goals"] == team_matches["away_goals"]).sum()
            row = {
                "name": team.name,
                "wins": wins,
                "losses": losses,
                "draws": draws,
                'points': wins*3 + draws
            }
            rows.append(row)

        self.table = pd.DataFrame(rows)
        self.table.sort_values('points', ascending=False, inplace=True)
        self.table.reset_index(drop=True, inplace=True)
        return self.table
    
    def reset_table(self):
        self.history = pd.DataFrame()
        self.table = pd.DataFrame()
        self.matchweek = 0

