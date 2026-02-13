import { useState, useCallback, useEffect, useRef } from 'react'
import { MapContainer, TileLayer, GeoJSON, useMap, useMapEvents, FeatureGroup } from 'react-leaflet'
import { EditControl } from 'react-leaflet-draw'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Layers,
  ChevronLeft,
  ChevronRight,
  Leaf,
  Droplets,
  TreeDeciduous,
  Grid3X3,
  Calendar,
  Play,
  Pause,
  Eye,
  EyeOff,
  Upload,
  Download,
  Maximize2,
  Settings2,
  Info,
  ZoomIn,
  ZoomOut,
  LocateFixed,
  Ruler
} from 'lucide-react'
import { useMapStore } from '@/stores/mapStore'
import clsx from 'clsx'
import toast from 'react-hot-toast'
import type { FeatureCollection } from 'geojson'
import type L from 'leaflet'

// Map control panel tabs
const analysisTypes = [
  { id: 'ndvi', name: 'NDVI', icon: Leaf, color: 'bg-green-500', description: 'Vegetation Health' },
  { id: 'ndwi', name: 'NDWI', icon: Droplets, color: 'bg-blue-500', description: 'Water Index' },
  { id: 'deforestation', name: 'Deforestation', icon: TreeDeciduous, color: 'bg-amber-600', description: 'Forest Change' },
  { id: 'lulc', name: 'LULC', icon: Grid3X3, color: 'bg-purple-500', description: 'Land Use' }
]

// Base map options
const baseMaps = [
  { id: 'osm', name: 'OpenStreetMap', url: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png' },
  { id: 'satellite', name: 'Satellite', url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}' },
  { id: 'terrain', name: 'Terrain', url: 'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png' },
  { id: 'dark', name: 'Dark', url: 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png' }
]

// NDVI color scale
const ndviGradient = [
  { value: -0.2, color: '#8B4513' },  // Bare soil
  { value: 0, color: '#D2691E' },
  { value: 0.2, color: '#FFD700' },   // Sparse vegetation
  { value: 0.4, color: '#9ACD32' },
  { value: 0.6, color: '#228B22' },   // Dense vegetation
  { value: 0.8, color: '#006400' },
  { value: 1.0, color: '#004D00' }
]

// Map event handler component
function MapEventHandler({ onLocationFound }: { onLocationFound: (latlng: L.LatLng) => void }) {
  const map = useMapEvents({
    locationfound: (e) => {
      onLocationFound(e.latlng)
      map.flyTo(e.latlng, 13)
    }
  })
  return null
}

// Custom map controls
function MapControls({ onLocate }: { onLocate: () => void }) {
  const map = useMap()
  
  return (
    <div className="absolute right-4 top-20 z-[1000] flex flex-col gap-2">
      <button
        onClick={() => map.zoomIn()}
        className="map-control p-2 hover:bg-gray-100 dark:hover:bg-gray-700"
        title="Zoom in"
      >
        <ZoomIn className="w-5 h-5 text-gray-700 dark:text-gray-300" />
      </button>
      <button
        onClick={() => map.zoomOut()}
        className="map-control p-2 hover:bg-gray-100 dark:hover:bg-gray-700"
        title="Zoom out"
      >
        <ZoomOut className="w-5 h-5 text-gray-700 dark:text-gray-300" />
      </button>
      <button
        onClick={onLocate}
        className="map-control p-2 hover:bg-gray-100 dark:hover:bg-gray-700"
        title="My location"
      >
        <LocateFixed className="w-5 h-5 text-gray-700 dark:text-gray-300" />
      </button>
    </div>
  )
}

export default function MapView() {
  const mapRef = useRef<L.Map>(null)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [activeTab, setActiveTab] = useState<'layers' | 'analysis' | 'aoi'>('layers')
  const [selectedBaseMap, setSelectedBaseMap] = useState('satellite')
  const [selectedAnalysis, setSelectedAnalysis] = useState<string | null>(null)
  const [overlayOpacity, setOverlayOpacity] = useState(0.7)
  const [isDrawing, setIsDrawing] = useState(false)
  const [drawnFeatures, setDrawnFeatures] = useState<FeatureCollection | null>(null)
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0])
  const [isTimeLapse, setIsTimeLapse] = useState(false)
  
  const { aois, selectedAOI, selectAOI, setDrawnGeometry } = useMapStore()

  const handleLocate = () => {
    if (mapRef.current) {
      mapRef.current.locate()
    }
  }

  const handleLocationFound = (latlng: L.LatLng) => {
    toast.success(`Located: ${latlng.lat.toFixed(4)}, ${latlng.lng.toFixed(4)}`)
  }

  const handleCreated = (e: L.DrawEvents.Created) => {
    const layer = e.layer
    const geoJSON = layer.toGeoJSON()
    setDrawnGeometry(geoJSON)
    toast.success('Area drawn! Click "Run Analysis" to process.')
  }

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    const reader = new FileReader()
    reader.onload = (event) => {
      try {
        const geojson = JSON.parse(event.target?.result as string)
        setDrawnFeatures(geojson)
        toast.success('GeoJSON loaded successfully!')
      } catch {
        toast.error('Invalid GeoJSON file')
      }
    }
    reader.readAsText(file)
  }

  const runAnalysis = () => {
    if (!selectedAnalysis) {
      toast.error('Please select an analysis type')
      return
    }
    toast.success(`Running ${selectedAnalysis.toUpperCase()} analysis...`)
    // API call would go here
  }

  return (
    <div className="h-[calc(100vh-8rem)] flex relative">
      {/* Map Container */}
      <div className="flex-1 relative">
        <MapContainer
          center={[20.5937, 78.9629]}
          zoom={5}
          className="w-full h-full"
          ref={mapRef}
          zoomControl={false}
        >
          {/* Base Layer */}
          <TileLayer
            url={baseMaps.find(b => b.id === selectedBaseMap)?.url || baseMaps[0].url}
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          />

          {/* Drawing Controls */}
          <FeatureGroup>
            <EditControl
              position="topleft"
              onCreated={handleCreated}
              draw={{
                rectangle: true,
                polygon: true,
                circle: false,
                circlemarker: false,
                marker: false,
                polyline: false
              }}
            />
          </FeatureGroup>

          {/* Uploaded GeoJSON */}
          {drawnFeatures && (
            <GeoJSON
              data={drawnFeatures}
              style={{
                color: '#22c55e',
                weight: 2,
                fillOpacity: 0.2
              }}
            />
          )}

          {/* Event Handlers */}
          <MapEventHandler onLocationFound={handleLocationFound} />
          <MapControls onLocate={handleLocate} />
        </MapContainer>

        {/* Sidebar Toggle */}
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className={clsx(
            'absolute top-4 z-[1000] bg-white dark:bg-gray-800 rounded-lg shadow-lg p-2 transition-all',
            sidebarOpen ? 'left-[340px]' : 'left-4'
          )}
        >
          {sidebarOpen ? <ChevronLeft className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
        </button>

        {/* Bottom Time Controls */}
        <div className="absolute bottom-4 left-1/2 -translate-x-1/2 z-[1000]">
          <div className="bg-white/90 dark:bg-gray-800/90 backdrop-blur-lg rounded-xl shadow-lg p-4 flex items-center gap-4">
            <button
              onClick={() => setIsTimeLapse(!isTimeLapse)}
              className={clsx(
                'p-2 rounded-lg',
                isTimeLapse ? 'bg-primary-500 text-white' : 'bg-gray-100 dark:bg-gray-700'
              )}
            >
              {isTimeLapse ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
            </button>
            
            <div className="flex items-center gap-2">
              <Calendar className="w-5 h-5 text-gray-500" />
              <input
                type="date"
                value={selectedDate}
                onChange={(e) => setSelectedDate(e.target.value)}
                className="bg-transparent border-none text-sm font-medium text-gray-700 dark:text-gray-300 focus:outline-none"
              />
            </div>

            <input
              type="range"
              min="0"
              max="100"
              className="w-48"
              title="Timeline slider"
            />

            <span className="text-sm text-gray-500 dark:text-gray-400">
              {selectedDate}
            </span>
          </div>
        </div>
      </div>

      {/* Sidebar Panel */}
      <AnimatePresence>
        {sidebarOpen && (
          <motion.div
            initial={{ x: -320, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: -320, opacity: 0 }}
            className="absolute left-0 top-0 bottom-0 w-80 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 z-[1001] overflow-hidden flex flex-col"
          >
            {/* Tabs */}
            <div className="flex border-b border-gray-200 dark:border-gray-700">
              {['layers', 'analysis', 'aoi'].map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab as typeof activeTab)}
                  className={clsx(
                    'flex-1 px-4 py-3 text-sm font-medium capitalize transition-colors',
                    activeTab === tab
                      ? 'text-primary-600 dark:text-primary-400 border-b-2 border-primary-500'
                      : 'text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300'
                  )}
                >
                  {tab === 'aoi' ? 'AOI' : tab}
                </button>
              ))}
            </div>

            {/* Tab Content */}
            <div className="flex-1 overflow-y-auto p-4">
              {activeTab === 'layers' && (
                <div className="space-y-6">
                  {/* Base Maps */}
                  <div>
                    <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-3">Base Map</h3>
                    <div className="grid grid-cols-2 gap-2">
                      {baseMaps.map((base) => (
                        <button
                          key={base.id}
                          onClick={() => setSelectedBaseMap(base.id)}
                          className={clsx(
                            'p-3 rounded-lg border text-sm font-medium transition-all',
                            selectedBaseMap === base.id
                              ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20 text-primary-700 dark:text-primary-400'
                              : 'border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-gray-300'
                          )}
                        >
                          {base.name}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Overlay Opacity */}
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="text-sm font-semibold text-gray-900 dark:text-white">Overlay Opacity</h3>
                      <span className="text-sm text-gray-500">{Math.round(overlayOpacity * 100)}%</span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max="100"
                      value={overlayOpacity * 100}
                      onChange={(e) => setOverlayOpacity(Number(e.target.value) / 100)}
                      className="w-full"
                    />
                  </div>

                  {/* Legend */}
                  <div>
                    <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-3">NDVI Legend</h3>
                    <div className="space-y-1">
                      {ndviGradient.map((item, index) => (
                        <div key={index} className="flex items-center gap-2">
                          <div
                            className="w-6 h-4 rounded"
                            style={{ backgroundColor: item.color }}
                          />
                          <span className="text-xs text-gray-600 dark:text-gray-400">
                            {item.value.toFixed(1)}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {activeTab === 'analysis' && (
                <div className="space-y-4">
                  <h3 className="text-sm font-semibold text-gray-900 dark:text-white">Select Analysis Type</h3>
                  
                  {analysisTypes.map((type) => (
                    <button
                      key={type.id}
                      onClick={() => setSelectedAnalysis(type.id)}
                      className={clsx(
                        'w-full p-4 rounded-lg border transition-all flex items-center gap-3',
                        selectedAnalysis === type.id
                          ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
                          : 'border-gray-200 dark:border-gray-700 hover:border-gray-300'
                      )}
                    >
                      <div className={clsx('p-2 rounded-lg', type.color)}>
                        <type.icon className="w-5 h-5 text-white" />
                      </div>
                      <div className="text-left">
                        <p className="font-medium text-gray-900 dark:text-white">{type.name}</p>
                        <p className="text-sm text-gray-500 dark:text-gray-400">{type.description}</p>
                      </div>
                    </button>
                  ))}

                  <div className="pt-4 border-t border-gray-200 dark:border-gray-700">
                    <button
                      onClick={runAnalysis}
                      disabled={!selectedAnalysis}
                      className="btn-primary w-full justify-center"
                    >
                      Run Analysis
                    </button>
                  </div>
                </div>
              )}

              {activeTab === 'aoi' && (
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-semibold text-gray-900 dark:text-white">Areas of Interest</h3>
                    <label className="btn-secondary text-xs py-1 px-2 cursor-pointer">
                      <Upload className="w-4 h-4 mr-1" />
                      Upload
                      <input
                        type="file"
                        accept=".geojson,.json"
                        onChange={handleFileUpload}
                        className="hidden"
                      />
                    </label>
                  </div>

                  <p className="text-sm text-gray-500 dark:text-gray-400">
                    Draw a polygon on the map or upload a GeoJSON file to define your area of interest.
                  </p>

                  {/* Mock AOI List */}
                  <div className="space-y-2">
                    {[
                      { id: 1, name: 'Amazon Basin', area: '1,234 km²' },
                      { id: 2, name: 'Congo Forest', area: '856 km²' },
                      { id: 3, name: 'Borneo Region', area: '2,105 km²' }
                    ].map((aoi) => (
                      <div
                        key={aoi.id}
                        className="p-3 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-primary-500 cursor-pointer transition-colors"
                      >
                        <div className="flex items-center justify-between">
                          <p className="font-medium text-gray-900 dark:text-white">{aoi.name}</p>
                          <span className="text-xs text-gray-500">{aoi.area}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
