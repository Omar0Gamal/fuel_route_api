import React from 'react';
import { Loader2, ArrowRight } from 'lucide-react';
import Header from './Header';
import RouteResults from './RouteResults';

const Sidebar = ({ 
  start, setStart, 
  finish, setFinish, 
  loading, error, 
  routeData, calculateRoute,
  activeInput, setActiveInput 
}) => {
  return (
    <div className="w-1/3 min-w-[380px] bg-slate-900 flex flex-col z-[1000] relative border-r border-slate-800 shadow-xl">
      <div className="p-6">
        <Header />

        <form onSubmit={calculateRoute} className="space-y-6">
          <div 
            className={`p-4 rounded border transition-all duration-200 ${
              activeInput === 'start' 
                ? 'bg-slate-800 border-blue-600 ring-1 ring-blue-600/50' 
                : 'bg-slate-800/50 border-slate-700 hover:border-slate-600'
            }`}
            onClick={() => setActiveInput('start')}
          >
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
              Route Origin
            </label>
            <input 
              type="text" 
              value={start} 
              onChange={e => setStart(e.target.value)} 
              placeholder="Select start on map or enter location" 
              required
              className="w-full bg-transparent text-white font-medium placeholder:text-slate-600 focus:outline-none text-sm" 
            />
          </div>

          <div 
            className={`p-4 rounded border transition-all duration-200 ${
              activeInput === 'finish' 
                ? 'bg-slate-800 border-blue-600 ring-1 ring-blue-600/50' 
                : 'bg-slate-800/50 border-slate-700 hover:border-slate-600'
            }`}
            onClick={() => setActiveInput('finish')}
          >
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
              Route Destination
            </label>
            <input 
              type="text" 
              value={finish} 
              onChange={e => setFinish(e.target.value)} 
              placeholder="Select destination on map or enter location" 
              required
              className="w-full bg-transparent text-white font-medium placeholder:text-slate-600 focus:outline-none text-sm" 
            />
          </div>

          <button 
            type="submit" 
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3.5 rounded transition-colors flex justify-center items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <Loader2 className="animate-spin w-5 h-5" />
            ) : (
              'Calculate Optimal Route'
            )}
          </button>
        </form>

        {error && (
          <div className="mt-6 bg-red-950/50 border border-red-900 text-red-400 p-4 rounded text-xs font-medium flex items-start gap-3">
            <div className="mt-0.5 w-1.5 h-1.5 rounded-full bg-red-600 shrink-0" />
            {error}
          </div>
        )}
      </div>

      <RouteResults routeData={routeData} />
      
      <div className="p-4 mt-auto border-t border-slate-800 text-[10px] text-slate-600 font-bold tracking-widest text-center">
        SYSTEM READY
      </div>
    </div>
  );
};

export default Sidebar;
