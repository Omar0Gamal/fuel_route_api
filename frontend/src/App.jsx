import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import MapArea from './components/MapArea';

export default function App() {
  const [start, setStart] = useState('');
  const [finish, setFinish] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [routeData, setRouteData] = useState(null);
  const [activeInput, setActiveInput] = useState('start'); 

  const handleMapClick = (latlng) => {
    const coordString = `${latlng.lat.toFixed(4)}, ${latlng.lng.toFixed(4)}`;
    if (activeInput === 'start') {
      setStart(coordString);
      setActiveInput('finish');
    } else {
      setFinish(coordString);
    }
  };

  const calculateRoute = async (e) => {
    if (e) e.preventDefault();
    setLoading(true);
    setError(null);
    setRouteData(null);

    try {
      const response = await fetch('http://localhost:8000/api/route/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ start, finish })
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || data.message || 'Error processing route request');
      }
      
      setRouteData(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-slate-950 text-slate-100 font-sans overflow-hidden">
      <Sidebar 
        start={start} setStart={setStart}
        finish={finish} setFinish={setFinish}
        loading={loading} error={error}
        routeData={routeData} calculateRoute={calculateRoute}
        activeInput={activeInput} setActiveInput={setActiveInput}
      />
      <MapArea 
        start={start} finish={finish}
        routeData={routeData} 
        handleMapClick={handleMapClick} 
      />
    </div>
  );
}
