import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { ArrowLeft, Loader2, Mail, CheckCircle } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '@/services/api'

const forgotPasswordSchema = z.object({
  email: z.string().email('Please enter a valid email')
})

type ForgotPasswordForm = z.infer<typeof forgotPasswordSchema>

export default function ForgotPassword() {
  const [isLoading, setIsLoading] = useState(false)
  const [isSubmitted, setIsSubmitted] = useState(false)
  const [submittedEmail, setSubmittedEmail] = useState('')

  const {
    register,
    handleSubmit,
    formState: { errors }
  } = useForm<ForgotPasswordForm>({
    resolver: zodResolver(forgotPasswordSchema)
  })

  const onSubmit = async (data: ForgotPasswordForm) => {
    setIsLoading(true)
    try {
      await api.post('/api/v1/auth/forgot-password', { email: data.email })
      setSubmittedEmail(data.email)
      setIsSubmitted(true)
    } catch {
      // Always show success to prevent email enumeration
      setSubmittedEmail(data.email)
      setIsSubmitted(true)
    } finally {
      setIsLoading(false)
    }
  }

  if (isSubmitted) {
    return (
      <div className="text-center space-y-6">
        <div className="w-16 h-16 bg-primary-100 dark:bg-primary-900/30 rounded-full flex items-center justify-center mx-auto">
          <CheckCircle className="w-8 h-8 text-primary-600 dark:text-primary-400" />
        </div>
        
        <div>
          <h1 className="text-2xl font-display font-bold text-gray-900 dark:text-white">
            Check your email
          </h1>
          <p className="mt-2 text-gray-600 dark:text-gray-400">
            We've sent a password reset link to
          </p>
          <p className="mt-1 font-medium text-gray-900 dark:text-white">
            {submittedEmail}
          </p>
        </div>

        <div className="space-y-3">
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Didn't receive the email? Check your spam folder or
          </p>
          <button
            onClick={() => setIsSubmitted(false)}
            className="text-primary-600 dark:text-primary-400 font-medium hover:underline"
          >
            try another email address
          </button>
        </div>

        <NavLink
          to="/login"
          className="btn-secondary justify-center w-full"
        >
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to login
        </NavLink>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="text-center lg:text-left">
        <div className="w-12 h-12 bg-primary-100 dark:bg-primary-900/30 rounded-xl flex items-center justify-center mb-4 mx-auto lg:mx-0">
          <Mail className="w-6 h-6 text-primary-600 dark:text-primary-400" />
        </div>
        <h1 className="text-2xl font-display font-bold text-gray-900 dark:text-white">
          Forgot password?
        </h1>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          No worries, we'll send you reset instructions.
        </p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div>
          <label htmlFor="email" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Email
          </label>
          <input
            {...register('email')}
            type="email"
            id="email"
            className={errors.email ? 'input-error' : 'input'}
            placeholder="you@example.com"
          />
          {errors.email && (
            <p className="mt-1 text-sm text-red-500">{errors.email.message}</p>
          )}
        </div>

        <button
          type="submit"
          disabled={isLoading}
          className="btn-primary w-full justify-center py-2.5"
        >
          {isLoading ? (
            <>
              <Loader2 className="w-5 h-5 mr-2 animate-spin" />
              Sending...
            </>
          ) : (
            'Reset password'
          )}
        </button>
      </form>

      <NavLink
        to="/login"
        className="flex items-center justify-center gap-2 text-sm text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to login
      </NavLink>
    </div>
  )
}
