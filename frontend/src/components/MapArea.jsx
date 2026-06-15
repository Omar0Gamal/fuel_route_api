import React, { useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix for Leaflet default marker icons in React
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// Standard fuel stop icon
const fuelIcon = new L.DivIcon({
  html: `<div class="w-8 h-8 bg-blue-600 rounded-full border-2 border-white shadow-lg flex items-center justify-center">
           <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 22L15 22"/><path d="M4 9L15 9"/><path d="M14 22V4a2 2 0 00-2-2H5a2 2 0 00-2 2v18"/><path d="M14 9h2.23a2 2 0 011.93 1.46l1.68 5.39a2 2 0 01-1.93 2.6H14"/><circle cx="8.5" cy="7" r=".5"/></svg>
         </div>`,
  className: '',
  iconSize: [32, 32],
  iconAnchor: [16, 32],
});

// Start marker icon
const startIcon = new L.DivIcon({
  html: `<div class="w-10 h-10 bg-white rounded-full border-4 border-blue-600 shadow-xl flex items-center justify-center">
           <div class="w-3 h-3 bg-blue-600 rounded-full"></div>
         </div>`,
  className: '',
  iconSize: [40, 40],
  iconAnchor: [20, 20],
});

// Finish marker icon
const finishIcon = new L.DivIcon({
  html: `<div class="w-10 h-10 bg-slate-900 rounded-full border-4 border-white shadow-xl flex items-center justify-center">
           <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg>
         </div>`,
  className: '',
  iconSize: [40, 40],
  iconAnchor: [20, 20],
});

const MapController = ({ routeGeometry }) => {
  const map = useMap();
  useEffect(() => {
    if (routeGeometry && routeGeometry.coordinates.length > 0) {
      const latLngs = routeGeometry.coordinates.map(coord => [coord[1], coord[0]]);
      const bounds = L.latLngBounds(latLngs);
      map.fitBounds(bounds, { padding: [80, 80] });
    }
  }, [routeGeometry, map]);
  return null;
};

const MapClickHandler = ({ onMapClick }) => {
  useMapEvents({
    click(e) {
      onMapClick(e.latlng);
    },
  });
  return null;
};

const MapArea = ({ start, finish, routeData, handleMapClick }) => {
  const polylinePositions = routeData?.route_map?.coordinates.map(c => [c[1], c[0]]) || [];
  
  const parseCoords = (coordStr) => {
    if (!coordStr) return null;
    const parts = coordStr.split(',').map(p => parseFloat(p.trim()));
    if (parts.length === 2 && !isNaN(parts[0]) && !isNaN(parts[1])) {
        return [parts[0], parts[1]];
    }
    return null;
  };

  const manualStart = parseCoords(start);
  const manualFinish = parseCoords(finish);

  const startPoint = polylinePositions.length > 0 ? polylinePositions[0] : manualStart;
  const endPoint = polylinePositions.length > 0 ? polylinePositions[polylinePositions.length - 1] : manualFinish;

  return (
    <div className="flex-1 relative z-0">
      <MapContainer 
        center={[39.8283, -98.5795]} 
        zoom={4} 
        className="h-full w-full"
        zoomControl={true}
      >
        <TileLayer
          attribution='&copy; <a href="https://carto.com/">CartoDB</a>'
          url='https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png'
        />
        
        <MapClickHandler onMapClick={handleMapClick} />

        {startPoint && <Marker position={startPoint} icon={startIcon}><Popup>Route Origin</Popup></Marker>}
        {endPoint && <Marker position={endPoint} icon={finishIcon}><Popup>Route Destination</Popup></Marker>}
        
        {routeData && (
          <>
            <MapController routeGeometry={routeData.route_map} />
            
            <Polyline 
              positions={polylinePositions} 
              color="#2563eb" 
              weight={5} 
              opacity={0.8} 
            />

            {routeData.fuel_stops.map((stop, idx) => {
              const hasCoords = typeof stop.lat === 'number' && typeof stop.lng === 'number';
              if (hasCoords) {
                return (
                  <Marker key={idx} position={[stop.lat, stop.lng]} icon={fuelIcon}>
                    <Popup className="custom-popup">
                      <div className="p-1">
                        <p className="font-bold text-slate-900 text-xs uppercase tracking-tight mb-1">{stop.station}</p>
                        <div className="flex items-center gap-2 border-t border-slate-100 pt-1 mt-1">
                            <span className="text-[10px] font-bold text-blue-700">${stop.cost} TOTAL</span>
                            <span className="text-[10px] font-bold text-slate-400">{stop.gallons_purchased} GAL</span>
                        </div>
                      </div>
                    </Popup>
                  </Marker>
                )
              }
              return null;
            })}
          </>
        )}
      </MapContainer>
      
      <div className="absolute top-6 right-6 bg-white text-slate-900 text-[10px] font-bold uppercase tracking-wider px-3 py-2 rounded shadow-xl border border-slate-200 pointer-events-none z-[1000] flex items-center gap-2">
        <div className="w-2 h-2 rounded-full bg-blue-600" />
        Planning Mode Active
      </div>
    </div>
  );
};

export default MapArea;
