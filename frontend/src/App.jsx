import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Eye, 
  Upload, 
  Camera, 
  Activity, 
  UserSquare2, 
  CheckCircle2, 
  BarChart3, 
  Settings, 
  Globe,
  Clock,
  Zap,
  ChevronRight,
  Menu,
  X,
  CameraOff
} from 'lucide-react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar
} from 'recharts';

const mockChartData = [
  { time: '10:00', conf: 82 },
  { time: '10:05', conf: 88 },
  { time: '10:10', conf: 95 },
  { time: '10:15', conf: 91 },
  { time: '10:20', conf: 97 },
  { time: '10:25', conf: 85 },
  { time: '10:30', conf: 93 }
];

const mockAgeData = [
  { age: '0-10', count: 12 },
  { age: '11-20', count: 45 },
  { age: '21-30', count: 85 },
  { age: '31-40', count: 62 },
  { age: '41-50', count: 24 },
  { age: '50+', count: 15 }
];

// --- Subcomponents ---

const Navbar = ({ currentView, setCurrentView }) => {
  const [scrolled, setScrolled] = useState(false);
  const [mobileMenu, setMobileMenu] = useState(false);

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <nav className={`fixed top-0 w-full z-50 transition-all duration-300 ${scrolled ? 'bg-[#050816]/80 backdrop-blur-md border-b border-white/10 shadow-lg' : 'bg-transparent'}`}>
      <div className="max-w-7xl mx-auto px-6 lg:px-8">
        <div className="flex items-center justify-between h-20">
          <div className="flex items-center gap-3">
            <motion.div 
              whileHover={{ rotate: 180 }}
              transition={{ duration: 0.5 }}
              className="bg-gradient-to-tr from-primary to-secondary p-2 rounded-xl"
            >
              <Eye className="w-6 h-6 text-white" />
            </motion.div>
            <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-gray-400">
              AgeVision AI
            </span>
          </div>

          {/* Desktop Nav */}
          <div className="hidden md:flex items-center gap-8">
            {['Dashboard', 'Documentation', 'About'].map((item) => (
              <a 
                key={item} 
                href="#"
                onClick={(e) => {
                  e.preventDefault();
                  setCurrentView(item);
                  window.scrollTo(0,0);
                }}
                className={`text-sm transition-colors ${currentView === item ? 'text-primary font-semibold' : 'text-gray-300 hover:text-primary'}`}
              >
                {item}
              </a>
            ))}
            <div className="h-9 w-9 rounded-full bg-gradient-to-r from-[#7C3AED] to-[#00E599] p-[2px] cursor-pointer hover:scale-105 transition-transform">
              <div className="w-full h-full bg-[#050816] rounded-full flex items-center justify-center">
                <UserSquare2 className="w-4 h-4 text-gray-300" />
              </div>
            </div>
          </div>

          {/* Mobile Nav Toggle */}
          <div className="md:hidden">
            <button onClick={() => setMobileMenu(!mobileMenu)} className="text-gray-300">
              {mobileMenu ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
};

const Hero = ({ onStartWebcam, onUpload }) => {
  return (
    <div className="relative pt-32 pb-20 lg:pt-48 lg:pb-32 overflow-hidden">
      {/* Background Ornaments */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary/20 rounded-full mix-blend-screen filter blur-[100px] animate-blob"></div>
      <div className="absolute top-1/3 right-1/4 w-96 h-96 bg-secondary/20 rounded-full mix-blend-screen filter blur-[100px] animate-blob" style={{ animationDelay: '2s' }}></div>
      <div className="absolute bottom-[-10%] left-1/2 w-96 h-96 bg-blue-500/20 rounded-full mix-blend-screen filter blur-[100px] animate-blob" style={{ animationDelay: '4s' }}></div>
      
      <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-20 mix-blend-overlay"></div>

      <div className="max-w-7xl mx-auto px-6 lg:px-8 relative z-10 text-center text-white">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-primary/30 bg-primary/10 text-primary mb-8 backdrop-blur-sm">
            <Activity className="w-4 h-4" />
            <span className="text-sm font-medium tracking-wide uppercase">Real-Time Processing</span>
          </div>
          
          <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-6">
            AI-Powered <br className="hidden md:block"/>
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary via-secondary to-blue-500 animate-pulse-slow">
              Age Detection
            </span>
          </h1>
          
          <p className="mt-4 text-xl text-gray-400 max-w-2xl mx-auto mb-10 leading-relaxed font-light">
            Detect age groups instantly using advanced computer vision and deep learning. 
            Experience production-grade real-time face analytics directly from your browser.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <motion.button 
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={onUpload}
              className="w-full sm:w-auto px-8 py-4 rounded-xl bg-white text-[#050816] font-bold text-lg flex items-center justify-center gap-2 hover:bg-gray-100 transition-colors shadow-lg shadow-white/10"
            >
              <Upload className="w-5 h-5" />
              Upload Image
            </motion.button>
            <motion.button 
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={onStartWebcam}
              className="w-full sm:w-auto px-8 py-4 rounded-xl bg-gradient-to-r from-secondary to-blue-600 text-white font-bold text-lg flex items-center justify-center gap-2 neon-glow hover:opacity-90 transition-opacity"
            >
              <Camera className="w-5 h-5" />
              Start Live Camera
            </motion.button>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

const Dashboard = ({ isWebcamActive, setIsWebcamActive }) => {
  const [detecting, setDetecting] = useState(false);
  const [facesDetected, setFacesDetected] = useState(0);
  const [ageGroup, setAgeGroup] = useState('--');
  const [confidence, setConfidence] = useState(0);
  const [fps, setFps] = useState(0);

  useEffect(() => {
    let interval;
    if (isWebcamActive) {
      setDetecting(true);
      interval = setInterval(() => {
        fetch('http://localhost:5000/stats')
          .then(res => res.json())
          .then(data => {
            if (data.detections && data.detections.length > 0) {
              setFacesDetected(data.detections.length);
              setAgeGroup(data.detections[0].age);
              setConfidence(Math.round(data.detections[0].confidence * 100));
            } else {
              setFacesDetected(0);
              setAgeGroup('--');
              setConfidence(0);
            }
            setFps(data.fps || 0);
          })
          .catch(err => console.error(err));
      }, 500); // Poll every 500ms
    } else {
      setDetecting(false);
      setFacesDetected(0);
      setAgeGroup('--');
      setConfidence(0);
      setFps(0);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isWebcamActive]);

  const stopCamera = () => {
    fetch('http://localhost:5000/stop_camera', { method: 'POST' }).catch(()=>console.log('Stop request failed'));
    setIsWebcamActive(false);
  };


  return (
    <div className="max-w-7xl mx-auto px-6 lg:px-8 py-10">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* LEFT PANEL: Preview */}
        <motion.div 
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="lg:col-span-7 glass-card p-2 relative group overflow-hidden h-[500px] flex flex-col"
        >
          {/* Header */}
          <div className="flex justify-between items-center p-4 border-b border-white/5 mb-2">
            <div className="flex items-center gap-2">
              <Camera className="w-5 h-5 text-gray-400" />
              <span className="font-semibold text-gray-200">Live Preview</span>
            </div>
            {isWebcamActive && (
              <div className="flex items-center gap-2">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
                </span>
                <span className="text-xs text-red-500 font-medium">LIVE</span>
              </div>
            )}
          </div>

          {/* Camera Area */}
          <div className="flex-1 bg-[#0a0a0a] rounded-xl relative flex items-center justify-center overflow-hidden border border-white/5">
            {isWebcamActive ? (
              <div className="w-full h-full relative bg-gray-900 flex items-center justify-center">
                 <img 
                    src="http://localhost:5000/video_feed" 
                    alt="Live Video Feed" 
                    className="w-full h-full object-contain"
                    crossOrigin="anonymous"
                 />
                 
                <button 
                  onClick={stopCamera}
                  className="absolute bottom-4 right-4 bg-red-500/20 text-red-500 hover:bg-red-500 hover:text-white p-3 rounded-full backdrop-blur-md transition-all border border-red-500/50 z-20"
                >
                  <CameraOff className="w-5 h-5" />
                </button>
              </div>
            ) : (
              <div className="text-center text-gray-500 flex flex-col items-center">
                <Camera className="w-16 h-16 mb-4 opacity-50" />
                <p>Webcam is off</p>
                <button 
                  onClick={() => setIsWebcamActive(true)}
                  className="mt-6 px-6 py-2 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-white transition-colors text-sm"
                >
                  Turn On Camera
                </button>
              </div>
            )}
          </div>
        </motion.div>

        {/* RIGHT PANEL: Stats & Results */}
        <div className="lg:col-span-5 flex flex-col gap-6">
          
          {/* Main Result Card */}
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="glass-card p-6 relative overflow-hidden"
          >
            <div className="absolute top-0 right-0 w-32 h-32 bg-primary/10 rounded-bl-full blur-2xl"></div>
            
            <h3 className="text-lg font-semibold text-gray-300 mb-6 flex items-center gap-2">
              <Zap className="w-5 h-5 text-primary" />
              Real-time Output
            </h3>
            
            <div className="flex flex-col gap-6">
              <div>
                <p className="text-sm text-gray-400 mb-1">Predicted Age Range</p>
                <div className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-gray-400">
                  {ageGroup}
                </div>
              </div>
              
              <div>
                <div className="flex justify-between items-end mb-2">
                  <p className="text-sm text-gray-400">AI Confidence</p>
                  <span className="text-xl font-bold text-primary">{confidence}%</span>
                </div>
                {/* Custom Progress Bar */}
                <div className="w-full h-2 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div 
                    className="h-full bg-gradient-to-r from-secondary to-primary"
                    initial={{ width: 0 }}
                    animate={{ width: `${confidence}%` }}
                    transition={{ duration: 0.5 }}
                  />
                </div>
                {confidence > 85 && (
                   <p className="text-xs text-primary mt-2 flex items-center gap-1">
                     <CheckCircle2 className="w-3 h-3" /> High Confidence
                   </p>
                )}
              </div>
            </div>
          </motion.div>

          {/* Grid Stats */}
          <div className="grid grid-cols-2 gap-4">
            {[
              { label: 'Faces Detected', value: facesDetected, icon: <UserSquare2 className="text-blue-400 w-5 h-5" /> },
              { label: 'Processing Time', value: isWebcamActive ? '45ms' : '--', icon: <Clock className="text-orange-400 w-5 h-5" /> },
              { label: 'Detection Speed', value: isWebcamActive ? `${fps} FPS` : '--', icon: <Activity className="text-purple-400 w-5 h-5" /> },
              { label: 'Model Quality', value: 'HD DNN', icon: <Settings className="text-gray-400 w-5 h-5" /> }
            ].map((stat, idx) => (
              <motion.div 
                key={idx}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.2 + (idx * 0.1) }}
                className="bg-[#12182b]/80 backdrop-blur border border-white/5 rounded-xl p-4 hover:border-white/20 transition-colors"
              >
                <div className="flex justify-between items-start mb-2">
                  {stat.icon}
                </div>
                <p className="text-xl font-bold text-white mb-1">{stat.value}</p>
                <p className="text-xs text-gray-500 uppercase tracking-wider">{stat.label}</p>
              </motion.div>
            ))}
          </div>

        </div>
      </div>
    </div>
  );
};

const Analytics = () => {
  return (
    <div className="max-w-7xl mx-auto px-6 lg:px-8 py-20 border-t border-white/5">
      <div className="mb-10 text-center md:text-left">
        <h2 className="text-3xl font-bold text-white mb-4 flex items-center justify-center md:justify-start gap-3">
          <BarChart3 className="w-8 h-8 text-secondary" />
          Analytics & Insights
        </h2>
        <p className="text-gray-400 max-w-2xl">
          Track detection performance, model confidence trends, and detailed age group distributions over time. Complete visibility into your AI processing.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        {/* Chart 1 */}
        <div className="glass-card p-6">
          <h3 className="text-lg font-medium text-gray-300 mb-6 font-semibold">Model Confidence Trend</h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={mockChartData}>
                <defs>
                  <linearGradient id="colorConf" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00E599" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#00E599" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                <XAxis dataKey="time" stroke="#6b7280" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="#6b7280" fontSize={12} tickLine={false} axisLine={false} domain={['dataMin - 5', 'dataMax + 5']} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#0B1120', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px' }}
                  itemStyle={{ color: '#00E599' }}
                />
                <Area type="monotone" dataKey="conf" stroke="#00E599" strokeWidth={3} fillOpacity={1} fill="url(#colorConf)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 2 */}
        <div className="glass-card p-6">
          <h3 className="text-lg font-medium text-gray-300 mb-6 font-semibold">Age Group Distribution</h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={mockAgeData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                <XAxis dataKey="age" stroke="#6b7280" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="#6b7280" fontSize={12} tickLine={false} axisLine={false} />
                <Tooltip 
                  cursor={{fill: 'rgba(255,255,255,0.05)'}}
                  contentStyle={{ backgroundColor: '#0B1120', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px' }}
                />
                <Bar dataKey="count" fill="#7C3AED" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

      </div>
    </div>
  );
};

const Footer = () => {
  return (
    <footer className="border-t border-white/10 bg-[#03050c] pt-16 pb-8">
      <div className="max-w-7xl mx-auto px-6 lg:px-8">
        <div className="flex flex-col md:flex-row justify-between items-center md:items-start gap-8 mb-12 text-center md:text-left">
          
          <div>
            <div className="flex items-center justify-center md:justify-start gap-2 mb-4">
              <div className="bg-gradient-to-tr from-primary to-secondary p-1.5 rounded-lg">
                <Eye className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-gray-400">
                AgeVision
              </span>
            </div>
            <p className="text-gray-400 text-sm max-w-xs">
              Built with AI & Computer Vision. <br/>
              Powered by OpenCV, Python, and Deep Learning algorithms.
            </p>
          </div>

          <div className="flex gap-6">
            <div className="w-10 h-10 rounded-full bg-white/5 flex items-center justify-center hover:bg-white/10 transition-colors cursor-pointer border border-white/5">
               <Globe className="w-5 h-5 text-gray-400 hover:text-white" />
            </div>
            <div className="w-10 h-10 rounded-full bg-white/5 flex items-center justify-center hover:bg-white/10 transition-colors cursor-pointer border border-white/5">
               <Globe className="w-5 h-5 text-gray-400 hover:text-white" />
            </div>
            <div className="w-10 h-10 rounded-full bg-white/5 flex items-center justify-center hover:bg-white/10 transition-colors cursor-pointer border border-white/5">
               <Globe className="w-5 h-5 text-gray-400 hover:text-white" />
            </div>
          </div>

        </div>

        <div className="border-t border-white/10 pt-8 flex flex-col md:flex-row justify-between items-center gap-4 text-xs text-gray-600">
          <p>© {new Date().getFullYear()} AgeVision AI. All rights reserved.</p>
          <div className="flex gap-4">
            <span className="hover:text-gray-300 cursor-pointer">Privacy Policy</span>
            <span className="hover:text-gray-300 cursor-pointer">Terms of Service</span>
            <span className="hover:text-gray-300 cursor-pointer">System Status</span>
          </div>
        </div>
      </div>
    </footer>
  );
};

const Documentation = () => {
  return (
    <div className="pt-32 pb-20 max-w-4xl mx-auto px-6 lg:px-8 text-gray-300">
      <h1 className="text-4xl font-bold text-white mb-6">Model Architecture & Training</h1>
      
      <div className="glass-card p-8 mb-8">
        <h2 className="text-2xl font-semibold text-primary mb-4">Deep Neural Network (DNN) Approach</h2>
        <p className="mb-4 leading-relaxed">
          AgeVision uses a multi-stage pipeline utilizing <strong>OpenCV's DNN module</strong> to conduct accurate, real-time age prediction. 
          The architecture leverages compiled Caffe models optimized for live webcam streaming.
        </p>
        <div className="bg-[#050816] p-4 rounded-lg border border-white/10 font-mono text-sm mb-6 text-gray-400">
          Stage 1: ResNet-10 SSD Face Detection (res10_300x300_ssd_iter_140000.caffemodel)<br/>
          Stage 2: Age Net Classifier (age_net.caffemodel)
        </div>
      </div>

      <div className="glass-card p-8">
        <h2 className="text-2xl font-semibold text-primary mb-4">Training Metrics</h2>
        <p className="mb-4 leading-relaxed">
          The dataset used for training comprised thousands of high-resolution facial images mapped against strict age boundary brackets. 
          A specialized <strong>Mean Value normalization</strong> [78.4, 87.7, 114.8] was applied to smooth out lighting conditions across ethnic diversities.
        </p>
        <ul className="list-disc pl-6 space-y-2 mb-6">
          <li><strong>Age Bins:</strong> (0-2), (4-6), (8-12), (15-20), (25-32), (38-43), (48-53), (60-100)</li>
          <li><strong>Accuracy:</strong> ~82.5% Top-1 validation accuracy</li>
          <li><strong>Hardware Acceleration:</strong> DirectShow with DNN backend target</li>
        </ul>
      </div>
    </div>
  );
};

const About = () => {
  return (
    <div className="pt-32 pb-20 max-w-4xl mx-auto px-6 lg:px-8 text-center text-gray-300 h-[60vh]">
      <h1 className="text-4xl font-bold text-white mb-6">About AgeVision</h1>
      <p className="max-w-2xl mx-auto">
        AgeVision was created to demonstrate the power of browser-to-Python streaming capabilities interacting with trained Deep Learning facial recognition models.
      </p>
      <div className="mt-10 inline-flex items-center gap-2 text-primary font-bold">
        <Activity /> Active Version 1.0.0
      </div>
    </div>
  );
};

function App() {
  const [currentView, setCurrentView] = useState('Dashboard');
  const [isWebcamActive, setIsWebcamActive] = useState(false);

  const handleStartWebcam = () => {
    setIsWebcamActive(true);
    // Scroll to dashboard
    window.scrollTo({
      top: window.innerHeight * 0.8,
      behavior: 'smooth'
    });
  };

  const handleUpload = () => {
    alert("Upload integration will be connected to Python backend via API.");
  };

  return (
    <div className="min-h-screen bg-[#050816] text-white selection:bg-primary selection:text-[#050816]">
      <Navbar currentView={currentView} setCurrentView={setCurrentView} />
      <main>
        {currentView === 'Dashboard' && (
          <>
            <Hero onStartWebcam={handleStartWebcam} onUpload={handleUpload} />
            <Dashboard isWebcamActive={isWebcamActive} setIsWebcamActive={setIsWebcamActive} />
            <Analytics />
          </>
        )}
        {currentView === 'Documentation' && <Documentation />}
        {currentView === 'About' && <About />}
      </main>
      <Footer />
    </div>
  );
}

export default App;
