import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  FileText,
  Download,
  Trash2,
  Calendar,
  Clock,
  Loader2,
  Plus,
  Search,
  Filter,
  CheckCircle,
  XCircle,
  AlertCircle
} from 'lucide-react'
import toast from 'react-hot-toast'
import clsx from 'clsx'

interface Report {
  id: number
  title: string
  type: string
  status: 'completed' | 'generating' | 'failed'
  created_at: string
  file_size?: string
  aoi_count: number
}

const mockReports: Report[] = [
  { id: 1, title: 'Amazon Basin Q4 Analysis', type: 'Comprehensive', status: 'completed', created_at: '2024-01-15T10:30:00Z', file_size: '2.4 MB', aoi_count: 3 },
  { id: 2, title: 'Monthly NDVI Summary', type: 'NDVI', status: 'completed', created_at: '2024-01-10T14:20:00Z', file_size: '1.1 MB', aoi_count: 5 },
  { id: 3, title: 'Deforestation Alert Report', type: 'Alert', status: 'generating', created_at: '2024-01-16T09:00:00Z', aoi_count: 2 },
  { id: 4, title: 'Water Body Analysis', type: 'NDWI', status: 'failed', created_at: '2024-01-14T16:45:00Z', aoi_count: 1 }
]

const reportTypes = ['All Types', 'Comprehensive', 'NDVI', 'NDWI', 'Alert', 'LULC']

export default function Reports() {
  const [reports, setReports] = useState<Report[]>(mockReports)
  const [searchQuery, setSearchQuery] = useState('')
  const [filterType, setFilterType] = useState('All Types')
  const [isCreating, setIsCreating] = useState(false)

  const filteredReports = reports.filter(report => {
    const matchesSearch = report.title.toLowerCase().includes(searchQuery.toLowerCase())
    const matchesType = filterType === 'All Types' || report.type === filterType
    return matchesSearch && matchesType
  })

  const handleDelete = (id: number) => {
    setReports(reports.filter(r => r.id !== id))
    toast.success('Report deleted')
  }

  const handleDownload = (report: Report) => {
    if (report.status === 'completed') {
      toast.success(`Downloading ${report.title}...`)
    } else {
      toast.error('Report is not ready for download')
    }
  }

  const handleCreateReport = () => {
    setIsCreating(true)
    // Simulate report creation
    setTimeout(() => {
      const newReport: Report = {
        id: Date.now(),
        title: 'New Analysis Report',
        type: 'Comprehensive',
        status: 'generating',
        created_at: new Date().toISOString(),
        aoi_count: 2
      }
      setReports([newReport, ...reports])
      setIsCreating(false)
      toast.success('Report generation started')
    }, 1000)
  }

  const getStatusIcon = (status: Report['status']) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'generating':
        return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-500" />
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-gray-900 dark:text-white">
            Reports
          </h1>
          <p className="text-gray-500 dark:text-gray-400">
            Generate and download analysis reports
          </p>
        </div>
        <button
          onClick={handleCreateReport}
          disabled={isCreating}
          className="btn-primary"
        >
          {isCreating ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Creating...
            </>
          ) : (
            <>
              <Plus className="w-4 h-4 mr-2" />
              New Report
            </>
          )}
        </button>
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-4">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            placeholder="Search reports..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="input pl-10"
          />
        </div>
        <select
          value={filterType}
          onChange={(e) => setFilterType(e.target.value)}
          className="input w-full sm:w-48"
        >
          {reportTypes.map((type) => (
            <option key={type} value={type}>{type}</option>
          ))}
        </select>
      </div>

      {/* Reports Grid */}
      <div className="grid gap-4">
        {filteredReports.map((report, index) => (
          <motion.div
            key={report.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05 }}
            className="card p-4 sm:p-6"
          >
            <div className="flex flex-col sm:flex-row sm:items-center gap-4">
              <div className="flex items-center gap-4 flex-1">
                <div className="p-3 bg-primary-100 dark:bg-primary-900/30 rounded-lg">
                  <FileText className="w-6 h-6 text-primary-600 dark:text-primary-400" />
                </div>
                <div className="min-w-0 flex-1">
                  <h3 className="font-semibold text-gray-900 dark:text-white truncate">
                    {report.title}
                  </h3>
                  <div className="flex flex-wrap items-center gap-x-4 gap-y-1 mt-1 text-sm text-gray-500 dark:text-gray-400">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-4 h-4" />
                      {new Date(report.created_at).toLocaleDateString()}
                    </span>
                    <span className="badge bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300">
                      {report.type}
                    </span>
                    <span>{report.aoi_count} AOI{report.aoi_count > 1 ? 's' : ''}</span>
                    {report.file_size && <span>{report.file_size}</span>}
                  </div>
                </div>
              </div>
              
              <div className="flex items-center gap-3 sm:gap-4">
                <div className="flex items-center gap-2">
                  {getStatusIcon(report.status)}
                  <span className={clsx(
                    'text-sm font-medium capitalize',
                    report.status === 'completed' ? 'text-green-600 dark:text-green-400' :
                    report.status === 'generating' ? 'text-blue-600 dark:text-blue-400' :
                    'text-red-600 dark:text-red-400'
                  )}>
                    {report.status}
                  </span>
                </div>
                
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleDownload(report)}
                    disabled={report.status !== 'completed'}
                    className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed"
                    title="Download"
                  >
                    <Download className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                  </button>
                  <button
                    onClick={() => handleDelete(report.id)}
                    className="p-2 rounded-lg hover:bg-red-100 dark:hover:bg-red-900/30"
                    title="Delete"
                  >
                    <Trash2 className="w-5 h-5 text-red-600 dark:text-red-400" />
                  </button>
                </div>
              </div>
            </div>
          </motion.div>
        ))}

        {filteredReports.length === 0 && (
          <div className="text-center py-12">
            <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 dark:text-white">No reports found</h3>
            <p className="text-gray-500 dark:text-gray-400 mt-1">
              Create a new report to get started
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
