# 🛡️ Ransomware Pre-Detection System

A real-time file monitoring system that detects ransomware-like activity **before** encryption occurs using entropy analysis and behavioral detection.

## 🎯 Features

- **Real-time Monitoring**: Continuous file system monitoring with sub-second polling
- **Entropy Analysis**: Mathematical detection of encryption patterns
- **Behavioral Detection**: Monitors file creation/modification rates
- **Live Dashboard**: Beautiful React-based web interface with real-time charts
- **WebSocket Updates**: Instant alerts and metric updates
- **Configurable Thresholds**: Adjust sensitivity and detection parameters
- **Alert System**: Browser notifications for high-risk events
- **Historical Tracking**: View detection history and alert logs

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **FastAPI**: High-performance REST API
- **WebSocket**: Real-time bidirectional communication
- **Entropy Engine**: Shannon entropy calculation on file contents
- **Intent Engine**: Risk scoring algorithm combining rate + entropy
- **Directory Monitor**: File system event tracking with sliding window analysis

### Frontend (React + Recharts)
- **React**: Modern UI framework
- **Recharts**: Interactive data visualization
- **Tailwind CSS**: Beautiful, responsive styling
- **WebSocket Client**: Real-time metric updates
- **File Management**: Upload, monitor, and delete files

## 📊 How It Works

### Detection Algorithm

1. **File Monitoring**: Tracks all file modifications, creations, and deletions
2. **Event Rate Calculation**: Measures file operations per second (smoothed with EMA)
3. **Entropy Analysis**: Calculates Shannon entropy of file contents (0-8 bits)
   - Low entropy (<4): Plain text, structured data
   - Medium entropy (4-6): Compressed files, images
   - High entropy (>7): Encrypted or random data
4. **Risk Scoring**: Combines event rate and entropy change into 0-100 risk score
5. **Alert Triggering**: Raises alerts when risk exceeds configured threshold

### Risk Formula

```
risk = (W_rate × rate_component) + (W_entropy × entropy_component)

where:
  rate_component = clamp(event_rate / RATE_SCALE, 0, 1)
  entropy_component = clamp(entropy_change / 1.0, 0, 1)
  W_rate = 0.6 (weight for rate)
  W_entropy = 0.4 (weight for entropy)
```

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the backend server
python main.py
```

The backend will start on `http://localhost:8000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will start on `http://localhost:3000`

## 📖 Usage Guide

### Starting the System

1. **Launch Backend**: Run `python main.py` in the backend directory
2. **Launch Frontend**: Run `npm run dev` in the frontend directory
3. **Open Browser**: Navigate to `http://localhost:3000`

### Using the Dashboard

#### 1. Start Monitoring
- Click the **"▶️ Start Monitoring"** button
- The system will begin monitoring the `monitored_files` directory
- Status indicator will turn green 🟢

#### 2. Upload Test Files
- Click **"📁 Upload File"** to add files to the monitored directory
- Upload various file types to test detection:
  - Plain text files (low entropy)
  - Images/compressed files (medium entropy)
  - Encrypted files (high entropy)

#### 3. Simulate Ransomware Attack
You can simulate ransomware behavior by:
- Rapidly creating/modifying many files
- Replacing files with encrypted versions
- Using the included `simulate_attack.py` script from your original repo

#### 4. Monitor Metrics
Watch the real-time charts for:
- **Risk Score**: Overall threat level (0-100)
- **Event Rate**: File operations per second
- **Entropy Change**: Sum of entropy differences

#### 5. Review Alerts
- Alerts appear when risk exceeds threshold
- Check the alerts panel for detailed information
- Enable browser notifications for instant alerts

### Configuration

Adjust detection parameters in the Configuration panel:

- **Window Size**: Sliding window for event rate calculation (seconds)
- **EMA Alpha**: Smoothing factor for event rate (0-1)
- **Poll Interval**: How often to check for changes (seconds)
- **Risk Threshold**: Minimum risk score to trigger alerts (0-100)

## 🔧 API Endpoints

### Status & Control
- `GET /status` - Get system status
- `POST /monitoring/start` - Start monitoring
- `POST /monitoring/stop` - Stop monitoring
- `POST /reset` - Reset entire system

### Configuration
- `GET /config` - Get current configuration
- `PUT /config` - Update configuration

### File Management
- `GET /files` - List all monitored files
- `POST /files/upload` - Upload a new file
- `DELETE /files/{filename}` - Delete a file

### Data & History
- `GET /history` - Get detection history
- `GET /alerts` - Get alert log

### WebSocket
- `WS /ws` - Real-time updates stream

## 📁 Project Structure

```
ransomware-detector-app/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── entropy_calc.py      # Entropy calculation module
│   ├── monitor.py           # File monitoring module
│   ├── intent_engine.py     # Risk scoring module
│   ├── requirements.txt     # Python dependencies
│   └── monitored_files/     # Directory being monitored
│
└── frontend/
    ├── src/
    │   ├── App.jsx          # Main React component
    │   ├── main.jsx         # React entry point
    │   └── index.css        # Global styles
    ├── index.html           # HTML template
    ├── package.json         # Node dependencies
    ├── vite.config.js       # Vite configuration
    ├── tailwind.config.js   # Tailwind configuration
    └── postcss.config.js    # PostCSS configuration
```

## 🎓 Educational Value

This project demonstrates:

### Cybersecurity Concepts
- **Entropy Analysis**: Using information theory for threat detection
- **Behavioral Analysis**: Detecting anomalous patterns
- **Pre-encryption Detection**: Stopping attacks before damage occurs
- **False Positive Management**: Balancing sensitivity vs. specificity

### Software Engineering
- **Full-Stack Development**: Python backend + React frontend
- **Real-Time Communication**: WebSocket implementation
- **API Design**: RESTful endpoints with FastAPI
- **Data Visualization**: Interactive charts with Recharts
- **Modern UI/UX**: Responsive design with Tailwind CSS

### Algorithms & Math
- **Shannon Entropy**: Information theory application
- **Exponential Moving Average (EMA)**: Time-series smoothing
- **Sliding Window Analysis**: Event rate calculation
- **Weighted Scoring**: Multi-factor risk assessment

## ⚙️ Advanced Configuration

### Environment Variables (Backend)

```bash
# Intent engine parameters
export INTENT_RATE_SCALE=10.0    # Events/sec for full rate signal
export INTENT_W_RATE=0.6         # Weight for rate component
export INTENT_W_ENTROPY=0.4      # Weight for entropy component
```

### Tuning for Different Environments

**High-sensitivity (paranoid mode)**:
- Risk threshold: 30
- EMA alpha: 0.8
- Window size: 0.3s

**Balanced (recommended)**:
- Risk threshold: 50
- EMA alpha: 0.7
- Window size: 0.5s

**Low-sensitivity (reduce false positives)**:
- Risk threshold: 70
- EMA alpha: 0.5
- Window size: 1.0s

## 🧪 Testing

### Manual Testing
1. Upload normal files → observe low entropy
2. Upload encrypted files → observe high entropy
3. Rapidly create files → observe high event rate
4. Combine both → trigger alerts

### Automated Testing
Use the `simulate_attack.py` script from your original repo to create a controlled test scenario.

## 🐛 Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Verify Python dependencies are installed
- Ensure you're in the correct directory

### Frontend can't connect
- Verify backend is running on port 8000
- Check CORS settings in `main.py`
- Ensure WebSocket connection is not blocked

### No alerts triggering
- Lower the risk threshold
- Increase EMA alpha for faster response
- Check if monitoring is actually started
- Verify files are in `monitored_files` directory

## 🎯 Future Enhancements

- [ ] Machine learning-based detection
- [ ] Process monitoring (not just files)
- [ ] Network activity correlation
- [ ] Automatic file backup/recovery
- [ ] Multi-directory monitoring
- [ ] Custom alert actions (email, SMS, etc.)
- [ ] Historical data persistence (database)
- [ ] User authentication & multi-tenant support

## 📝 License

Apache-2.0 License - see original repository

## 🙏 Acknowledgments

Built upon the excellent foundation from [Abhiram-20-max/ransomware-pre-detection](https://github.com/Abhiram-20-max/ransomware-pre-detection)

## 📬 Contact

For questions or improvements, please open an issue on GitHub!

---

**⚠️ Educational Purpose Only**: This system is designed for learning and research. In production environments, use established enterprise security solutions.
