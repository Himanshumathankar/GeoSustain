import { useState, useEffect } from 'react'
import { NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  MapPin,
  Leaf,
  Droplets,
  TreeDeciduous,
  AlertTriangle,
  TrendingUp,
  TrendingDown,
  ArrowRight,
  Calendar,
  Activity,
  FileText
} from 'lucide-react'
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell
} from 'recharts'
import { useAuthStore } from '@/stores/authStore'
import { aoiService, analysisService, alertService } from '@/services/api'
import clsx from 'clsx'

// Mock data for demo
const mockNDVITrend = [
  { month: 'Jan', ndvi: 0.65, ndwi: 0.32 },
  { month: 'Feb', ndvi: 0.62, ndwi: 0.28 },
  { month: 'Mar', ndvi: 0.58, ndwi: 0.25 },
  { month: 'Apr', ndvi: 0.52, ndwi: 0.22 },
  { month: 'May', ndvi: 0.48, ndwi: 0.18 },
  { month: 'Jun', ndvi: 0.55, ndwi: 0.35 },
  { month: 'Jul', ndvi: 0.68, ndwi: 0.42 },
  { month: 'Aug', ndvi: 0.72, ndwi: 0.45 },
  { month: 'Sep', ndvi: 0.70, ndwi: 0.40 },
  { month: 'Oct', ndvi: 0.66, ndwi: 0.35 },
  { month: 'Nov', ndvi: 0.63, ndwi: 0.32 },
  { month: 'Dec', ndvi: 0.64, ndwi: 0.30 }
]

const mockLandUse = [
  { name: 'Forest', value: 42, color: '#22c55e' },
  { name: 'Agriculture', value: 28, color: '#eab308' },
  { name: 'Water', value: 12, color: '#3b82f6' },
  { name: 'Urban', value: 10, color: '#6b7280' },
  { name: 'Barren', value: 8, color: '#a16207' }
]

const mockAlerts = [
  { id: 1, type: 'warning', message: 'NDVI dropped below 0.3 in AOI "Amazon Basin"', time: '2 hours ago' },
  { id: 2, type: 'danger', message: 'Deforestation detected in "Congo Forest"', time: '4 hours ago' },
  { id: 3, type: 'info', message: 'New satellite imagery available for analysis', time: '6 hours ago' },
  { id: 4, type: 'warning', message: 'Water level decreased in "Lake Victoria"', time: '1 day ago' }
]

interface StatCardProps {
  title: string
  value: string | number
  change: number
  icon: React.ElementType
  color: string
}

function StatCard({ title, value, change, icon: Icon, color }: StatCardProps) {
  const isPositive = change >= 0
  
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="card p-6"
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-gray-500 dark:text-gray-400">{title}</p>
          <p className="mt-2 text-3xl font-bold text-gray-900 dark:text-white">{value}</p>
        </div>
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
      </div>
      <div className="mt-4 flex items-center gap-2">
        {isPositive ? (
          <TrendingUp className="w-4 h-4 text-green-500" />
        ) : (
          <TrendingDown className="w-4 h-4 text-red-500" />
        )}
        <span className={clsx('text-sm font-medium', isPositive ? 'text-green-500' : 'text-red-500')}>
          {isPositive ? '+' : ''}{change}%
        </span>
        <span className="text-sm text-gray-500 dark:text-gray-400">vs last month</span>
      </div>
    </motion.div>
  )
}

export default function Dashboard() {
  const { user } = useAuthStore()
  const [stats, setStats] = useState({
    totalAOIs: 12,
    avgNDVI: 0.64,
    waterCoverage: 15.2,
    alertCount: 8
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-gray-900 dark:text-white">
            Welcome back, {user?.full_name?.split(' ')[0] || 'User'}
          </h1>
          <p className="text-gray-500 dark:text-gray-400">
            Here's what's happening with your monitored areas
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button className="btn-secondary">
            <Calendar className="w-4 h-4 mr-2" />
            Last 30 days
          </button>
          <NavLink to="/reports" className="btn-primary">
            <FileText className="w-4 h-4 mr-2" />
            Generate Report
          </NavLink>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Areas of Interest"
          value={stats.totalAOIs}
          change={8.2}
          icon={MapPin}
          color="bg-primary-500"
        />
        <StatCard
          title="Average NDVI"
          value={stats.avgNDVI.toFixed(2)}
          change={-2.4}
          icon={Leaf}
          color="bg-green-500"
        />
        <StatCard
          title="Water Coverage"
          value={`${stats.waterCoverage}%`}
          change={1.8}
          icon={Droplets}
          color="bg-blue-500"
        />
        <StatCard
          title="Active Alerts"
          value={stats.alertCount}
          change={-15}
          icon={AlertTriangle}
          color="bg-amber-500"
        />
      </div>

      {/* Charts Row */}
      <div className="grid lg:grid-cols-3 gap-6">
        {/* NDVI Trend Chart */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="lg:col-span-2 card p-6"
        >
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white">Vegetation & Water Index Trend</h3>
              <p className="text-sm text-gray-500 dark:text-gray-400">NDVI and NDWI over the past 12 months</p>
            </div>
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-green-500" />
                <span className="text-sm text-gray-600 dark:text-gray-400">NDVI</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-blue-500" />
                <span className="text-sm text-gray-600 dark:text-gray-400">NDWI</span>
              </div>
            </div>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={mockNDVITrend}>
                <defs>
                  <linearGradient id="ndviGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#22c55e" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#22c55e" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="ndwiGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" opacity={0.2} />
                <XAxis dataKey="month" stroke="#9ca3af" fontSize={12} />
                <YAxis stroke="#9ca3af" fontSize={12} domain={[0, 1]} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1f2937',
                    border: 'none',
                    borderRadius: '0.5rem',
                    color: '#f9fafb'
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="ndvi"
                  stroke="#22c55e"
                  strokeWidth={2}
                  fill="url(#ndviGradient)"
                />
                <Area
                  type="monotone"
                  dataKey="ndwi"
                  stroke="#3b82f6"
                  strokeWidth={2}
                  fill="url(#ndwiGradient)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Land Use Distribution */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="card p-6"
        >
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-6">Land Use Distribution</h3>
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={mockLandUse}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={70}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {mockLandUse.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1f2937',
                    border: 'none',
                    borderRadius: '0.5rem',
                    color: '#f9fafb'
                  }}
                  formatter={(value: number) => [`${value}%`, '']}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-2">
            {mockLandUse.map((item) => (
              <div key={item.name} className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full" style={{ backgroundColor: item.color }} />
                <span className="text-sm text-gray-600 dark:text-gray-400">{item.name}</span>
                <span className="text-sm font-medium text-gray-900 dark:text-white ml-auto">{item.value}%</span>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Bottom Row */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Recent Alerts */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="card"
        >
          <div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white">Recent Alerts</h3>
            <NavLink to="/alerts" className="text-sm text-primary-600 dark:text-primary-400 hover:underline flex items-center gap-1">
              View all
              <ArrowRight className="w-4 h-4" />
            </NavLink>
          </div>
          <div className="divide-y divide-gray-200 dark:divide-gray-700">
            {mockAlerts.map((alert) => (
              <div key={alert.id} className="p-4 flex items-start gap-3">
                <div className={clsx(
                  'p-2 rounded-lg',
                  alert.type === 'danger' ? 'bg-red-100 dark:bg-red-900/30' :
                  alert.type === 'warning' ? 'bg-amber-100 dark:bg-amber-900/30' :
                  'bg-blue-100 dark:bg-blue-900/30'
                )}>
                  <AlertTriangle className={clsx(
                    'w-4 h-4',
                    alert.type === 'danger' ? 'text-red-600 dark:text-red-400' :
                    alert.type === 'warning' ? 'text-amber-600 dark:text-amber-400' :
                    'text-blue-600 dark:text-blue-400'
                  )} />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-gray-900 dark:text-white">{alert.message}</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">{alert.time}</p>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Quick Actions */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="card p-6"
        >
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-6">Quick Actions</h3>
          <div className="grid grid-cols-2 gap-4">
            <NavLink
              to="/map"
              className="p-4 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-primary-500 dark:hover:border-primary-500 transition-colors group"
            >
              <MapPin className="w-8 h-8 text-primary-500 mb-2" />
              <p className="font-medium text-gray-900 dark:text-white group-hover:text-primary-600">Open Map</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">View satellite imagery</p>
            </NavLink>
            <NavLink
              to="/aoi"
              className="p-4 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-green-500 dark:hover:border-green-500 transition-colors group"
            >
              <Activity className="w-8 h-8 text-green-500 mb-2" />
              <p className="font-medium text-gray-900 dark:text-white group-hover:text-green-600">New Analysis</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">Run NDVI/NDWI analysis</p>
            </NavLink>
            <NavLink
              to="/alerts"
              className="p-4 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-amber-500 dark:hover:border-amber-500 transition-colors group"
            >
              <AlertTriangle className="w-8 h-8 text-amber-500 mb-2" />
              <p className="font-medium text-gray-900 dark:text-white group-hover:text-amber-600">Set Alert</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">Configure thresholds</p>
            </NavLink>
            <NavLink
              to="/reports"
              className="p-4 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-blue-500 dark:hover:border-blue-500 transition-colors group"
            >
              <FileText className="w-8 h-8 text-blue-500 mb-2" />
              <p className="font-medium text-gray-900 dark:text-white group-hover:text-blue-600">Generate Report</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">Export PDF analysis</p>
            </NavLink>
          </div>
        </motion.div>
      </div>
    </div>
  )
}
