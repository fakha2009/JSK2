# JYSK System

A comprehensive backend system for JYSK with modules for price monitoring, warehouse management, and delivery calculation.

## Features

- **Price Monitoring**: Track and compare prices with competitors
- **Warehouse Management**: Manage inventory and stock levels
- **Delivery Calculator**: Calculate delivery costs based on various factors
- **RESTful API**: Built with FastAPI for high performance
- **Asynchronous**: Utilizes async/await for better performance
- **Docker Support**: Easy containerization with Docker
- **PostgreSQL**: Robust relational database
- **Redis**: Caching and task queue

## Prerequisites

- Docker and Docker Compose
- Python 3.11+
- Node.js (for frontend development)

## Getting Started

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd jysk_system
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Access the services**
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/api/docs
   - PGAdmin: http://localhost:5050
   - Redis Commander: http://localhost:8081

## Development

### Setup Development Environment

1. **Install Python dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run the development server**
   ```bash
   uvicorn jysk_system.main:app --reload
   ```

### Running Tests

```bash
pytest
```

### Database Migrations

1. **Create a new migration**
   ```bash
   alembic revision --autogenerate -m "Your migration message"
   ```

2. **Apply migrations**
   ```bash
   alembic upgrade head
   ```

## Project Structure

```
jysk_system/
├── core/                    # Core functionality
│   ├── config.py           # Application configuration
│   ├── database.py         # Database connection
│   └── models.py           # Database models
├── price_monitor/          # Price monitoring module
├── warehouse/              # Warehouse management module
├── delivery/               # Delivery calculation module
├── tests/                  # Test files
├── alembic/                # Database migrations
├── storage/                # File storage
├── .env.example            # Example environment variables
├── docker-compose.yml      # Docker Compose configuration
├── Dockerfile              # Docker configuration
└── README.md               # This file
```

## API Documentation

API documentation is available at `/api/docs` when the application is running.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Alembic](https://alembic.sqlalchemy.org/)
- [Docker](https://www.docker.com/)
