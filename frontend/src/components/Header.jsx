import React from 'react';
import { Map as MapIcon } from 'lucide-react';

const Header = () => {
  return (
    <div className="mb-10 border-b border-slate-800 pb-6">
      <div className="flex items-center gap-3 mb-2">
        <div className="p-2 bg-slate-800 rounded border border-slate-700">
          <MapIcon className="w-5 h-5 text-blue-500" />
        </div>
        <h1 className="text-xl font-bold tracking-tight text-white">
          Fuel Route Planner
        </h1>
      </div>
      <p className="text-slate-500 text-sm font-medium">
        Logistics and Optimization Utility
      </p>
    </div>
  );
};

export default Header;
