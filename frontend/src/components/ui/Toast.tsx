import React, { useEffect, useState } from 'react'
import { X, CheckCircle, AlertCircle, Info, AlertTriangle } from 'lucide-react'

export type ToastType = 'success' | 'error' | 'warning' | 'info'
export type ToastPosition = 
  | 'top-left' 
  | 'top-center' 
  | 'top-right' 
  | 'bottom-left' 
  | 'bottom-center' 
  | 'bottom-right'

export interface ToastProps {
  id?: string
  type?: ToastType
  title?: string
  message: string
  duration?: number | null
  position?: ToastPosition
  onClose?: () => void
  action?: {
    label: string
    onClick: () => void
  }
  showCloseButton?: boolean
  className?: string
}

const Toast: React.FC<ToastProps> = ({
  type = 'info',
  title,
  message,
  duration = 5000,
  onClose,
  action,
  showCloseButton = true,
  className = ''
}) => {
  const [isVisible, setIsVisible] = useState(true)
  const [isExiting, setIsExiting] = useState(false)

  // Auto-dismiss after duration
  useEffect(() => {
    if (duration && duration > 0) {
      const timer = setTimeout(() => {
        handleClose()
      }, duration)

      return () => clearTimeout(timer)
    }
  }, [duration])

  const handleClose = () => {
    setIsExiting(true)
    setTimeout(() => {
      setIsVisible(false)
      onClose?.()
    }, 300) // Match animation duration
  }

  if (!isVisible) return null

  // Type-specific styles and icons
  const typeConfig = {
    success: {
      icon: <CheckCircle className="w-5 h-5" />,
      bgColor: 'bg-green-900/90',
      borderColor: 'border-green-600',
      iconColor: 'text-green-400',
      textColor: 'text-green-100'
    },
    error: {
      icon: <AlertCircle className="w-5 h-5" />,
      bgColor: 'bg-red-900/90',
      borderColor: 'border-red-600',
      iconColor: 'text-red-400',
      textColor: 'text-red-100'
    },
    warning: {
      icon: <AlertTriangle className="w-5 h-5" />,
      bgColor: 'bg-yellow-900/90',
      borderColor: 'border-yellow-600',
      iconColor: 'text-yellow-400',
      textColor: 'text-yellow-100'
    },
    info: {
      icon: <Info className="w-5 h-5" />,
      bgColor: 'bg-blue-900/90',
      borderColor: 'border-blue-600',
      iconColor: 'text-blue-400',
      textColor: 'text-blue-100'
    }
  }

  const config = typeConfig[type]

  return (
    <div
      className={`
        flex items-start gap-3 p-4 rounded-lg border shadow-xl
        ${config.bgColor} ${config.borderColor}
        backdrop-blur-sm
        transition-all duration-300 ease-in-out
        ${isExiting ? 'opacity-0 translate-x-full' : 'opacity-100 translate-x-0'}
        ${className}
      `}
      role="alert"
      aria-live="polite"
    >
      {/* Icon */}
      <div className={`flex-shrink-0 ${config.iconColor}`}>
        {config.icon}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        {title && (
          <h4 className={`font-semibold ${config.textColor} mb-1`}>
            {title}
          </h4>
        )}
        <p className="text-sm text-gray-300 break-words">
          {message}
        </p>
        
        {/* Action button */}
        {action && (
          <button
            onClick={action.onClick}
            className={`
              mt-2 text-sm font-medium ${config.textColor} 
              hover:underline focus:outline-none focus:underline
            `}
          >
            {action.label}
          </button>
        )}
      </div>

      {/* Close button */}
      {showCloseButton && (
        <button
          onClick={handleClose}
          className="flex-shrink-0 p-1 hover:bg-white/10 rounded transition-colors"
          aria-label="Close notification"
        >
          <X className="w-4 h-4 text-gray-400" />
        </button>
      )}
    </div>
  )
}

// Toast Container Component
export const ToastContainer: React.FC<{
  toasts: ToastProps[]
  position?: ToastPosition
  onClose?: (id: string) => void
}> = ({ toasts, position = 'top-right', onClose }) => {
  // Position styles
  const positionStyles = {
    'top-left': 'top-4 left-4',
    'top-center': 'top-4 left-1/2 -translate-x-1/2',
    'top-right': 'top-4 right-4',
    'bottom-left': 'bottom-4 left-4',
    'bottom-center': 'bottom-4 left-1/2 -translate-x-1/2',
    'bottom-right': 'bottom-4 right-4'
  }

  const isBottom = position.includes('bottom')

  return (
    <div
      className={`
        fixed z-50 pointer-events-none
        ${positionStyles[position]}
      `}
      aria-live="polite"
      aria-atomic="true"
    >
      <div 
        className={`
          space-y-2 pointer-events-auto
          ${isBottom ? 'flex flex-col-reverse' : 'flex flex-col'}
        `}
      >
        {toasts.map((toast) => (
          <Toast
            key={toast.id}
            {...toast}
            onClose={() => onClose?.(toast.id || '')}
          />
        ))}
      </div>
    </div>
  )
}

// Hook for managing toasts
export const useToast = () => {
  const [toasts, setToasts] = useState<ToastProps[]>([])

  const addToast = (toast: Omit<ToastProps, 'id'>) => {
    const id = Math.random().toString(36).substr(2, 9)
    const newToast = { ...toast, id }
    setToasts((prev) => [...prev, newToast])
    return newToast
  }

  const removeToast = (id: string) => {
    setToasts((prev) => prev.filter((toast) => toast.id !== id))
  }

  const clearToasts = () => {
    setToasts([])
  }

  // Convenience methods
  const success = (message: string, options?: Partial<ToastProps>) => {
    const toast = addToast({ type: 'success', message, ...options })
    return toast
  }

  const error = (message: string, options?: Partial<ToastProps>) => {
    const toast = addToast({ type: 'error', message, ...options })
    return toast
  }

  const warning = (message: string, options?: Partial<ToastProps>) => {
    const toast = addToast({ type: 'warning', message, ...options })
    return toast
  }

  const info = (message: string, options?: Partial<ToastProps>) => {
    const toast = addToast({ type: 'info', message, ...options })
    return toast
  }

  return {
    toasts,
    addToast,
    removeToast,
    clearToasts,
    success,
    error,
    warning,
    info
  }
}

export default Toast
