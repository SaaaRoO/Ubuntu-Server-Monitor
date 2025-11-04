# Ubuntu Server Monitor API

A high-performance FastAPI application for monitoring Ubuntu server information and metrics. Designed with best practices for production use, including proper code structure, caching, and comprehensive documentation.

## Features

### Host Information
- Hostname
- OS Version
- CPU Information (model, count, cores per CPU)
- Physical Memory Size
- Management IP
- Host IP
- Network Interfaces
- Power Status

### System Metrics (Ready for UI Graphing)
- CPU Utilization (overall and per-core)
- Memory Utilization
- Network TX/RX (bytes and rates)
- CPU Ready Time
- IOPS (Read/Write/Total)

## Architecture

### Project Structure
```
interview_task/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration settings
│   ├── models/                 # Pydantic models
│   │   ├── host.py
│   │   └── metrics.py
│   ├── services/               # Business logic
│   │   ├── system_info.py
│   │   └── metrics_collector.py
│   ├── api/                    # API endpoints
│   │   └── v1/
│   │       ├── host.py
│   │       └── metrics.py
│   └── utils/                  # Utilities
│       └── cache.py
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

### Prerequisites
- Python 3.9+
- Ubuntu Server (or any Linux system with psutil support)
- pip

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/SaaaRoO/Ubuntu-Server-Monitor
   cd interview_task
   ```

2. **Create virtual environment**
   ```bash
   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   
   # Windows PowerShell
   python -m venv venv
   venv\Scripts\Activate.ps1
   
   # Windows CMD
   python -m venv venv
   venv\Scripts\activate.bat
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment** (optional)
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

## Running the Application

### Development Mode
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```


The API will be available at:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Host Information

#### `GET /api/v1/host/details`
Get comprehensive host information.

**Response:**
```json
{
  "hostname": "ubuntu-server",
  "version": "22.04.3 LTS",
  "cpu": {
    "model": "Intel Core i7-8700K",
    "count": 1,
    "cores_per_cpu": 6,
    "total_cores": 6
  },
  "memory_size_gb": 16.0,
  "management_ip": "192.168.1.100",
  "host_ip": "192.168.1.101",
  "network_interfaces": [
    {
      "name": "eth0",
      "ip_address": "192.168.1.101",
      "netmask": "255.255.255.0",
      "mac_address": "00:11:22:33:44:55",
      "is_up": true
    }
  ],
  "power_status": "Running",
  "timestamp": "2024-01-01T12:00:00"
}
```

#### `GET /api/v1/host/hostname`
Get system hostname.

#### `GET /api/v1/host/version`
Get OS version.

### Metrics

#### `GET /api/v1/metrics/system`
Get current system metrics.

**Response:**
```json
{
  "cpu": {
    "utilization_percent": 45.5,
    "per_core_utilization": [45.0, 46.0, 44.0, 47.0],
    "ready_time": 0.1
  },
  "memory": {
    "total_gb": 16.0,
    "used_gb": 8.5,
    "available_gb": 7.5,
    "utilization_percent": 53.125
  },
  "network": {
    "tx_bytes": 1024000,
    "rx_bytes": 2048000,
    "tx_rate": 51200.0,
    "rx_rate": 102400.0
  },
  "iops": {
    "read_iops": 150.5,
    "write_iops": 75.2,
    "total_iops": 225.7
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

#### `GET /api/v1/metrics/history`
Get historical metrics data for graphing (last 100 data points).

**Response:**
```json
{
  "timestamps": ["2024-01-01T12:00:00", ...],
  "cpu_utilization": [45.5, 46.0, ...],
  "memory_utilization": [53.125, 54.0, ...],
  "network_tx": [1024000, 1025000, ...],
  "network_rx": [2048000, 2049000, ...],
  "cpu_ready_time": [0.1, 0.15, ...],
  "iops": [225.7, 230.0, ...]
}
```

#### Individual Metrics Endpoints
- `GET /api/v1/metrics/cpu` - CPU metrics only
- `GET /api/v1/metrics/memory` - Memory metrics only
- `GET /api/v1/metrics/network` - Network metrics only
- `GET /api/v1/metrics/iops` - IOPS metrics only

### Health Check

#### `GET /health`
Health check endpoint.

## Performance Optimizations

### Caching Strategy
- **Host Information**: Cached for 30-60 seconds (static data)
- **Metrics**: Collected in real-time with minimal caching (2 seconds)
- **History**: Maintained in-memory with rolling window (100 data points)

### Async/Await
- All service methods are async for better concurrency
- Non-blocking I/O operations
- Efficient resource utilization

### Data Collection
- Metrics collected efficiently using `psutil`
- Minimal overhead on system resources
- Historical data stored in memory with fixed-size deque

## Frontend Integration

The API responses are designed to be consumed directly by frontend graphing libraries:

### Example: Chart.js Integration

```javascript
// Fetch metrics history
const response = await fetch('http://localhost:8000/api/v1/metrics/history');
const data = await response.json();

// Create chart
const chart = new Chart(ctx, {
  type: 'line',
  data: {
    labels: data.timestamps,
    datasets: [
      {
        label: 'CPU Utilization %',
        data: data.cpu_utilization,
        borderColor: 'rgb(75, 192, 192)',
      },
      {
        label: 'Memory Utilization %',
        data: data.memory_utilization,
        borderColor: 'rgb(255, 99, 132)',
      }
    ]
  }
});
```

### Example: Real-time Updates

```javascript
// Poll for updates every 2 seconds
setInterval(async () => {
  const response = await fetch('http://localhost:8000/api/v1/metrics/system');
  const metrics = await response.json();
  
  // Update charts
  updateCPUChart(metrics.cpu.utilization_percent);
  updateMemoryChart(metrics.memory.utilization_percent);
  updateNetworkChart(metrics.network.tx_rate, metrics.network.rx_rate);
  updateIOPSChart(metrics.iops.total_iops);
}, 2000);
```

## Best Practices Implemented

### Code Structure
- ✅ Separation of concerns (models, services, API)
- ✅ Modular design with clear responsibilities
- ✅ Versioned API endpoints (`/api/v1/`)
- ✅ Type hints throughout
- ✅ Pydantic models for validation

### Performance
- ✅ Async/await for non-blocking operations
- ✅ Intelligent caching with TTL
- ✅ Efficient data structures (deque for history)
- ✅ Minimal external dependencies

### Documentation
- ✅ Comprehensive README
- ✅ API documentation via FastAPI/Swagger
- ✅ Type hints and docstrings
- ✅ Example responses

### Security
- ✅ CORS configuration
- ✅ Input validation via Pydantic
- ✅ Error handling
- ✅ Environment-based configuration

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Code Quality
```bash
# Install linting tools
pip install black flake8 mypy

# Format code
black app/

# Lint
flake8 app/

# Type check
mypy app/
```

## Production Deployment

### Using Gunicorn with Uvicorn Workers
```bash
pip install gunicorn

gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables
- `APP_NAME`: Application name
- `APP_VERSION`: Application version
- `DEBUG`: Debug mode (True/False)
- `CACHE_TTL`: Cache TTL in seconds
- `METRICS_CACHE_TTL`: Metrics cache TTL in seconds
- `API_V1_PREFIX`: API prefix path

## Troubleshooting

### Common Issues

1. **Permission Errors**: Ensure the application has read access to `/proc/cpuinfo` and system stats
2. **Missing Dependencies**: Run `pip install -r requirements.txt`
3. **Port Already in Use**: Change port in `uvicorn` command or `.env`

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues and questions, please open an issue on the repository.

