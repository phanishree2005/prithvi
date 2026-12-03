"use client";

import { useState, useEffect } from "react";
import dynamic from "next/dynamic";
import { Thermometer, CloudRain, Activity, Info, TrendingUp } from "lucide-react";
import CopilotChat from "@/components/CopilotChat";
import ForecastChart from "@/components/ForecastChart";
import LiveAlerts from "@/components/LiveAlerts";

// Dynamically import Map component to avoid SSR issues with Leaflet
const MapWithNoSSR = dynamic(() => import("@/components/Map"), {
  ssr: false,
  loading: () => <div className="h-full w-full bg-slate-800 animate-pulse rounded-xl border border-slate-700 flex items-center justify-center text-slate-500">Loading Map...</div>
});

export default function Home() {
  const [selectedRegion, setSelectedRegion] = useState<any>(null);
  const [tempDelta, setTempDelta] = useState<number>(0);
  const [rainDelta, setRainDelta] = useState<number>(0);
  const [activeTab, setActiveTab] = useState<"dashboard" | "copilot">("dashboard");
  
  const [regions, setRegions] = useState<any[]>([]);
  const [forecast, setForecast] = useState<any[]>([]);

  // Fetch Regions from backend
  useEffect(() => {
    async function fetchRegions() {
      try {
        const protocol = window.location.protocol;
        const host = window.location.hostname;
        const res = await fetch(`${protocol}//${host}:8000/api/v1/geospatial/regions`);
        if (res.ok) {
            const data = await res.json();
            if (Array.isArray(data)) {
                setRegions(data);
            }
        } else {
            console.error("Failed to fetch regions, status:", res.status);
        }
      } catch (e) {
        console.error("Failed to fetch regions", e);
      }
    }
    fetchRegions();
  }, []);

  // Fetch Forecasts/Simulation from backend
  useEffect(() => {
    async function fetchSimulation() {
      if (!selectedRegion) return;
      try {
        const protocol = window.location.protocol;
        const host = window.location.hostname;
        const res = await fetch(`${protocol}//${host}:8000/api/v1/simulation/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            region_id: selectedRegion.id,
            days: 7,
            deltas: {
              temp_delta_c: tempDelta,
              rainfall_delta_pct: rainDelta
            }
          })
        });
        
        if (res.ok) {
          const data = await res.json();
          // Map backend format to chart format
          const formatted = data.map((d: any, idx: number) => ({
            day: `Day ${idx + 1}`,
            temp: d.temperature_c,
            rain: d.rainfall_mm
          }));
          setForecast(formatted);
        }
      } catch (e) {
        console.error("Failed to fetch simulation", e);
      }
    }
    
    fetchSimulation();
  }, [selectedRegion, tempDelta, rainDelta]);

  return (
    <main className="min-h-screen bg-slate-950 text-slate-200 p-6 flex flex-col font-sans">
      <header className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-cyan-500">
            PRITHVI
          </h1>
          <p className="text-sm text-slate-400 mt-1">Digital Twin Platform for Climate Intelligence</p>
        </div>
        <div className="flex space-x-4">
          <button 
            onClick={() => setActiveTab("dashboard")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors border ${activeTab === 'dashboard' ? 'bg-slate-700 border-slate-600 text-white' : 'bg-slate-800 border-slate-700 text-slate-400 hover:bg-slate-700'}`}
          >
            Executive Dashboard
          </button>
          <button 
            onClick={() => setActiveTab("copilot")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors border ${activeTab === 'copilot' ? 'bg-emerald-600 border-emerald-500 text-white' : 'bg-slate-800 border-slate-700 text-emerald-500 hover:bg-slate-700'}`}
          >
            AI Copilot Mode
          </button>
        </div>
      </header>

      <div className="flex-1 grid grid-cols-1 xl:grid-cols-4 gap-6">
        
        {/* Left Column: Live Alerts always visible */}
        <div className="xl:col-span-1 flex flex-col space-y-6">
            <LiveAlerts />
            
            {activeTab === 'dashboard' && (
              <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 shadow-xl text-sm text-slate-400">
                <Info className="w-4 h-4 mb-2 inline-block text-emerald-400 mr-2" />
                Select regions on the map to run real-time predictive simulations using the backend XGBoost engine.
              </div>
            )}
        </div>

        {/* Center/Right Column */}
        <div className="xl:col-span-3 flex flex-col space-y-6">
            
            {activeTab === 'dashboard' ? (
              <>
                {/* Map Area */}
                <div className="h-[400px]">
                    <MapWithNoSSR selectedRegion={selectedRegion} onRegionSelect={setSelectedRegion} regions={regions} />
                </div>
                
                {/* Control Panel Section */}
                <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-2xl flex flex-col lg:flex-row gap-6">
                    
                    {/* Left Side: Simulation Controls */}
                    <div className="flex-1 space-y-6">
                        <div>
                            <h2 className="text-xl font-semibold text-slate-100 flex items-center">
                            <Activity className="w-5 h-5 mr-2 text-emerald-400" />
                            Regional Analysis
                            </h2>
                            <div className="mt-4 p-4 bg-slate-800/50 rounded-lg border border-slate-700">
                            {selectedRegion ? (
                                <>
                                <h3 className="text-lg font-medium text-emerald-300">{selectedRegion.name}</h3>
                                <p className="text-sm text-slate-400 mt-1">Status: Active monitoring via XGBoost & LSTM</p>
                                </>
                            ) : (
                                <div className="flex items-center text-slate-400 text-sm">
                                <Info className="w-4 h-4 mr-2" />
                                Select a region on the map to view data.
                                </div>
                            )}
                            </div>
                        </div>

                        <div className={`transition-opacity duration-300 ${!selectedRegion ? 'opacity-50 pointer-events-none' : 'opacity-100'}`}>
                            <h2 className="text-lg font-semibold text-slate-100 mb-4">Scenario Simulation</h2>
                            
                            <div className="space-y-5">
                            <div className="space-y-2">
                                <div className="flex justify-between items-center text-sm">
                                <label className="flex items-center text-slate-300"><Thermometer className="w-4 h-4 mr-2 text-rose-400" /> Temperature Delta</label>
                                <span className="text-rose-400 font-mono">{tempDelta > 0 ? '+' : ''}{tempDelta}°C</span>
                                </div>
                                <input 
                                type="range" min="-5" max="5" step="0.5" 
                                value={tempDelta}
                                onChange={(e) => setTempDelta(parseFloat(e.target.value))}
                                className="w-full accent-rose-500 bg-slate-800 h-2 rounded-lg appearance-none cursor-pointer"
                                />
                            </div>

                            <div className="space-y-2">
                                <div className="flex justify-between items-center text-sm">
                                <label className="flex items-center text-slate-300"><CloudRain className="w-4 h-4 mr-2 text-cyan-400" /> Rainfall Delta</label>
                                <span className="text-cyan-400 font-mono">{rainDelta > 0 ? '+' : ''}{rainDelta}%</span>
                                </div>
                                <input 
                                type="range" min="-50" max="50" step="5"
                                value={rainDelta}
                                onChange={(e) => setRainDelta(parseFloat(e.target.value))}
                                className="w-full accent-cyan-500 bg-slate-800 h-2 rounded-lg appearance-none cursor-pointer"
                                />
                            </div>
                            </div>
                        </div>
                    </div>

                    {/* Right Side: Charts */}
                    <div className={`flex-[2] transition-opacity duration-300 ${!selectedRegion ? 'opacity-50 pointer-events-none' : 'opacity-100'}`}>
                        <h2 className="text-lg font-semibold text-slate-100 mb-2 flex items-center">
                            <TrendingUp className="w-5 h-5 mr-2 text-emerald-400" />
                            7-Day Climate Projection
                        </h2>
                        <ForecastChart data={forecast} />
                    </div>
                </div>
              </>
            ) : (
              <div className="flex-1 min-h-[600px] flex flex-col">
                <CopilotChat regionName={selectedRegion?.name} />
              </div>
            )}
        </div>

      </div>
    </main>
  );
}
