import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  Legend
} from 'recharts'
import {
  Calendar,
  Download,
  Filter,
  Leaf,
  Droplets,
  TrendingUp,
  TrendingDown,
  AlertTriangle
} from 'lucide-react'
import clsx from 'clsx'

// Extended mock data
const yearlyTrend = Array.from({ length: 12 }, (_, i) => ({
  month: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][i],
  ndvi: 0.55 + Math.sin(i / 2) * 0.15 + Math.random() * 0.05,
  ndwi: 0.3 + Math.cos(i / 2) * 0.1 + Math.random() * 0.03,
  deforestation: Math.max(0, 5 - i * 0.3 + Math.random() * 2)
}))

const monthlyComparison = [
  { name: 'Week 1', current: 0.62, previous: 0.58 },
  { name: 'Week 2', current: 0.65, previous: 0.61 },
  { name: 'Week 3', current: 0.63, previous: 0.59 },
  { name: 'Week 4', current: 0.68, previous: 0.62 }
]

const aoiStats = [
  { id: 1, name: 'Amazon Basin', ndvi: 0.72, change: 2.3, status: 'healthy' },
  { id: 2, name: 'Congo Forest', ndvi: 0.48, change: -8.5, status: 'warning' },
  { id: 3, name: 'Borneo Region', ndvi: 0.65, change: -1.2, status: 'moderate' },
  { id: 4, name: 'Madagascar Forest', ndvi: 0.38, change: -12.4, status: 'critical' }
]

export default function Analytics() {
  const [timeRange, setTimeRange] = useState('12m')
  const [selectedMetric, setSelectedMetric] = useState('ndvi')

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-gray-900 dark:text-white">
            Analytics
          </h1>
          <p className="text-gray-500 dark:text-gray-400">
            Detailed analysis and trends across your monitored areas
          </p>
        </div>
        <div className="flex items-center gap-3">
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            className="input py-2"
          >
            <option value="1m">Last Month</option>
            <option value="3m">Last 3 Months</option>
            <option value="6m">Last 6 Months</option>
            <option value="12m">Last 12 Months</option>
          </select>
          <button className="btn-secondary">
            <Filter className="w-4 h-4 mr-2" />
            Filters
          </button>
          <button className="btn-primary">
            <Download className="w-4 h-4 mr-2" />
            Export
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Avg NDVI', value: '0.64', change: '+2.1%', icon: Leaf, color: 'text-green-500' },
          { label: 'Avg NDWI', value: '0.32', change: '-0.8%', icon: Droplets, color: 'text-blue-500' },
          { label: 'Forest Loss', value: '12.4 km²', change: '-15%', icon: TrendingDown, color: 'text-amber-500' },
          { label: 'Alerts', value: '8', change: '+3', icon: AlertTriangle, color: 'text-red-500' }
        ].map((stat) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="card p-4"
          >
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-500 dark:text-gray-400">{stat.label}</span>
              <stat.icon className={clsx('w-5 h-5', stat.color)} />
            </div>
            <div className="mt-2 flex items-end gap-2">
              <span className="text-2xl font-bold text-gray-900 dark:text-white">{stat.value}</span>
              <span className={clsx(
                'text-sm font-medium',
                stat.change.startsWith('+') ? 'text-green-500' : 'text-red-500'
              )}>
                {stat.change}
              </span>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Main Charts */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Trend Chart */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="card p-6"
        >
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white">Yearly Trend</h3>
            <div className="flex gap-2">
              {['ndvi', 'ndwi', 'deforestation'].map((metric) => (
                <button
                  key={metric}
                  onClick={() => setSelectedMetric(metric)}
                  className={clsx(
                    'px-3 py-1 text-sm rounded-full transition-colors',
                    selectedMetric === metric
                      ? 'bg-primary-500 text-white'
                      : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300'
                  )}
                >
                  {metric.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={yearlyTrend}>
                <defs>
                  <linearGradient id="colorGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#22c55e" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#22c55e" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" opacity={0.2} />
                <XAxis dataKey="month" stroke="#9ca3af" fontSize={12} />
                <YAxis stroke="#9ca3af" fontSize={12} />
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
                  dataKey={selectedMetric}
                  stroke="#22c55e"
                  strokeWidth={2}
                  fill="url(#colorGradient)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Comparison Chart */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="card p-6"
        >
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-6">
            Month-over-Month Comparison
          </h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthlyComparison}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" opacity={0.2} />
                <XAxis dataKey="name" stroke="#9ca3af" fontSize={12} />
                <YAxis stroke="#9ca3af" fontSize={12} domain={[0, 1]} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1f2937',
                    border: 'none',
                    borderRadius: '0.5rem',
                    color: '#f9fafb'
                  }}
                />
                <Legend />
                <Bar dataKey="current" name="This Month" fill="#22c55e" radius={[4, 4, 0, 0]} />
                <Bar dataKey="previous" name="Last Month" fill="#6b7280" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </motion.div>
      </div>

      {/* AOI Performance Table */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="card"
      >
        <div className="p-6 border-b border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
            AOI Performance Summary
          </h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 dark:bg-gray-800/50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  Area Name
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  Current NDVI
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  Change
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  Status
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
              {aoiStats.map((aoi) => (
                <tr key={aoi.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900 dark:text-white">
                    {aoi.name}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-600 dark:text-gray-300">
                    {aoi.ndvi.toFixed(2)}
                  </td>
                  <td className="px-6 py-4">
                    <span className={clsx(
                      'inline-flex items-center text-sm font-medium',
                      aoi.change >= 0 ? 'text-green-600' : 'text-red-600'
                    )}>
                      {aoi.change >= 0 ? <TrendingUp className="w-4 h-4 mr-1" /> : <TrendingDown className="w-4 h-4 mr-1" />}
                      {aoi.change >= 0 ? '+' : ''}{aoi.change}%
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={clsx(
                      'badge',
                      aoi.status === 'healthy' ? 'badge-success' :
                      aoi.status === 'moderate' ? 'badge-info' :
                      aoi.status === 'warning' ? 'badge-warning' : 'badge-danger'
                    )}>
                      {aoi.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </motion.div>
    </div>
  )
}
