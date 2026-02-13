import { Outlet, NavLink, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import { Layers, Leaf, BarChart2, Shield } from 'lucide-react'

const features = [
  {
    icon: Leaf,
    title: 'Vegetation Monitoring',
    description: 'Track NDVI and crop health with satellite imagery'
  },
  {
    icon: BarChart2,
    title: 'AI-Powered Analytics',
    description: 'Predict droughts, deforestation risks, and crop stress'
  },
  {
    icon: Shield,
    title: 'Real-time Alerts',
    description: 'Get notified when environmental thresholds are crossed'
  }
]

export default function AuthLayout() {
  const { isAuthenticated, isLoading } = useAuthStore()

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50 dark:bg-gray-900">
        <div className="spinner w-12 h-12" />
      </div>
    )
  }

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }

  return (
    <div className="min-h-screen flex">
      {/* Left Panel - Branding */}
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-primary-600 via-forest-600 to-primary-800 relative overflow-hidden">
        {/* Background Pattern */}
        <div className="absolute inset-0 opacity-10">
          <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
            <defs>
              <pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse">
                <path d="M 10 0 L 0 0 0 10" fill="none" stroke="currentColor" strokeWidth="0.5" />
              </pattern>
            </defs>
            <rect width="100" height="100" fill="url(#grid)" />
          </svg>
        </div>

        {/* Content */}
        <div className="relative z-10 flex flex-col justify-between p-12 text-white">
          {/* Logo */}
          <NavLink to="/" className="flex items-center gap-3">
            <div className="w-12 h-12 bg-white/20 backdrop-blur rounded-xl flex items-center justify-center">
              <Layers className="w-7 h-7 text-white" />
            </div>
            <span className="text-2xl font-display font-bold">GeoSustain</span>
          </NavLink>

          {/* Main content */}
          <div className="space-y-8">
            <div>
              <h1 className="text-4xl font-display font-bold leading-tight">
                AI-Powered Natural Resource Management
              </h1>
              <p className="mt-4 text-lg text-white/80">
                Monitor vegetation, water bodies, and land use changes with satellite imagery and advanced AI analytics.
              </p>
            </div>

            <div className="space-y-6">
              {features.map((feature) => (
                <div key={feature.title} className="flex items-start gap-4">
                  <div className="w-10 h-10 bg-white/10 backdrop-blur rounded-lg flex items-center justify-center flex-shrink-0">
                    <feature.icon className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="font-semibold">{feature.title}</h3>
                    <p className="text-sm text-white/70">{feature.description}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Footer */}
          <p className="text-sm text-white/50">
            © {new Date().getFullYear()} GeoSustain. Protecting our planet with technology.
          </p>
        </div>

        {/* Decorative Elements */}
        <div className="absolute -bottom-20 -right-20 w-80 h-80 bg-white/5 rounded-full blur-3xl" />
        <div className="absolute -top-20 -left-20 w-60 h-60 bg-forest-400/20 rounded-full blur-3xl" />
      </div>

      {/* Right Panel - Auth Form */}
      <div className="flex-1 flex items-center justify-center p-8 bg-white dark:bg-gray-900">
        <div className="w-full max-w-md">
          {/* Mobile Logo */}
          <div className="lg:hidden flex items-center justify-center gap-3 mb-8">
            <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-forest-600 rounded-xl flex items-center justify-center">
              <Layers className="w-6 h-6 text-white" />
            </div>
            <span className="text-xl font-display font-bold text-gradient">GeoSustain</span>
          </div>

          <Outlet />
        </div>
      </div>
    </div>
  )
}
