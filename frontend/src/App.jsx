import React, { useState, useEffect, useRef } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, AreaChart, Area } from 'recharts';
import { Camera } from 'lucide-react';

const API_URL = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000/ws';

function App() {
  const [status, setStatus] = useState(null);
  const [monitoring, setMonitoring] = useState(false);
  const [chartData, setChartData] = useState([]);
  const [files, setFiles] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [currentMetrics, setCurrentMetrics] = useState(null);
  const [config, setConfig] = useState({
    window_seconds: 0.5,
    ema_alpha: 0.7,
    poll_interval: 0.1,
    risk_threshold: 50
  });
  const wsRef = useRef(null);

  useEffect(() => {
    fetchStatus();
    fetchFiles();
    fetchAlerts();
    fetchConfig();
    const interval = setInterval(() => {
      fetchStatus();
      fetchFiles();
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (monitoring) {
      connectWebSocket();
    } else {
      disconnectWebSocket();
    }
    return () => disconnectWebSocket();
  }, [monitoring]);

  const connectWebSocket = () => {
    wsRef.current = new WebSocket(WS_URL);
    
    wsRef.current.onopen = () => {
      console.log('WebSocket connected');
    };

    wsRef.current.onmessage = (event) => {
      const message = JSON.parse(event.data);
      
      if (message.type === 'update') {
        const data = message.data;
        setCurrentMetrics(data);
        setChartData(prev => {
          const newData = [...prev, {
            time: new Date(data.timestamp).toLocaleTimeString(),
            risk: data.risk,
            rate: data.rate_ema,
            entropy: data.entropy_change
          }];
          return newData.slice(-50); // Keep last 50 points
        });
      } else if (message.type === 'alert') {
        setAlerts(prev => [message.data, ...prev].slice(0, 20));
        showNotification(message.data);
      }
    };

    wsRef.current.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    wsRef.current.onclose = () => {
      console.log('WebSocket disconnected');
    };
  };

  const disconnectWebSocket = () => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
  };

  const showNotification = (alert) => {
    if ('Notification' in window && Notification.permission === 'granted') {
      new Notification('⚠️ Ransomware Alert!', {
        body: alert.message,
        icon: '🚨'
      });
    }
  };

  const fetchStatus = async () => {
    try {
      const res = await fetch(`${API_URL}/status`);
      const data = await res.json();
      setStatus(data);
      setMonitoring(data.active);
    } catch (error) {
      console.error('Error fetching status:', error);
    }
  };

  const fetchFiles = async () => {
    try {
      const res = await fetch(`${API_URL}/files`);
      const data = await res.json();
      setFiles(data);
    } catch (error) {
      console.error('Error fetching files:', error);
    }
  };

  const fetchAlerts = async () => {
    try {
      const res = await fetch(`${API_URL}/alerts`);
      const data = await res.json();
      setAlerts(data);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    }
  };

  const fetchConfig = async () => {
    try {
      const res = await fetch(`${API_URL}/config`);
      const data = await res.json();
      setConfig(data);
    } catch (error) {
      console.error('Error fetching config:', error);
    }
  };

  const toggleMonitoring = async () => {
    try {
      const endpoint = monitoring ? '/monitoring/stop' : '/monitoring/start';
      await fetch(`${API_URL}${endpoint}`, { method: 'POST' });
      fetchStatus();
    } catch (error) {
      console.error('Error toggling monitoring:', error);
    }
  };

  const uploadFile = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
      await fetch(`${API_URL}/files/upload`, {
        method: 'POST',
        body: formData
      });
      fetchFiles();
    } catch (error) {
      console.error('Error uploading file:', error);
    }
  };

  const deleteFile = async (filename) => {
    try {
      await fetch(`${API_URL}/files/${filename}`, { method: 'DELETE' });
      fetchFiles();
    } catch (error) {
      console.error('Error deleting file:', error);
    }
  };

  const resetSystem = async () => {
    if (!window.confirm('Are you sure you want to reset the system?')) return;
    
    try {
      await fetch(`${API_URL}/reset`, { method: 'POST' });
      setChartData([]);
      setAlerts([]);
      fetchStatus();
      fetchFiles();
    } catch (error) {
      console.error('Error resetting system:', error);
    }
  };

  const updateConfig = async () => {
    try {
      await fetch(`${API_URL}/config`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config)
      });
      alert('Configuration updated!');
    } catch (error) {
      console.error('Error updating config:', error);
    }
  };

  const getRiskColor = (risk) => {
    if (risk >= 80) return '#ef4444';
    if (risk >= 60) return '#f97316';
    if (risk >= 40) return '#eab308';
    return '#22c55e';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-purple-400 to-pink-600 bg-clip-text text-transparent">
            🛡️ Ransomware Pre-Detection System
          </h1>
          <p className="text-slate-400">Real-time entropy-based threat monitoring</p>
        </div>

        {/* Status Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 border border-slate-700">
            <div className="text-sm text-slate-400 mb-1">Status</div>
            <div className={`text-2xl font-bold ${monitoring ? 'text-green-400' : 'text-slate-400'}`}>
              {monitoring ? '🟢 Active' : '⚪ Inactive'}
            </div>
          </div>
          
          <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 border border-slate-700">
            <div className="text-sm text-slate-400 mb-1">Files Monitored</div>
            <div className="text-2xl font-bold text-blue-400">
              {status?.file_count || 0}
            </div>
          </div>
          
          <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 border border-slate-700">
            <div className="text-sm text-slate-400 mb-1">Total Alerts</div>
            <div className="text-2xl font-bold text-yellow-400">
              {status?.total_alerts || 0}
            </div>
          </div>
          
          <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 border border-slate-700">
            <div className="text-sm text-slate-400 mb-1">Current Risk</div>
            <div className="text-2xl font-bold" style={{ color: currentMetrics ? getRiskColor(currentMetrics.risk) : '#94a3b8' }}>
              {currentMetrics?.risk || 0}/100
            </div>
          </div>
        </div>

        {/* Controls */}
        <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 mb-8 border border-slate-700">
          <div className="flex flex-wrap gap-4">
            <button
              onClick={toggleMonitoring}
              className={`px-6 py-3 rounded-lg font-semibold transition-all ${
                monitoring
                  ? 'bg-red-600 hover:bg-red-700'
                  : 'bg-green-600 hover:bg-green-700'
              }`}
            >
              {monitoring ? '⏸️ Stop Monitoring' : '▶️ Start Monitoring'}
            </button>
            
            <label className="px-6 py-3 bg-blue-600 hover:bg-blue-700 rounded-lg font-semibold cursor-pointer transition-all">
              📁 Upload File
              <input type="file" onChange={uploadFile} className="hidden" />
            </label>
            
            <button
              onClick={resetSystem}
              className="px-6 py-3 bg-slate-700 hover:bg-slate-600 rounded-lg font-semibold transition-all"
            >
              🔄 Reset System
            </button>
          </div>
        </div>

        {/* Real-time Metrics */}
        {currentMetrics && monitoring && (
          <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 mb-8 border border-slate-700">
            <h3 className="text-xl font-bold mb-4">📊 Live Metrics</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <div className="text-sm text-slate-400">Event Rate</div>
                <div className="text-lg font-mono text-cyan-400">{currentMetrics.rate_ema} /s</div>
              </div>
              <div>
                <div className="text-sm text-slate-400">Entropy Change</div>
                <div className="text-lg font-mono text-purple-400">{currentMetrics.entropy_change}</div>
              </div>
              <div>
                <div className="text-sm text-slate-400">Risk Score</div>
                <div className="text-lg font-mono" style={{ color: getRiskColor(currentMetrics.risk) }}>
                  {currentMetrics.risk}/100
                </div>
              </div>
              <div>
                <div className="text-sm text-slate-400">Active Files</div>
                <div className="text-lg font-mono text-green-400">{currentMetrics.file_count}</div>
              </div>
            </div>
          </div>
        )}

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 border border-slate-700">
            <h3 className="text-xl font-bold mb-4">📈 Risk Score Timeline</h3>
            <ResponsiveContainer width="100%" height={250}>
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="riskGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ef4444" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="time" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} domain={[0, 100]} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }}
                  labelStyle={{ color: '#e2e8f0' }}
                />
                <Area type="monotone" dataKey="risk" stroke="#ef4444" fillOpacity={1} fill="url(#riskGradient)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 border border-slate-700">
            <h3 className="text-xl font-bold mb-4">⚡ Event Rate & Entropy</h3>
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="time" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px' }}
                  labelStyle={{ color: '#e2e8f0' }}
                />
                <Legend />
                <Line type="monotone" dataKey="rate" stroke="#06b6d4" strokeWidth={2} name="Rate (EMA)" />
                <Line type="monotone" dataKey="entropy" stroke="#a855f7" strokeWidth={2} name="Entropy Δ" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Alerts */}
        {alerts.length > 0 && (
          <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 mb-8 border border-slate-700">
            <h3 className="text-xl font-bold mb-4">🚨 Recent Alerts</h3>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {alerts.map((alert, idx) => (
                <div key={idx} className={`p-4 rounded-lg border ${
                  alert.severity === 'critical' 
                    ? 'bg-red-900/20 border-red-600' 
                    : 'bg-yellow-900/20 border-yellow-600'
                }`}>
                  <div className="flex justify-between items-start">
                    <div>
                      <div className="font-semibold">{alert.message}</div>
                      <div className="text-sm text-slate-400">
                        Rate: {alert.rate_ema}/s | Entropy Δ: {alert.entropy_change}
                      </div>
                    </div>
                    <div className="text-sm text-slate-400">
                      {new Date(alert.timestamp).toLocaleTimeString()}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Files */}
        <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 mb-8 border border-slate-700">
          <h3 className="text-xl font-bold mb-4">📂 Monitored Files</h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left p-3 text-slate-400 font-semibold">Filename</th>
                  <th className="text-left p-3 text-slate-400 font-semibold">Size</th>
                  <th className="text-left p-3 text-slate-400 font-semibold">Entropy</th>
                  <th className="text-left p-3 text-slate-400 font-semibold">Modified</th>
                  <th className="text-left p-3 text-slate-400 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {files.map((file, idx) => (
                  <tr key={idx} className="border-b border-slate-700/50 hover:bg-slate-700/30">
                    <td className="p-3 font-mono text-sm">{file.filename}</td>
                    <td className="p-3 text-slate-400">{(file.size / 1024).toFixed(1)} KB</td>
                    <td className="p-3">
                      <span className={`font-mono ${
                        file.entropy > 7 ? 'text-red-400' : 
                        file.entropy > 5 ? 'text-yellow-400' : 
                        'text-green-400'
                      }`}>
                        {file.entropy.toFixed(2)}
                      </span>
                    </td>
                    <td className="p-3 text-slate-400 text-sm">
                      {new Date(file.modified).toLocaleString()}
                    </td>
                    <td className="p-3">
                      <button
                        onClick={() => deleteFile(file.filename)}
                        className="text-red-400 hover:text-red-300 text-sm"
                      >
                        🗑️ Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {files.length === 0 && (
              <div className="text-center py-8 text-slate-400">
                No files being monitored. Upload some files to get started!
              </div>
            )}
          </div>
        </div>

        {/* Configuration */}
        <div className="bg-slate-800/50 backdrop-blur-sm rounded-lg p-6 border border-slate-700">
          <h3 className="text-xl font-bold mb-4">⚙️ Configuration</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm text-slate-400 mb-2">Window Size (seconds)</label>
              <input
                type="number"
                step="0.1"
                value={config.window_seconds}
                onChange={(e) => setConfig({...config, window_seconds: parseFloat(e.target.value)})}
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-2">EMA Alpha</label>
              <input
                type="number"
                step="0.1"
                value={config.ema_alpha}
                onChange={(e) => setConfig({...config, ema_alpha: parseFloat(e.target.value)})}
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-2">Poll Interval (seconds)</label>
              <input
                type="number"
                step="0.05"
                value={config.poll_interval}
                onChange={(e) => setConfig({...config, poll_interval: parseFloat(e.target.value)})}
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-sm text-slate-400 mb-2">Risk Threshold (0-100)</label>
              <input
                type="number"
                value={config.risk_threshold}
                onChange={(e) => setConfig({...config, risk_threshold: parseInt(e.target.value)})}
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
              />
            </div>
          </div>
          <button
            onClick={updateConfig}
            className="mt-4 px-6 py-3 bg-purple-600 hover:bg-purple-700 rounded-lg font-semibold transition-all"
          >
            💾 Save Configuration
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;
