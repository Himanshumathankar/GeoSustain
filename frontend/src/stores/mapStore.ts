import { create } from 'zustand'

export interface AOI {
  id: number
  name: string
  description?: string
  geometry_type: string
  geojson: object
  area_sqkm: number
  center_lat: number
  center_lng: number
  created_at: string
}

export interface MapLayer {
  id: string
  name: string
  type: 'base' | 'overlay' | 'ndvi' | 'ndwi' | 'deforestation' | 'lulc'
  visible: boolean
  opacity: number
  url?: string
  data?: object
  colorScale?: string[]
}

interface MapState {
  // Map viewport
  center: [number, number]
  zoom: number
  
  // AOIs
  aois: AOI[]
  selectedAOI: AOI | null
  isDrawingMode: boolean
  drawnGeometry: object | null
  
  // Layers
  layers: MapLayer[]
  baseLayer: string
  
  // Analysis overlays
  ndviOverlay: object | null
  ndwiOverlay: object | null
  deforestationOverlay: object | null
  lulcOverlay: object | null
  
  // Time controls
  selectedDate: Date
  dateRange: { start: Date; end: Date }
  isCompareMode: boolean
  compareDate: Date | null
  
  // UI state
  isSidebarOpen: boolean
  activePanel: 'layers' | 'analysis' | 'tools' | 'legend' | null
  
  // Actions
  setCenter: (center: [number, number]) => void
  setZoom: (zoom: number) => void
  setAOIs: (aois: AOI[]) => void
  selectAOI: (aoi: AOI | null) => void
  setDrawingMode: (isDrawing: boolean) => void
  setDrawnGeometry: (geometry: object | null) => void
  addLayer: (layer: MapLayer) => void
  removeLayer: (layerId: string) => void
  toggleLayerVisibility: (layerId: string) => void
  setLayerOpacity: (layerId: string, opacity: number) => void
  setBaseLayer: (layerId: string) => void
  setNDVIOverlay: (data: object | null) => void
  setNDWIOverlay: (data: object | null) => void
  setDeforestationOverlay: (data: object | null) => void
  setLULCOverlay: (data: object | null) => void
  setSelectedDate: (date: Date) => void
  setDateRange: (range: { start: Date; end: Date }) => void
  setCompareMode: (enabled: boolean) => void
  setCompareDate: (date: Date | null) => void
  toggleSidebar: () => void
  setActivePanel: (panel: 'layers' | 'analysis' | 'tools' | 'legend' | null) => void
}

const defaultLayers: MapLayer[] = [
  {
    id: 'osm',
    name: 'OpenStreetMap',
    type: 'base',
    visible: true,
    opacity: 1,
    url: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'
  },
  {
    id: 'satellite',
    name: 'Satellite',
    type: 'base',
    visible: false,
    opacity: 1,
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
  },
  {
    id: 'terrain',
    name: 'Terrain',
    type: 'base',
    visible: false,
    opacity: 1,
    url: 'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png'
  },
  {
    id: 'dark',
    name: 'Dark',
    type: 'base',
    visible: false,
    opacity: 1,
    url: 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
  }
]

export const useMapStore = create<MapState>((set) => ({
  // Initial state
  center: [20.5937, 78.9629], // India center
  zoom: 5,
  
  aois: [],
  selectedAOI: null,
  isDrawingMode: false,
  drawnGeometry: null,
  
  layers: defaultLayers,
  baseLayer: 'osm',
  
  ndviOverlay: null,
  ndwiOverlay: null,
  deforestationOverlay: null,
  lulcOverlay: null,
  
  selectedDate: new Date(),
  dateRange: {
    start: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000),
    end: new Date()
  },
  isCompareMode: false,
  compareDate: null,
  
  isSidebarOpen: true,
  activePanel: 'layers',

  // Actions
  setCenter: (center) => set({ center }),
  setZoom: (zoom) => set({ zoom }),
  setAOIs: (aois) => set({ aois }),
  selectAOI: (aoi) => set({ selectedAOI: aoi }),
  setDrawingMode: (isDrawingMode) => set({ isDrawingMode }),
  setDrawnGeometry: (drawnGeometry) => set({ drawnGeometry }),
  
  addLayer: (layer) =>
    set((state) => ({
      layers: [...state.layers, layer]
    })),
  
  removeLayer: (layerId) =>
    set((state) => ({
      layers: state.layers.filter((l) => l.id !== layerId)
    })),
  
  toggleLayerVisibility: (layerId) =>
    set((state) => ({
      layers: state.layers.map((l) =>
        l.id === layerId ? { ...l, visible: !l.visible } : l
      )
    })),
  
  setLayerOpacity: (layerId, opacity) =>
    set((state) => ({
      layers: state.layers.map((l) =>
        l.id === layerId ? { ...l, opacity } : l
      )
    })),
  
  setBaseLayer: (layerId) =>
    set((state) => ({
      baseLayer: layerId,
      layers: state.layers.map((l) =>
        l.type === 'base'
          ? { ...l, visible: l.id === layerId }
          : l
      )
    })),
  
  setNDVIOverlay: (ndviOverlay) => set({ ndviOverlay }),
  setNDWIOverlay: (ndwiOverlay) => set({ ndwiOverlay }),
  setDeforestationOverlay: (deforestationOverlay) => set({ deforestationOverlay }),
  setLULCOverlay: (lulcOverlay) => set({ lulcOverlay }),
  
  setSelectedDate: (selectedDate) => set({ selectedDate }),
  setDateRange: (dateRange) => set({ dateRange }),
  setCompareMode: (isCompareMode) => set({ isCompareMode }),
  setCompareDate: (compareDate) => set({ compareDate }),
  
  toggleSidebar: () => set((state) => ({ isSidebarOpen: !state.isSidebarOpen })),
  setActivePanel: (activePanel) => set({ activePanel })
}))
