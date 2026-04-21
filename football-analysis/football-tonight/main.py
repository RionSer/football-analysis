from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from database import get_db, init_db, Standing, Match, Team
from football_api import fetch_standings, fetch_matches, store_standings, store_matches, get_standings_from_db, get_matches_from_db
from gemini_client import generate_summary
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Football Tonight")

init_db()


@app.get("/")
def root():
    html_path = os.path.join(os.path.dirname(__file__), 'index.html')
    with open(html_path, 'r') as f:
        return HTMLResponse(content=f.read())


@app.get("/standings")
def get_standings(db: Session = Depends(get_db)):
    try:
        data = fetch_standings(2021)
        store_standings(data, db)
    except Exception as e:
        pass
    
    standings = get_standings_from_db(db)
    return [
        {
            "position": s.position,
            "team": s.team_name,
            "played": s.played_games,
            "won": s.won,
            "draw": s.draw,
            "lost": s.lost,
            "points": s.points,
            "goals_for": s.goals_for,
            "goals_against": s.goals_against,
            "goal_difference": s.goal_difference
        }
        for s in standings
    ]


@app.get("/matches")
def get_matches(limit: int = 10, db: Session = Depends(get_db)):
    try:
        data = fetch_matches(2021)
        store_matches(data, db)
    except Exception as e:
        print(f"Error fetching matches: {e}")
    
    matches = get_matches_from_db(db, limit)
    result = []
    for m in matches:
        home_team = db.query(Team).filter(Team.id == m.home_team_id).first() if m.home_team_id else None
        away_team = db.query(Team).filter(Team.id == m.away_team_id).first() if m.away_team_id else None
        result.append({
            "id": m.match_id,
            "competition": m.competition,
            "matchday": m.matchday,
            "utc_date": m.utc_date.isoformat() if m.utc_date else None,
            "status": m.status,
            "home_team": home_team.short_name if home_team else None,
            "away_team": away_team.short_name if away_team else None,
            "home_score": m.home_score,
            "away_score": m.away_score
        })
    return result


@app.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    standings = get_standings_from_db(db)
    
    if not standings:
        raise HTTPException(status_code=404, detail="No standings data available")
    
    standings_text = "\n".join([
        f"{s.position}. {s.team_name}: {s.played_games} played, {s.won}W-{s.draw}D-{s.lost}L, {s.points} points, GF:{s.goals_for} GA:{s.goals_against} GD:{s.goal_difference}"
        for s in standings[:20]
    ])
    
    try:
        summary = generate_summary(standings_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")
    
    return {"summary": summary}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)