# 🚀 Quick Start Guide

Get your Ransomware Pre-Detection System up and running in 5 minutes!

## Prerequisites Check

```bash
# Check Python version (need 3.8+)
python3 --version

# Check Node version (need 16+)
node --version
npm --version
```

## Step 1: Backend Setup (2 minutes)

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Start the backend server
python main.py
```

✅ Backend should now be running at `http://localhost:8000`

Test it: Open http://localhost:8000 in your browser - you should see:
```json
{"message": "Ransomware Pre-Detection API", "status": "running"}
```

## Step 2: Frontend Setup (2 minutes)

Open a NEW terminal window:

```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Start the development server
npm run dev
```

✅ Frontend should now be running at `http://localhost:3000`

## Step 3: Using the System (1 minute)

1. Open your browser to `http://localhost:3000`
2. Click **"▶️ Start Monitoring"**
3. Click **"📁 Upload File"** to add test files
4. Watch the real-time metrics!

## Step 4: Test Detection

Run the attack simulator in a THIRD terminal:

```bash
# From the project root
python simulate_attack.py
```

Select option 6 for a full demo, or try individual attacks.

## Common Issues

### Port Already in Use

**Backend (Port 8000)**:
```bash
# Linux/Mac
lsof -i :8000
kill -9 <PID>

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Frontend (Port 3000)**:
```bash
# Linux/Mac
lsof -i :3000
kill -9 <PID>

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### Python Dependencies Fail

Use a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Frontend Won't Start

Clear npm cache and reinstall:
```bash
rm -rf node_modules package-lock.json
npm install
```

## Quick Commands Reference

### Backend
```bash
cd backend
python main.py              # Start server
pip install -r requirements.txt  # Install deps
```

### Frontend
```bash
cd frontend
npm run dev                 # Start dev server
npm run build              # Build for production
npm run preview            # Preview production build
```

### Testing
```bash
python simulate_attack.py   # Run attack simulator
```

## What to Expect

### Normal Operation
- Risk score: 0-30
- Event rate: < 2/s
- Entropy change: < 0.5
- Status: 🟢 Green

### Suspicious Activity
- Risk score: 30-60
- Event rate: 2-5/s
- Entropy change: 0.5-2.0
- Status: 🟡 Yellow

### Critical Alert
- Risk score: 60-100
- Event rate: > 5/s
- Entropy change: > 2.0
- Status: 🔴 Red

## Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Experiment with the configuration panel
3. Try different attack simulations
4. Monitor the real-time charts
5. Review the alert logs

## Video Demo Script

Want to show this to your professor? Here's a 3-minute demo:

1. **[0:00-0:30]** Show the dashboard with monitoring stopped
   - Explain the architecture briefly
   - Point out the different components

2. **[0:30-1:00]** Start monitoring and upload normal files
   - Show low entropy values in the file table
   - Point out low risk scores on the chart

3. **[1:00-2:00]** Run the fast encryption attack
   - Run `python simulate_attack.py` → option 3
   - Watch the charts spike in real-time
   - Show the alerts appearing

4. **[2:00-2:30]** Explain the detection logic
   - High event rate detection
   - Entropy change detection
   - Combined risk scoring

5. **[2:30-3:00]** Show configuration and customization
   - Adjust thresholds in real-time
   - Demonstrate the API endpoints
   - Mention future enhancements

## Support

If you run into issues:
1. Check the terminal output for errors
2. Verify all prerequisites are met
3. Try the troubleshooting steps in the full README
4. Ensure ports 3000 and 8000 are available

---

Happy detecting! 🛡️
