import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  MapPin,
  Plus,
  Search,
  Trash2,
  Edit2,
  Eye,
  Upload,
  Download,
  MoreVertical,
  Map,
  Calendar,
  Activity
} from 'lucide-react'
import clsx from 'clsx'
import toast from 'react-hot-toast'

interface AOI {
  id: number
  name: string
  description?: string
  area_sqkm: number
  geometry_type: string
  center_lat: number
  center_lng: number
  created_at: string
  last_analysis?: string
  status: 'active' | 'inactive'
}

const mockAOIs: AOI[] = [
  { id: 1, name: 'Amazon Basin', description: 'Brazilian Amazon rainforest monitoring zone', area_sqkm: 1234.56, geometry_type: 'Polygon', center_lat: -3.4653, center_lng: -62.2159, created_at: '2024-01-05T10:00:00Z', last_analysis: '2024-01-15T14:30:00Z', status: 'active' },
  { id: 2, name: 'Congo Forest', description: 'Central African rainforest region', area_sqkm: 856.32, geometry_type: 'Polygon', center_lat: -0.2280, center_lng: 15.8277, created_at: '2024-01-08T09:00:00Z', last_analysis: '2024-01-14T11:00:00Z', status: 'active' },
  { id: 3, name: 'Borneo Region', description: 'Southeast Asian tropical forest', area_sqkm: 2105.78, geometry_type: 'MultiPolygon', center_lat: 1.4927, center_lng: 115.5993, created_at: '2024-01-10T11:30:00Z', status: 'inactive' },
  { id: 4, name: 'Lake Victoria', description: 'East African lake monitoring', area_sqkm: 425.15, geometry_type: 'Polygon', center_lat: -1.0667, center_lng: 33.0333, created_at: '2024-01-12T14:00:00Z', last_analysis: '2024-01-16T09:00:00Z', status: 'active' }
]

export default function AOIManagement() {
  const [aois, setAOIs] = useState<AOI[]>(mockAOIs)
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedAOI, setSelectedAOI] = useState<AOI | null>(null)
  const [showUploadModal, setShowUploadModal] = useState(false)

  const filteredAOIs = aois.filter(aoi =>
    aoi.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    aoi.description?.toLowerCase().includes(searchQuery.toLowerCase())
  )

  const handleDelete = (id: number) => {
    setAOIs(aois.filter(a => a.id !== id))
    toast.success('AOI deleted')
  }

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    // Simulate upload
    toast.success(`Uploading ${file.name}...`)
    setTimeout(() => {
      const newAOI: AOI = {
        id: Date.now(),
        name: file.name.replace('.geojson', '').replace('.json', ''),
        area_sqkm: Math.random() * 1000,
        geometry_type: 'Polygon',
        center_lat: 0,
        center_lng: 0,
        created_at: new Date().toISOString(),
        status: 'active'
      }
      setAOIs([newAOI, ...aois])
      toast.success('AOI imported successfully!')
    }, 1500)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-gray-900 dark:text-white">
            Areas of Interest
          </h1>
          <p className="text-gray-500 dark:text-gray-400">
            Manage your monitoring regions
          </p>
        </div>
        <div className="flex gap-3">
          <label className="btn-secondary cursor-pointer">
            <Upload className="w-4 h-4 mr-2" />
            Import GeoJSON
            <input
              type="file"
              accept=".geojson,.json"
              onChange={handleFileUpload}
              className="hidden"
            />
          </label>
          <Link to="/map" className="btn-primary">
            <Plus className="w-4 h-4 mr-2" />
            Draw on Map
          </Link>
        </div>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
        <input
          type="text"
          placeholder="Search areas..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="input pl-10"
        />
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="card p-4 text-center">
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{aois.length}</p>
          <p className="text-sm text-gray-500 dark:text-gray-400">Total AOIs</p>
        </div>
        <div className="card p-4 text-center">
          <p className="text-2xl font-bold text-green-600">{aois.filter(a => a.status === 'active').length}</p>
          <p className="text-sm text-gray-500 dark:text-gray-400">Active</p>
        </div>
        <div className="card p-4 text-center">
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {aois.reduce((acc, a) => acc + a.area_sqkm, 0).toFixed(0)}
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-400">Total km²</p>
        </div>
        <div className="card p-4 text-center">
          <p className="text-2xl font-bold text-blue-600">{aois.filter(a => a.last_analysis).length}</p>
          <p className="text-sm text-gray-500 dark:text-gray-400">Analyzed</p>
        </div>
      </div>

      {/* AOI Grid */}
      <div className="grid md:grid-cols-2 gap-4">
        {filteredAOIs.map((aoi, index) => (
          <motion.div
            key={aoi.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05 }}
            className="card overflow-hidden hover:shadow-md transition-shadow"
          >
            {/* Map Preview (placeholder) */}
            <div className="h-32 bg-gradient-to-br from-primary-500/20 to-forest-500/20 relative">
              <div className="absolute inset-0 flex items-center justify-center">
                <Map className="w-12 h-12 text-primary-600/30" />
              </div>
              <div className="absolute top-2 right-2">
                <span className={clsx(
                  'badge',
                  aoi.status === 'active' ? 'badge-success' : 'badge-warning'
                )}>
                  {aoi.status}
                </span>
              </div>
            </div>

            <div className="p-4">
              <div className="flex items-start justify-between">
                <div className="min-w-0">
                  <h3 className="font-semibold text-gray-900 dark:text-white truncate">
                    {aoi.name}
                  </h3>
                  {aoi.description && (
                    <p className="text-sm text-gray-500 dark:text-gray-400 truncate mt-1">
                      {aoi.description}
                    </p>
                  )}
                </div>
                <button className="p-1 hover:bg-gray-100 dark:hover:bg-gray-700 rounded">
                  <MoreVertical className="w-5 h-5 text-gray-500" />
                </button>
              </div>

              <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-gray-500 dark:text-gray-400">Area</p>
                  <p className="font-medium text-gray-900 dark:text-white">
                    {aoi.area_sqkm.toFixed(2)} km²
                  </p>
                </div>
                <div>
                  <p className="text-gray-500 dark:text-gray-400">Type</p>
                  <p className="font-medium text-gray-900 dark:text-white">
                    {aoi.geometry_type}
                  </p>
                </div>
                <div>
                  <p className="text-gray-500 dark:text-gray-400">Created</p>
                  <p className="font-medium text-gray-900 dark:text-white">
                    {new Date(aoi.created_at).toLocaleDateString()}
                  </p>
                </div>
                <div>
                  <p className="text-gray-500 dark:text-gray-400">Last Analysis</p>
                  <p className="font-medium text-gray-900 dark:text-white">
                    {aoi.last_analysis 
                      ? new Date(aoi.last_analysis).toLocaleDateString()
                      : 'Never'
                    }
                  </p>
                </div>
              </div>

              <div className="mt-4 flex gap-2">
                <Link
                  to="/map"
                  className="btn-secondary flex-1 justify-center text-sm py-2"
                >
                  <Eye className="w-4 h-4 mr-1" />
                  View
                </Link>
                <Link
                  to="/analytics"
                  className="btn-primary flex-1 justify-center text-sm py-2"
                >
                  <Activity className="w-4 h-4 mr-1" />
                  Analyze
                </Link>
                <button
                  onClick={() => handleDelete(aoi.id)}
                  className="p-2 rounded-lg border border-red-200 dark:border-red-900 hover:bg-red-50 dark:hover:bg-red-900/30"
                >
                  <Trash2 className="w-4 h-4 text-red-600 dark:text-red-400" />
                </button>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {filteredAOIs.length === 0 && (
        <div className="text-center py-12 card">
          <MapPin className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 dark:text-white">No areas found</h3>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Draw an area on the map or upload a GeoJSON file
          </p>
          <Link to="/map" className="btn-primary mt-4 inline-flex">
            <Plus className="w-4 h-4 mr-2" />
            Create AOI
          </Link>
        </div>
      )}
    </div>
  )
}
