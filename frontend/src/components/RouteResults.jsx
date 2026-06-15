import React from 'react';
import { Ruler, CreditCard, AlertCircle } from 'lucide-react';
import FuelStopCard from './FuelStopCard';

const RouteResults = ({ routeData }) => {
  if (!routeData) return null;

  return (
    <div className="flex-1 overflow-y-auto px-6 pb-6 mt-4 custom-scrollbar space-y-6">
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-slate-800 border border-slate-700 p-4 rounded shadow-sm">
          <div className="flex items-center gap-2 mb-1 text-slate-500">
            <Ruler className="w-3.5 h-3.5" />
            <span className="text-[10px] uppercase tracking-wider font-bold">Total Distance</span>
          </div>
          <p className="text-xl font-bold text-white">{routeData.total_route_miles} <span className="text-xs text-slate-500 font-normal">miles</span></p>
        </div>
        
        <div className="bg-slate-800 border border-slate-700 p-4 rounded shadow-sm">
          <div className="flex items-center gap-2 mb-1 text-slate-500">
            <CreditCard className="w-3.5 h-3.5" />
            <span className="text-[10px] uppercase tracking-wider font-bold">Total Cost</span>
          </div>
          <p className="text-xl font-bold text-blue-500">{routeData.total_money_spent}</p>
        </div>
      </div>

      <div>
        <div className="flex items-center justify-between mb-4 border-b border-slate-800 pb-2">
          <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest">Fuel Stops</h3>
          <span className="text-[10px] text-slate-600 font-bold">{routeData.fuel_stops.length} REQUIRED</span>
        </div>

        <div className="space-y-3">
          {routeData.fuel_stops.map((stop, idx) => (
            <FuelStopCard key={idx} stop={stop} index={idx} />
          ))}
          
          {routeData.fuel_stops.length === 0 && (
            <div className="bg-slate-800/30 border border-slate-700/30 p-8 rounded text-center">
              <AlertCircle className="w-6 h-6 text-slate-700 mx-auto mb-3" />
              <p className="text-sm text-slate-500 font-medium">No refueling stops required for this route.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default RouteResults;
