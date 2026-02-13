import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  User,
  Bell,
  Key,
  Webhook,
  Shield,
  Globe,
  Moon,
  Sun,
  Copy,
  Eye,
  EyeOff,
  Plus,
  Trash2,
  RefreshCw,
  Save,
  Camera
} from 'lucide-react'
import clsx from 'clsx'
import toast from 'react-hot-toast'
import { useAuthStore } from '../stores/authStore'
import { useThemeStore } from '../stores/themeStore'

type TabType = 'profile' | 'notifications' | 'api' | 'webhooks' | 'security'

interface Webhook {
  id: number
  name: string
  url: string
  events: string[]
  is_active: boolean
}

export default function Settings() {
  const [activeTab, setActiveTab] = useState<TabType>('profile')
  const { user } = useAuthStore()
  const { theme, setTheme } = useThemeStore()

  const [showApiKey, setShowApiKey] = useState(false)
  const apiKey = 'gs_live_abc123xyz789def456'

  const [webhooks, setWebhooks] = useState<Webhook[]>([
    { id: 1, name: 'Alert Webhook', url: 'https://api.myservice.com/alerts', events: ['alert.triggered'], is_active: true },
    { id: 2, name: 'Analysis Complete', url: 'https://api.myservice.com/analysis', events: ['analysis.complete'], is_active: true }
  ])

  const [notifications, setNotifications] = useState({
    email_alerts: true,
    email_reports: true,
    email_system: false,
    push_alerts: true,
    push_analysis: true
  })

  const tabs = [
    { id: 'profile' as TabType, label: 'Profile', icon: User },
    { id: 'notifications' as TabType, label: 'Notifications', icon: Bell },
    { id: 'api' as TabType, label: 'API Keys', icon: Key },
    { id: 'webhooks' as TabType, label: 'Webhooks', icon: Webhook },
    { id: 'security' as TabType, label: 'Security', icon: Shield }
  ]

  const handleCopyApiKey = () => {
    navigator.clipboard.writeText(apiKey)
    toast.success('API key copied')
  }

  const handleSaveProfile = () => {
    toast.success('Profile updated')
  }

  const handleSaveNotifications = () => {
    toast.success('Notification preferences saved')
  }

  const handleDeleteWebhook = (id: number) => {
    setWebhooks(webhooks.filter(w => w.id !== id))
    toast.success('Webhook deleted')
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-display font-bold text-gray-900 dark:text-white">
          Settings
        </h1>
        <p className="text-gray-500 dark:text-gray-400">
          Manage your account and preferences
        </p>
      </div>

      <div className="flex flex-col lg:flex-row gap-6">
        {/* Sidebar */}
        <div className="lg:w-64 flex-shrink-0">
          <nav className="card p-2 space-y-1">
            {tabs.map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={clsx(
                  'w-full flex items-center gap-3 px-4 py-3 rounded-lg text-left transition-colors',
                  activeTab === tab.id
                    ? 'bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800'
                )}
              >
                <tab.icon className="w-5 h-5" />
                <span className="font-medium">{tab.label}</span>
              </button>
            ))}
          </nav>
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <motion.div
            key={activeTab}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="card p-6"
          >
            {/* Profile Tab */}
            {activeTab === 'profile' && (
              <div className="space-y-6">
                <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                  Profile Information
                </h2>

                <div className="flex items-center gap-4">
                  <div className="w-20 h-20 rounded-full bg-primary-100 dark:bg-primary-900/50 flex items-center justify-center">
                    <User className="w-10 h-10 text-primary-600 dark:text-primary-400" />
                  </div>
                  <button className="btn-secondary">
                    <Camera className="w-4 h-4 mr-2" />
                    Change Photo
                  </button>
                </div>

                <div className="grid sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Full Name
                    </label>
                    <input
                      type="text"
                      defaultValue={user?.name || 'John Doe'}
                      className="input"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Email
                    </label>
                    <input
                      type="email"
                      defaultValue={user?.email || 'john@example.com'}
                      className="input"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Organization
                    </label>
                    <input
                      type="text"
                      defaultValue="GeoSustain Inc."
                      className="input"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Role
                    </label>
                    <input
                      type="text"
                      defaultValue="Administrator"
                      className="input"
                      disabled
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                    Theme
                  </label>
                  <div className="flex gap-3">
                    <button
                      onClick={() => setTheme('light')}
                      className={clsx(
                        'flex items-center gap-2 px-4 py-2 rounded-lg border-2 transition-colors',
                        theme === 'light'
                          ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/30'
                          : 'border-gray-200 dark:border-gray-700'
                      )}
                    >
                      <Sun className="w-5 h-5" />
                      Light
                    </button>
                    <button
                      onClick={() => setTheme('dark')}
                      className={clsx(
                        'flex items-center gap-2 px-4 py-2 rounded-lg border-2 transition-colors',
                        theme === 'dark'
                          ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/30'
                          : 'border-gray-200 dark:border-gray-700'
                      )}
                    >
                      <Moon className="w-5 h-5" />
                      Dark
                    </button>
                    <button
                      onClick={() => setTheme('system')}
                      className={clsx(
                        'flex items-center gap-2 px-4 py-2 rounded-lg border-2 transition-colors',
                        theme === 'system'
                          ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/30'
                          : 'border-gray-200 dark:border-gray-700'
                      )}
                    >
                      <Globe className="w-5 h-5" />
                      System
                    </button>
                  </div>
                </div>

                <button onClick={handleSaveProfile} className="btn-primary">
                  <Save className="w-4 h-4 mr-2" />
                  Save Changes
                </button>
              </div>
            )}

            {/* Notifications Tab */}
            {activeTab === 'notifications' && (
              <div className="space-y-6">
                <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                  Notification Preferences
                </h2>

                <div className="space-y-6">
                  <div>
                    <h3 className="text-sm font-medium text-gray-900 dark:text-white mb-4">
                      Email Notifications
                    </h3>
                    <div className="space-y-4">
                      {[
                        { key: 'email_alerts', label: 'Alert Notifications', desc: 'Receive emails when alerts are triggered' },
                        { key: 'email_reports', label: 'Report Ready', desc: 'Notify when reports are generated' },
                        { key: 'email_system', label: 'System Updates', desc: 'News and product updates' }
                      ].map(item => (
                        <label key={item.key} className="flex items-start gap-4 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={notifications[item.key as keyof typeof notifications]}
                            onChange={(e) => setNotifications({ ...notifications, [item.key]: e.target.checked })}
                            className="w-5 h-5 mt-0.5 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                          />
                          <div>
                            <p className="font-medium text-gray-900 dark:text-white">{item.label}</p>
                            <p className="text-sm text-gray-500 dark:text-gray-400">{item.desc}</p>
                          </div>
                        </label>
                      ))}
                    </div>
                  </div>

                  <div>
                    <h3 className="text-sm font-medium text-gray-900 dark:text-white mb-4">
                      Push Notifications
                    </h3>
                    <div className="space-y-4">
                      {[
                        { key: 'push_alerts', label: 'Real-time Alerts', desc: 'Get instant notifications for critical alerts' },
                        { key: 'push_analysis', label: 'Analysis Complete', desc: 'Notify when analysis finishes' }
                      ].map(item => (
                        <label key={item.key} className="flex items-start gap-4 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={notifications[item.key as keyof typeof notifications]}
                            onChange={(e) => setNotifications({ ...notifications, [item.key]: e.target.checked })}
                            className="w-5 h-5 mt-0.5 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                          />
                          <div>
                            <p className="font-medium text-gray-900 dark:text-white">{item.label}</p>
                            <p className="text-sm text-gray-500 dark:text-gray-400">{item.desc}</p>
                          </div>
                        </label>
                      ))}
                    </div>
                  </div>
                </div>

                <button onClick={handleSaveNotifications} className="btn-primary">
                  <Save className="w-4 h-4 mr-2" />
                  Save Preferences
                </button>
              </div>
            )}

            {/* API Keys Tab */}
            {activeTab === 'api' && (
              <div className="space-y-6">
                <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                  API Keys
                </h2>
                <p className="text-gray-500 dark:text-gray-400">
                  Use API keys to authenticate requests to the GeoSustain API.
                </p>

                <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                      Live API Key
                    </span>
                    <span className="badge badge-success">Active</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <input
                      type={showApiKey ? 'text' : 'password'}
                      value={apiKey}
                      readOnly
                      className="input font-mono text-sm"
                    />
                    <button
                      onClick={() => setShowApiKey(!showApiKey)}
                      className="p-2 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg"
                    >
                      {showApiKey ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                    </button>
                    <button
                      onClick={handleCopyApiKey}
                      className="p-2 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg"
                    >
                      <Copy className="w-5 h-5" />
                    </button>
                  </div>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                    Created on Jan 1, 2024 · Last used 2 hours ago
                  </p>
                </div>

                <div className="flex gap-3">
                  <button className="btn-secondary">
                    <RefreshCw className="w-4 h-4 mr-2" />
                    Regenerate Key
                  </button>
                </div>

                <div className="p-4 bg-amber-50 dark:bg-amber-900/20 rounded-lg">
                  <p className="text-sm text-amber-800 dark:text-amber-200">
                    <strong>Warning:</strong> Keep your API key secure. Do not share it in public repositories or client-side code.
                  </p>
                </div>
              </div>
            )}

            {/* Webhooks Tab */}
            {activeTab === 'webhooks' && (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                      Webhooks
                    </h2>
                    <p className="text-gray-500 dark:text-gray-400">
                      Configure endpoints to receive real-time updates
                    </p>
                  </div>
                  <button className="btn-primary">
                    <Plus className="w-4 h-4 mr-2" />
                    Add Webhook
                  </button>
                </div>

                <div className="space-y-4">
                  {webhooks.map(webhook => (
                    <div
                      key={webhook.id}
                      className="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg"
                    >
                      <div className="flex items-start justify-between">
                        <div>
                          <h3 className="font-medium text-gray-900 dark:text-white">
                            {webhook.name}
                          </h3>
                          <p className="text-sm text-gray-500 dark:text-gray-400 font-mono mt-1">
                            {webhook.url}
                          </p>
                          <div className="flex gap-2 mt-2">
                            {webhook.events.map(event => (
                              <span key={event} className="badge badge-info text-xs">
                                {event}
                              </span>
                            ))}
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className={clsx(
                            'badge',
                            webhook.is_active ? 'badge-success' : 'badge-warning'
                          )}>
                            {webhook.is_active ? 'Active' : 'Inactive'}
                          </span>
                          <button
                            onClick={() => handleDeleteWebhook(webhook.id)}
                            className="p-1.5 hover:bg-gray-200 dark:hover:bg-gray-700 rounded"
                          >
                            <Trash2 className="w-4 h-4 text-gray-500" />
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>

                {webhooks.length === 0 && (
                  <div className="text-center py-8">
                    <Webhook className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-500 dark:text-gray-400">No webhooks configured</p>
                  </div>
                )}
              </div>
            )}

            {/* Security Tab */}
            {activeTab === 'security' && (
              <div className="space-y-6">
                <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                  Security Settings
                </h2>

                <div className="space-y-6">
                  <div>
                    <h3 className="text-sm font-medium text-gray-900 dark:text-white mb-4">
                      Change Password
                    </h3>
                    <div className="space-y-4 max-w-md">
                      <div>
                        <label className="block text-sm text-gray-700 dark:text-gray-300 mb-1">
                          Current Password
                        </label>
                        <input type="password" className="input" />
                      </div>
                      <div>
                        <label className="block text-sm text-gray-700 dark:text-gray-300 mb-1">
                          New Password
                        </label>
                        <input type="password" className="input" />
                      </div>
                      <div>
                        <label className="block text-sm text-gray-700 dark:text-gray-300 mb-1">
                          Confirm New Password
                        </label>
                        <input type="password" className="input" />
                      </div>
                      <button className="btn-primary">
                        Update Password
                      </button>
                    </div>
                  </div>

                  <hr className="border-gray-200 dark:border-gray-700" />

                  <div>
                    <h3 className="text-sm font-medium text-gray-900 dark:text-white mb-4">
                      Two-Factor Authentication
                    </h3>
                    <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                      <div>
                        <p className="font-medium text-gray-900 dark:text-white">
                          2FA is disabled
                        </p>
                        <p className="text-sm text-gray-500 dark:text-gray-400">
                          Add an extra layer of security to your account
                        </p>
                      </div>
                      <button className="btn-secondary">
                        Enable 2FA
                      </button>
                    </div>
                  </div>

                  <hr className="border-gray-200 dark:border-gray-700" />

                  <div>
                    <h3 className="text-sm font-medium text-gray-900 dark:text-white mb-4">
                      Active Sessions
                    </h3>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                        <div>
                          <p className="font-medium text-gray-900 dark:text-white">
                            Chrome on Windows
                          </p>
                          <p className="text-sm text-gray-500 dark:text-gray-400">
                            Current session · Last active now
                          </p>
                        </div>
                        <span className="badge badge-success">Current</span>
                      </div>
                    </div>
                  </div>

                  <hr className="border-gray-200 dark:border-gray-700" />

                  <div>
                    <h3 className="text-sm font-medium text-red-600 dark:text-red-400 mb-4">
                      Danger Zone
                    </h3>
                    <button className="px-4 py-2 rounded-lg border-2 border-red-500 text-red-600 hover:bg-red-50 dark:hover:bg-red-900/30 transition-colors">
                      Delete Account
                    </button>
                  </div>
                </div>
              </div>
            )}
          </motion.div>
        </div>
      </div>
    </div>
  )
}
