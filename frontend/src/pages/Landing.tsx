import { NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Layers,
  Leaf,
  Droplets,
  TreeDeciduous,
  BarChart3,
  Bell,
  FileText,
  Globe,
  ArrowRight,
  Check,
  ChevronRight,
  Github,
  Twitter,
  Linkedin,
  Sun,
  Moon
} from 'lucide-react'
import { useThemeStore } from '@/stores/themeStore'

const features = [
  {
    icon: Leaf,
    title: 'NDVI Analysis',
    description: 'Track vegetation health and density using Normalized Difference Vegetation Index from Sentinel-2 imagery.',
    color: 'bg-green-500'
  },
  {
    icon: Droplets,
    title: 'Water Body Monitoring',
    description: 'Monitor water bodies, wetlands, and moisture content using NDWI analysis.',
    color: 'bg-blue-500'
  },
  {
    icon: TreeDeciduous,
    title: 'Deforestation Detection',
    description: 'Detect and track forest cover changes over time with change detection algorithms.',
    color: 'bg-amber-600'
  },
  {
    icon: Globe,
    title: 'Land Use Classification',
    description: 'Classify land cover types including forest, agriculture, urban, and water using AI.',
    color: 'bg-purple-500'
  },
  {
    icon: BarChart3,
    title: 'AI-Powered Predictions',
    description: 'Predict drought conditions, deforestation risks, and crop stress using machine learning.',
    color: 'bg-rose-500'
  },
  {
    icon: Bell,
    title: 'Smart Alerts',
    description: 'Set custom thresholds and receive real-time notifications for environmental changes.',
    color: 'bg-orange-500'
  }
]

const stats = [
  { label: 'Active Users', value: '10,000+' },
  { label: 'Areas Monitored', value: '50,000+' },
  { label: 'Satellite Images', value: '1M+' },
  { label: 'Alerts Sent', value: '100K+' }
]

const pricingPlans = [
  {
    name: 'Free',
    price: '$0',
    description: 'For individuals and small projects',
    features: ['5 Areas of Interest', 'Basic NDVI Analysis', 'Monthly Reports', 'Email Support'],
    cta: 'Get Started',
    highlighted: false
  },
  {
    name: 'Pro',
    price: '$49',
    description: 'For researchers and organizations',
    features: ['Unlimited AOIs', 'All Analysis Types', 'AI Predictions', 'Real-time Alerts', 'API Access', 'Priority Support'],
    cta: 'Start Free Trial',
    highlighted: true
  },
  {
    name: 'Enterprise',
    price: 'Custom',
    description: 'For large organizations',
    features: ['Everything in Pro', 'Custom Integrations', 'Dedicated Support', 'SLA Guarantee', 'On-premise Option'],
    cta: 'Contact Sales',
    highlighted: false
  }
]

export default function Landing() {
  const { isDark, toggleTheme } = useThemeStore()

  return (
    <div className="min-h-screen bg-white dark:bg-gray-900">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 dark:bg-gray-900/80 backdrop-blur-lg border-b border-gray-200 dark:border-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-forest-600 rounded-lg flex items-center justify-center">
                <Layers className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-display font-bold text-gradient">GeoSustain</span>
            </div>

            <div className="hidden md:flex items-center gap-8">
              <a href="#features" className="text-gray-600 dark:text-gray-300 hover:text-primary-600 dark:hover:text-primary-400">Features</a>
              <a href="#pricing" className="text-gray-600 dark:text-gray-300 hover:text-primary-600 dark:hover:text-primary-400">Pricing</a>
              <a href="#about" className="text-gray-600 dark:text-gray-300 hover:text-primary-600 dark:hover:text-primary-400">About</a>
            </div>

            <div className="flex items-center gap-3">
              <button
                onClick={toggleTheme}
                className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800"
              >
                {isDark ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
              </button>
              <NavLink to="/login" className="text-gray-600 dark:text-gray-300 hover:text-primary-600 dark:hover:text-primary-400 font-medium">
                Login
              </NavLink>
              <NavLink to="/signup" className="btn-primary">
                Get Started
              </NavLink>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-primary-50/50 to-transparent dark:from-primary-950/20 dark:to-transparent" />
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-primary-200/30 dark:bg-primary-800/20 rounded-full blur-3xl" />
        <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-forest-200/30 dark:bg-forest-800/20 rounded-full blur-3xl" />
        
        <div className="max-w-7xl mx-auto relative">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center max-w-4xl mx-auto"
          >
            <span className="inline-flex items-center gap-2 px-4 py-2 bg-primary-100 dark:bg-primary-900/30 text-primary-700 dark:text-primary-400 rounded-full text-sm font-medium mb-6">
              <span className="w-2 h-2 bg-primary-500 rounded-full animate-pulse" />
              AI-Powered Environmental Monitoring
            </span>
            
            <h1 className="text-5xl md:text-6xl lg:text-7xl font-display font-bold text-gray-900 dark:text-white leading-tight">
              Monitor Earth's <span className="text-gradient">Natural Resources</span> from Space
            </h1>
            
            <p className="mt-6 text-xl text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
              Harness the power of satellite imagery and artificial intelligence to track vegetation health, water bodies, and land use changes in real-time.
            </p>

            <div className="mt-10 flex flex-col sm:flex-row items-center justify-center gap-4">
              <NavLink to="/signup" className="btn-primary text-lg px-8 py-3">
                Start Monitoring Free
                <ArrowRight className="w-5 h-5 ml-2" />
              </NavLink>
              <a href="#features" className="btn-outline text-lg px-8 py-3">
                Explore Features
              </a>
            </div>
          </motion.div>

          {/* Dashboard Preview */}
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.3 }}
            className="mt-16 relative"
          >
            <div className="bg-gradient-to-r from-primary-500 to-forest-500 rounded-2xl p-1">
              <div className="bg-gray-900 rounded-xl overflow-hidden">
                <div className="flex items-center gap-2 px-4 py-3 border-b border-gray-800">
                  <div className="w-3 h-3 rounded-full bg-red-500" />
                  <div className="w-3 h-3 rounded-full bg-yellow-500" />
                  <div className="w-3 h-3 rounded-full bg-green-500" />
                </div>
                <img
                  src="https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=1200&h=600&fit=crop"
                  alt="GeoSustain Dashboard"
                  className="w-full h-auto opacity-80"
                />
              </div>
            </div>
            <div className="absolute -bottom-4 left-1/2 -translate-x-1/2 w-3/4 h-20 bg-gradient-to-t from-white dark:from-gray-900 to-transparent" />
          </motion.div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-16 bg-gray-50 dark:bg-gray-800/50">
        <div className="max-w-7xl mx-auto px-4">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((stat) => (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                className="text-center"
              >
                <div className="text-4xl font-display font-bold text-primary-600 dark:text-primary-400">
                  {stat.value}
                </div>
                <div className="mt-2 text-gray-600 dark:text-gray-400">{stat.label}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-24 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <span className="text-primary-600 dark:text-primary-400 font-medium">FEATURES</span>
            <h2 className="mt-4 text-4xl font-display font-bold text-gray-900 dark:text-white">
              Everything You Need for Environmental Monitoring
            </h2>
            <p className="mt-4 text-lg text-gray-600 dark:text-gray-400">
              Comprehensive tools for monitoring and analyzing natural resources using satellite data and AI.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                className="card-hover p-6"
              >
                <div className={`w-12 h-12 ${feature.color} rounded-xl flex items-center justify-center mb-4`}>
                  <feature.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
                  {feature.title}
                </h3>
                <p className="text-gray-600 dark:text-gray-400">
                  {feature.description}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing Section */}
      <section id="pricing" className="py-24 px-4 bg-gray-50 dark:bg-gray-800/50">
        <div className="max-w-7xl mx-auto">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <span className="text-primary-600 dark:text-primary-400 font-medium">PRICING</span>
            <h2 className="mt-4 text-4xl font-display font-bold text-gray-900 dark:text-white">
              Simple, Transparent Pricing
            </h2>
            <p className="mt-4 text-lg text-gray-600 dark:text-gray-400">
              Choose the plan that fits your monitoring needs.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {pricingPlans.map((plan) => (
              <motion.div
                key={plan.name}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                className={`card p-8 ${plan.highlighted ? 'ring-2 ring-primary-500 relative' : ''}`}
              >
                {plan.highlighted && (
                  <span className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-1 bg-primary-500 text-white text-sm font-medium rounded-full">
                    Most Popular
                  </span>
                )}
                <h3 className="text-xl font-semibold text-gray-900 dark:text-white">{plan.name}</h3>
                <div className="mt-4">
                  <span className="text-4xl font-bold text-gray-900 dark:text-white">{plan.price}</span>
                  {plan.price !== 'Custom' && <span className="text-gray-500 dark:text-gray-400">/month</span>}
                </div>
                <p className="mt-2 text-gray-600 dark:text-gray-400">{plan.description}</p>
                
                <ul className="mt-6 space-y-3">
                  {plan.features.map((feature) => (
                    <li key={feature} className="flex items-center gap-2 text-gray-600 dark:text-gray-300">
                      <Check className="w-5 h-5 text-primary-500" />
                      {feature}
                    </li>
                  ))}
                </ul>

                <NavLink
                  to="/signup"
                  className={`mt-8 w-full ${plan.highlighted ? 'btn-primary' : 'btn-outline'} justify-center`}
                >
                  {plan.cta}
                  <ChevronRight className="w-4 h-4 ml-1" />
                </NavLink>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="bg-gradient-to-r from-primary-600 to-forest-600 rounded-3xl p-12 text-white relative overflow-hidden"
          >
            <div className="absolute inset-0 bg-[url('/patterns/grid.svg')] opacity-10" />
            <div className="relative">
              <h2 className="text-3xl md:text-4xl font-display font-bold">
                Ready to Monitor Your Environment?
              </h2>
              <p className="mt-4 text-lg text-white/80 max-w-2xl mx-auto">
                Join thousands of researchers, organizations, and governments using GeoSustain to protect natural resources.
              </p>
              <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-4">
                <NavLink to="/signup" className="btn bg-white text-primary-700 hover:bg-gray-100">
                  Start Free Trial
                  <ArrowRight className="w-5 h-5 ml-2" />
                </NavLink>
                <NavLink to="/login" className="btn border-2 border-white/30 text-white hover:bg-white/10">
                  View Demo
                </NavLink>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer id="about" className="bg-gray-900 text-gray-400 py-16 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="grid md:grid-cols-4 gap-12">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-forest-600 rounded-lg flex items-center justify-center">
                  <Layers className="w-5 h-5 text-white" />
                </div>
                <span className="text-xl font-display font-bold text-white">GeoSustain</span>
              </div>
              <p className="text-sm">
                AI-powered natural resource management platform using satellite imagery for environmental monitoring.
              </p>
              <div className="flex items-center gap-4 mt-6">
                <a href="#" className="hover:text-white"><Twitter className="w-5 h-5" /></a>
                <a href="#" className="hover:text-white"><Github className="w-5 h-5" /></a>
                <a href="#" className="hover:text-white"><Linkedin className="w-5 h-5" /></a>
              </div>
            </div>

            <div>
              <h4 className="text-white font-semibold mb-4">Product</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#features" className="hover:text-white">Features</a></li>
                <li><a href="#pricing" className="hover:text-white">Pricing</a></li>
                <li><a href="#" className="hover:text-white">API Documentation</a></li>
                <li><a href="#" className="hover:text-white">Changelog</a></li>
              </ul>
            </div>

            <div>
              <h4 className="text-white font-semibold mb-4">Company</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#" className="hover:text-white">About Us</a></li>
                <li><a href="#" className="hover:text-white">Blog</a></li>
                <li><a href="#" className="hover:text-white">Careers</a></li>
                <li><a href="#" className="hover:text-white">Contact</a></li>
              </ul>
            </div>

            <div>
              <h4 className="text-white font-semibold mb-4">Legal</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#" className="hover:text-white">Privacy Policy</a></li>
                <li><a href="#" className="hover:text-white">Terms of Service</a></li>
                <li><a href="#" className="hover:text-white">Cookie Policy</a></li>
                <li><a href="#" className="hover:text-white">GDPR</a></li>
              </ul>
            </div>
          </div>

          <div className="border-t border-gray-800 mt-12 pt-8 text-sm text-center">
            <p>© {new Date().getFullYear()} GeoSustain. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
