from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class Team(Base):
    __tablename__ = 'teams'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    short_name = Column(String(10))
    tla = Column(String(3))
    crest = Column(String(500))
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    home_matches = relationship("Match", foreign_keys="Match.home_team_id", back_populates="home_team")
    away_matches = relationship("Match", foreign_keys="Match.away_team_id", back_populates="away_team")


class Match(Base):
    __tablename__ = 'matches'
    
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, unique=True)
    competition = Column(String(100))
    matchday = Column(String(50))
    utc_date = Column(DateTime)
    status = Column(String(20))
    home_team_id = Column(Integer, ForeignKey('teams.id'))
    away_team_id = Column(Integer, ForeignKey('teams.id'))
    home_score = Column(Integer)
    away_score = Column(Integer)
    half_time_home = Column(Integer)
    half_time_away = Column(Integer)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    home_team = relationship("Team", foreign_keys=[home_team_id], back_populates="home_matches")
    away_team = relationship("Team", foreign_keys=[away_team_id], back_populates="away_matches")


class Standing(Base):
    __tablename__ = 'standings'
    
    id = Column(Integer, primary_key=True)
    position = Column(Integer, nullable=False)
    team_id = Column(Integer, ForeignKey('teams.id'))
    team_name = Column(String(100))
    played_games = Column(Integer)
    won = Column(Integer)
    draw = Column(Integer)
    lost = Column(Integer)
    points = Column(Integer)
    goals_for = Column(Integer)
    goals_against = Column(Integer)
    goal_difference = Column(Integer)
    competition = Column(String(50))
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    team = relationship("Team")


engine = create_engine('sqlite:///football.db', echo=False)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()