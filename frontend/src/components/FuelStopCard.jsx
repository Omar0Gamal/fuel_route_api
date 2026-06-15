import React from 'react';
import { MapPin, Fuel } from 'lucide-react';

const FuelStopCard = ({ stop }) => {
  return (
    <div className="bg-slate-800 border border-slate-700 p-4 rounded shadow-sm hover:border-slate-500 transition-colors">
      <div className="flex justify-between items-start mb-3">
        <div className="flex items-start gap-3">
          <div className="mt-1 p-1.5 bg-slate-900 rounded text-blue-500 border border-slate-700">
            <Fuel className="w-4 h-4" />
          </div>
          <div>
            <h4 className="font-bold text-slate-100 text-sm leading-tight">
              {stop.station}
            </h4>
            <p className="text-slate-500 text-xs mt-1 flex items-center gap-1 font-medium">
              <MapPin className="w-3 h-3" /> {stop.address}
            </p>
          </div>
        </div>
        <div className="bg-slate-900 border border-slate-700 px-2 py-1 rounded text-blue-500 font-mono text-xs font-bold shadow-inner">
          ${stop.cost}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2 mt-2 pt-3 border-t border-slate-700/50">
        <div className="text-[10px] text-slate-500 uppercase tracking-wider font-bold">
          Purchase: <span className="text-slate-200 ml-1">{stop.gallons_purchased} gal</span>
        </div>
        <div className="text-[10px] text-slate-500 uppercase tracking-wider font-bold text-right">
          Price: <span className="text-slate-200 ml-1">${stop.price_per_gallon}/gal</span>
        </div>
      </div>
    </div>
  );
};

export default FuelStopCard;
