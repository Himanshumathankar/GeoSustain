import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Bell,
  AlertTriangle,
  AlertCircle,
  Info,
  CheckCircle,
  Plus,
  Trash2,
  Edit2,
  Clock,
  MapPin,
  Filter,
  Search,
  X,
  Settings
} from 'lucide-react'
import clsx from 'clsx'
import toast from 'react-hot-toast'

interface Alert {
  id: number
  name: string
  type: 'ndvi' | 'ndwi' | 'deforestation' | 'custom'
  condition: string
  threshold: number
  aoi_name: string
  status: 'active' | 'paused' | 'triggered'
  last_triggered?: string
  created_at: string
}

interface AlertLog {
  id: number
  alert_name: string
  message: string
  severity: 'critical' | 'warning' | 'info'
  timestamp: string
  acknowledged: boolean
}

const mockAlerts: Alert[] = [
  { id: 1, name: 'Low NDVI Alert', type: 'ndvi', condition: 'below', threshold: 0.3, aoi_name: 'Amazon Basin', status: 'active', created_at: '2024-01-10T10:00:00Z' },
  { id: 2, name: 'Water Level Drop', type: 'ndwi', condition: 'below', threshold: 0.2, aoi_name: 'Lake Victoria', status: 'triggered', last_triggered: '2024-01-15T08:30:00Z', created_at: '2024-01-05T14:00:00Z' },
  { id: 3, name: 'Deforestation Detection', type: 'deforestation', condition: 'above', threshold: 5, aoi_name: 'Congo Forest', status: 'active', created_at: '2024-01-12T09:00:00Z' }
]

const mockLogs: AlertLog[] = [
  { id: 1, alert_name: 'Low NDVI Alert', message: 'NDVI dropped to 0.28 in Amazon Basin sector 3', severity: 'critical', timestamp: '2024-01-16T14:30:00Z', acknowledged: false },
  { id: 2, alert_name: 'Water Level Drop', message: 'NDWI decreased by 15% in Lake Victoria', severity: 'warning', timestamp: '2024-01-15T08:30:00Z', acknowledged: true },
  { id: 3, alert_name: 'Deforestation Detection', message: 'New satellite imagery processed', severity: 'info', timestamp: '2024-01-14T16:00:00Z', acknowledged: true },
  { id: 4, alert_name: 'Low NDVI Alert', message: 'NDVI recovered to 0.45 in monitored region', severity: 'info', timestamp: '2024-01-13T11:20:00Z', acknowledged: true }
]

export default function Alerts() {
  const [activeTab, setActiveTab] = useState<'alerts' | 'logs'>('alerts')
  const [alerts, setAlerts] = useState<Alert[]>(mockAlerts)
  const [logs, setLogs] = useState<AlertLog[]>(mockLogs)
  const [searchQuery, setSearchQuery] = useState('')
  const [showCreateModal, setShowCreateModal] = useState(false)

  const getSeverityIcon = (severity: AlertLog['severity']) => {
    switch (severity) {
      case 'critical':
        return <AlertCircle className="w-5 h-5 text-red-500" />
      case 'warning':
        return <AlertTriangle className="w-5 h-5 text-amber-500" />
      case 'info':
        return <Info className="w-5 h-5 text-blue-500" />
    }
  }

  const handleToggleAlert = (id: number) => {
    setAlerts(alerts.map(alert => 
      alert.id === id 
        ? { ...alert, status: alert.status === 'active' ? 'paused' : 'active' }
        : alert
    ))
    toast.success('Alert status updated')
  }

  const handleDeleteAlert = (id: number) => {
    setAlerts(alerts.filter(a => a.id !== id))
    toast.success('Alert deleted')
  }

  const handleAcknowledge = (id: number) => {
    setLogs(logs.map(log =>
      log.id === id ? { ...log, acknowledged: true } : log
    ))
    toast.success('Alert acknowledged')
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-gray-900 dark:text-white">
            Alerts
          </h1>
          <p className="text-gray-500 dark:text-gray-400">
            Configure alerts and view notifications
          </p>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="btn-primary"
        >
          <Plus className="w-4 h-4 mr-2" />
          New Alert
        </button>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-gray-200 dark:border-gray-700">
        {['alerts', 'logs'].map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab as typeof activeTab)}
            className={clsx(
              'px-4 py-3 text-sm font-medium capitalize border-b-2 transition-colors -mb-px',
              activeTab === tab
                ? 'text-primary-600 dark:text-primary-400 border-primary-500'
                : 'text-gray-500 border-transparent hover:text-gray-700 dark:hover:text-gray-300'
            )}
          >
            {tab === 'logs' ? 'Alert Logs' : 'Alert Rules'}
          </button>
        ))}
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
        <input
          type="text"
          placeholder={`Search ${activeTab}...`}
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="input pl-10"
        />
      </div>

      {/* Alert Rules */}
      {activeTab === 'alerts' && (
        <div className="grid gap-4">
          {alerts.map((alert, index) => (
            <motion.div
              key={alert.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.05 }}
              className="card p-4 sm:p-6"
            >
              <div className="flex flex-col sm:flex-row sm:items-center gap-4">
                <div className="flex items-center gap-4 flex-1">
                  <div className={clsx(
                    'p-3 rounded-lg',
                    alert.status === 'triggered' ? 'bg-red-100 dark:bg-red-900/30' :
                    alert.status === 'active' ? 'bg-green-100 dark:bg-green-900/30' :
                    'bg-gray-100 dark:bg-gray-700'
                  )}>
                    <Bell className={clsx(
                      'w-6 h-6',
                      alert.status === 'triggered' ? 'text-red-600 dark:text-red-400' :
                      alert.status === 'active' ? 'text-green-600 dark:text-green-400' :
                      'text-gray-500'
                    )} />
                  </div>
                  <div className="min-w-0 flex-1">
                    <h3 className="font-semibold text-gray-900 dark:text-white">
                      {alert.name}
                    </h3>
                    <div className="flex flex-wrap items-center gap-x-4 gap-y-1 mt-1 text-sm text-gray-500 dark:text-gray-400">
                      <span className="flex items-center gap-1">
                        <MapPin className="w-4 h-4" />
                        {alert.aoi_name}
                      </span>
                      <span className="badge bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300">
                        {alert.type.toUpperCase()} {alert.condition} {alert.threshold}
                      </span>
                      {alert.last_triggered && (
                        <span className="flex items-center gap-1">
                          <Clock className="w-4 h-4" />
                          Last: {new Date(alert.last_triggered).toLocaleDateString()}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span className={clsx(
                    'badge',
                    alert.status === 'triggered' ? 'badge-danger' :
                    alert.status === 'active' ? 'badge-success' : 'badge-warning'
                  )}>
                    {alert.status}
                  </span>
                  <button
                    onClick={() => handleToggleAlert(alert.id)}
                    className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700"
                    title={alert.status === 'active' ? 'Pause' : 'Activate'}
                  >
                    <Settings className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                  </button>
                  <button
                    onClick={() => handleDeleteAlert(alert.id)}
                    className="p-2 rounded-lg hover:bg-red-100 dark:hover:bg-red-900/30"
                    title="Delete"
                  >
                    <Trash2 className="w-5 h-5 text-red-600 dark:text-red-400" />
                  </button>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Alert Logs */}
      {activeTab === 'logs' && (
        <div className="space-y-4">
          {logs.map((log, index) => (
            <motion.div
              key={log.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.05 }}
              className={clsx(
                'card p-4 sm:p-6',
                !log.acknowledged && 'border-l-4',
                !log.acknowledged && log.severity === 'critical' && 'border-l-red-500',
                !log.acknowledged && log.severity === 'warning' && 'border-l-amber-500',
                !log.acknowledged && log.severity === 'info' && 'border-l-blue-500'
              )}
            >
              <div className="flex items-start gap-4">
                <div className={clsx(
                  'p-2 rounded-lg',
                  log.severity === 'critical' ? 'bg-red-100 dark:bg-red-900/30' :
                  log.severity === 'warning' ? 'bg-amber-100 dark:bg-amber-900/30' :
                  'bg-blue-100 dark:bg-blue-900/30'
                )}>
                  {getSeverityIcon(log.severity)}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <h3 className="font-semibold text-gray-900 dark:text-white">
                      {log.alert_name}
                    </h3>
                    <span className={clsx(
                      'badge',
                      log.severity === 'critical' ? 'badge-danger' :
                      log.severity === 'warning' ? 'badge-warning' : 'badge-info'
                    )}>
                      {log.severity}
                    </span>
                  </div>
                  <p className="mt-1 text-gray-600 dark:text-gray-400">
                    {log.message}
                  </p>
                  <p className="mt-2 text-sm text-gray-500 dark:text-gray-500">
                    {new Date(log.timestamp).toLocaleString()}
                  </p>
                </div>
                {!log.acknowledged && (
                  <button
                    onClick={() => handleAcknowledge(log.id)}
                    className="btn-secondary text-sm py-1.5 px-3"
                  >
                    Acknowledge
                  </button>
                )}
                {log.acknowledged && (
                  <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
                )}
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}
