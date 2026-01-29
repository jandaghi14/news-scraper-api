# News Scraper API

A Flask-based REST API that scrapes news articles from Persian news websites, stores them in a SQLite database, and provides endpoints to retrieve the data.

## Features

- ✅ Async web scraping with aiohttp and BeautifulSoup
- ✅ Exponential backoff retry logic for failed requests
- ✅ SQLite database storage with duplicate prevention
- ✅ RESTful API with API key authentication
- ✅ Comprehensive test suite (18 tests, 100% passing)
- ✅ Support for single page and multiple page scraping

## Tech Stack

- **Python 3.14**
- **Flask** - Web framework
- **aiohttp** - Async HTTP client
- **BeautifulSoup4** - HTML parsing
- **SQLite** - Database
- **pytest** - Testing framework

## Installation

1. Clone the repository:
```bash
git clone https://github.com/jandaghi14/news-scraper-api.git
cd news-scraper-api
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Run the API:
```bash
python app_flask.py
```

The API will run on `http://127.0.0.1:5000`

### API Endpoints:

**Authentication**: All endpoints (except `/req`) require `X-API-Key` header.

Valid API keys: `abc123`, `xyz789`

#### 1. Welcome Endpoint
```bash
GET /req
```

#### 2. Scrape Single Page
```bash
POST /req/page/<page_number>
Headers: X-API-Key: abc123
```

#### 3. Scrape Multiple Pages
```bash
POST /req/pages/<number_of_pages>
Headers: X-API-Key: abc123
```

#### 4. Show All Scraped News
```bash
GET /show_all
Headers: X-API-Key: abc123
```

#### 5. Delete All Data
```bash
GET /delete/all
Headers: X-API-Key: abc123
```

## Project Structure
```
news-scraper-api/
├── app_flask.py          # Flask API routes
├── scraper.py            # Async scraping logic
├── database.py           # SQLite database operations
├── test_app.py           # Test suite
├── requirements.txt      # Dependencies
├── .gitignore           # Git ignore file
└── README.md            # Documentation
```

## Testing

Run all tests:
```bash
pytest test_app.py -v
```

Run with coverage:
```bash
pytest test_app.py -v --cov
```

## Features Highlights

### Async Scraping
- Concurrent scraping of multiple pages
- Automatic retry with exponential backoff (3 attempts)
- User-Agent headers to avoid blocks

### Database
- Automatic duplicate prevention (unique URLs)
- Timestamp tracking for all entries
- Clean separation of concerns

### API Security
- API key authentication
- Environment-based database configuration for testing

## Development

This project was built as part of a Python learning journey, focusing on:
- Async programming with asyncio/aiohttp
- Web scraping with BeautifulSoup
- RESTful API design with Flask
- Test-driven development with pytest
- Error handling and retry logic

## Author

**Ali Jandaghi**
- GitHub: [@jandaghi14](https://github.com/jandaghi14)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/ali-jandaghi-9a3188b1)

## License

This project is open source and available under the MIT License.