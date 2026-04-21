import httpx
from dotenv import load_dotenv
import os
from datetime import datetime
from sqlalchemy.orm import Session
from database import Team, Match, Standing, init_db

load_dotenv()

FOOTBALL_DATA_API_KEY = os.getenv('FOOTBALL_DATA_API_KEY')
BASE_URL = 'https://api.football-data.org/v4'

headers = {
    'X-Auth-Token': FOOTBALL_DATA_API_KEY
}


def get_competitions():
    url = f'{BASE_URL}/competitions'
    with httpx.Client(headers=headers) as client:
        response = client.get(url)
        return response.json()


def fetch_standings(competition_id: int = 2021):
    url = f'{BASE_URL}/competitions/{competition_id}/standings'
    with httpx.Client(headers=headers) as client:
        response = client.get(url)
        return response.json()


def fetch_matches(competition_id: int = 2021, matchday: int | None = None):
    url = f'{BASE_URL}/competitions/{competition_id}/matches'
    params = {'status': 'FINISHED', 'limit': 100}
    if matchday:
        params['matchday'] = matchday
    with httpx.Client(headers=headers) as client:
        response = client.get(url, params=params)
        return response.json()


def store_standings(data: dict, db: Session):
    db.query(Standing).delete()
    
    for table in data.get('standings', []):
        if table.get('type') == 'TOTAL':
            for entry in table.get('table', []):
                team_data = entry.get('team', {})
                team_name = team_data.get('name')
                
                existing_team = db.query(Team).filter(Team.name == team_name).first()
                if not existing_team:
                    team = Team(
                        id=team_data.get('id'),
                        name=team_name,
                        short_name=team_data.get('shortName'),
                        tla=team_data.get('tla'),
                        crest=team_data.get('crest')
                    )
                    db.add(team)
                else:
                    team_id = existing_team.id
                
                standing = Standing(
                    position=entry.get('position'),
                    team_id=team_data.get('id'),
                    team_name=team_name,
                    played_games=entry.get('playedGames'),
                    won=entry.get('won'),
                    draw=entry.get('draw'),
                    lost=entry.get('lost'),
                    points=entry.get('points'),
                    goals_for=entry.get('goalsFor'),
                    goals_against=entry.get('goalsAgainst'),
                    goal_difference=entry.get('goalDifference'),
                    competition=data.get('competition', {}).get('code'),
                    updated_at=datetime.utcnow()
                )
                db.add(standing)
    
    db.commit()


def store_matches(data: dict, db: Session):
    matches_data = data.get('matches', [])
    if not matches_data:
        return
    
    db.query(Match).delete()
    db.commit()
    
    for match_data in matches_data:
        try:
            home_team_data = match_data.get('homeTeam', {})
            away_team_data = match_data.get('awayTeam', {})
            
            if not home_team_data or not away_team_data:
                continue
            
            home_team_name = home_team_data.get('name')
            away_team_name = away_team_data.get('name')
            
            home_team = db.query(Team).filter(Team.name == home_team_name).first()
            if not home_team:
                home_team = Team(
                    name=home_team_name,
                    short_name=home_team_data.get('shortName'),
                    tla=home_team_data.get('tla'),
                    crest=home_team_data.get('crest')
                )
                db.add(home_team)
                db.flush()
            
            away_team = db.query(Team).filter(Team.name == away_team_name).first()
            if not away_team:
                away_team = Team(
                    name=away_team_name,
                    short_name=away_team_data.get('shortName'),
                    tla=away_team_data.get('tla'),
                    crest=away_team_data.get('crest')
                )
                db.add(away_team)
                db.flush()
            
            utc_date_str = match_data.get('utcDate')
            if utc_date_str:
                utc_date = datetime.fromisoformat(utc_date_str.replace('Z', '+00:00'))
            else:
                utc_date = None
            
            score = match_data.get('score', {})
            half_time = score.get('halfTime', {})
            
            match = Match(
                match_id=match_data.get('id'),
                competition=match_data.get('competition', {}).get('name'),
                matchday=match_data.get('matchday'),
                utc_date=utc_date,
                status=match_data.get('status'),
                home_team_id=home_team.id if home_team else None,
                away_team_id=away_team.id if away_team else None,
                home_score=score.get('fullTime', {}).get('home'),
                away_score=score.get('fullTime', {}).get('away'),
                half_time_home=half_time.get('home'),
                half_time_away=half_time.get('away'),
                updated_at=datetime.utcnow()
            )
            db.add(match)
        except Exception as e:
            print(f"Error storing match: {e}")
            continue
    
    db.commit()
    
    db.commit()


def get_standings_from_db(db: Session):
    return db.query(Standing).order_by(Standing.position).all()


def get_matches_from_db(db: Session, limit: int = 10):
    return db.query(Match).order_by(Match.utc_date.desc()).limit(limit).all()