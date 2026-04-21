# Football Tonight

A FastAPI-based web application that displays Premier League standings and recent matches, with AI-powered analysis using Anthropic's Claude.

## Features

- **Standings**: Live Premier League table with position, wins, draws, losses, goals, and points
- **Matches**: Recent match results with scores and status
- **AI Summary**: Generative AI analysis of current standings using Claude

## Tech Stack

- **Backend**: FastAPI + SQLAlchemy (SQLite)
- **Frontend**: Vanilla HTML/CSS/JS with dark football theme
- **APIs**: football-data.org, Anthropic Claude

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Edit `.env` file with your API keys:

```
FOOTBALL_DATA_API_KEY=your_football_data_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

Get your free API key at: https://www.football-data.org/client/register

Get your Anthropic API key at: https://console.anthropic.com/

### 3. Run the Application

```bash
python main.py
```

The app will be available at `http://localhost:8000`

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /standings` | Premier League standings |
| `GET /matches` | Recent matches (default: 10) |
| `GET /summary` | AI-generated standings analysis |

## Project Structure

```
football-tonight/
├── main.py              # FastAPI application
├── database.py         # SQLAlchemy models
├── football_api.py    # Football Data API client
├── anthropic_client.py # Anthropic API client
├── index.html         # Frontend
├── requirements.txt   # Dependencies
├── .env               # Environment variables
└── README.md          # This file
```

## License

MIT