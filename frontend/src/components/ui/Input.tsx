import React, { forwardRef, InputHTMLAttributes, useState } from 'react'
import { Eye, EyeOff, AlertCircle, CheckCircle, Info } from 'lucide-react'

export interface InputProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'size'> {
  label?: string
  error?: string
  hint?: string
  success?: boolean
  leftIcon?: React.ReactNode
  rightIcon?: React.ReactNode
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl'
  variant?: 'default' | 'filled' | 'outline'
  fullWidth?: boolean
  required?: boolean
}

const Input = forwardRef<HTMLInputElement, InputProps>(
  (
    {
      label,
      error,
      hint,
      success = false,
      leftIcon,
      rightIcon,
      size = 'md',
      variant = 'default',
      fullWidth = false,
      required = false,
      type = 'text',
      disabled = false,
      className = '',
      id,
      ...props
    },
    ref
  ) => {
    const [showPassword, setShowPassword] = useState(false)
    const isPasswordType = type === 'password'
    const inputType = isPasswordType && showPassword ? 'text' : type

    // Generate unique ID if not provided
    const inputId = id || `input-${Math.random().toString(36).substr(2, 9)}`

    // Size styles
    const sizeStyles = {
      xs: 'px-2 py-1 text-xs',
      sm: 'px-3 py-1.5 text-sm',
      md: 'px-3 py-2 text-sm',
      lg: 'px-4 py-2.5 text-base',
      xl: 'px-4 py-3 text-lg'
    }

    // Variant styles
    const variantStyles = {
      default: 'bg-gray-800 border-gray-600',
      filled: 'bg-gray-700 border-gray-600',
      outline: 'bg-transparent border-gray-600'
    }

    // State styles
    const stateStyles = error
      ? 'border-red-500 focus:border-red-500 focus:ring-red-500/20'
      : success
      ? 'border-green-500 focus:border-green-500 focus:ring-green-500/20'
      : 'focus:border-blue-500 focus:ring-blue-500/20'

    return (
      <div className={`${fullWidth ? 'w-full' : ''}`}>
        {/* Label */}
        {label && (
          <label
            htmlFor={inputId}
            className="block mb-1.5 text-sm font-medium text-gray-200"
          >
            {label}
            {required && <span className="ml-1 text-red-500">*</span>}
          </label>
        )}

        {/* Input wrapper */}
        <div className="relative">
          {/* Left icon */}
          {leftIcon && (
            <div className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none">
              {leftIcon}
            </div>
          )}

          {/* Input field */}
          <input
            ref={ref}
            id={inputId}
            type={inputType}
            disabled={disabled}
            className={`
              block w-full rounded-md border
              ${variantStyles[variant]}
              ${sizeStyles[size]}
              ${stateStyles}
              ${leftIcon ? 'pl-10' : ''}
              ${rightIcon || isPasswordType || error || success ? 'pr-10' : ''}
              ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
              text-gray-100 placeholder-gray-500
              focus:outline-none focus:ring-2
              transition-colors duration-200
              ${className}
            `}
            {...props}
          />

          {/* Right icon / status icon / password toggle */}
          <div className="absolute right-3 top-1/2 -translate-y-1/2 flex items-center space-x-1">
            {/* Status icons */}
            {error && !isPasswordType && (
              <AlertCircle className="w-5 h-5 text-red-500" />
            )}
            {success && !error && !isPasswordType && (
              <CheckCircle className="w-5 h-5 text-green-500" />
            )}
            
            {/* Custom right icon */}
            {rightIcon && !error && !success && !isPasswordType && (
              <span className="text-gray-400">{rightIcon}</span>
            )}
            
            {/* Password toggle */}
            {isPasswordType && (
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="text-gray-400 hover:text-gray-300 focus:outline-none"
                tabIndex={-1}
              >
                {showPassword ? (
                  <EyeOff className="w-5 h-5" />
                ) : (
                  <Eye className="w-5 h-5" />
                )}
              </button>
            )}
          </div>
        </div>

        {/* Error message */}
        {error && (
          <p className="mt-1.5 text-sm text-red-500 flex items-center">
            <AlertCircle className="w-4 h-4 mr-1 flex-shrink-0" />
            {error}
          </p>
        )}

        {/* Hint message */}
        {hint && !error && (
          <p className="mt-1.5 text-sm text-gray-400 flex items-center">
            <Info className="w-4 h-4 mr-1 flex-shrink-0" />
            {hint}
          </p>
        )}
      </div>
    )
  }
)

Input.displayName = 'Input'

// Textarea Component
export interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string
  error?: string
  hint?: string
  success?: boolean
  size?: 'sm' | 'md' | 'lg'
  variant?: 'default' | 'filled' | 'outline'
  fullWidth?: boolean
  required?: boolean
  resize?: 'none' | 'vertical' | 'horizontal' | 'both'
}

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  (
    {
      label,
      error,
      hint,
      success = false,
      size = 'md',
      variant = 'default',
      fullWidth = false,
      required = false,
      resize = 'vertical',
      disabled = false,
      className = '',
      id,
      ...props
    },
    ref
  ) => {
    // Generate unique ID if not provided
    const textareaId = id || `textarea-${Math.random().toString(36).substr(2, 9)}`

    // Size styles
    const sizeStyles = {
      sm: 'px-3 py-1.5 text-sm',
      md: 'px-3 py-2 text-sm',
      lg: 'px-4 py-2.5 text-base'
    }

    // Variant styles
    const variantStyles = {
      default: 'bg-gray-800 border-gray-600',
      filled: 'bg-gray-700 border-gray-600',
      outline: 'bg-transparent border-gray-600'
    }

    // State styles
    const stateStyles = error
      ? 'border-red-500 focus:border-red-500 focus:ring-red-500/20'
      : success
      ? 'border-green-500 focus:border-green-500 focus:ring-green-500/20'
      : 'focus:border-blue-500 focus:ring-blue-500/20'

    // Resize styles
    const resizeStyles = {
      none: 'resize-none',
      vertical: 'resize-y',
      horizontal: 'resize-x',
      both: 'resize'
    }

    return (
      <div className={`${fullWidth ? 'w-full' : ''}`}>
        {/* Label */}
        {label && (
          <label
            htmlFor={textareaId}
            className="block mb-1.5 text-sm font-medium text-gray-200"
          >
            {label}
            {required && <span className="ml-1 text-red-500">*</span>}
          </label>
        )}

        {/* Textarea field */}
        <textarea
          ref={ref}
          id={textareaId}
          disabled={disabled}
          className={`
            block w-full rounded-md border
            ${variantStyles[variant]}
            ${sizeStyles[size]}
            ${stateStyles}
            ${resizeStyles[resize]}
            ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
            text-gray-100 placeholder-gray-500
            focus:outline-none focus:ring-2
            transition-colors duration-200
            min-h-[80px]
            ${className}
          `}
          {...props}
        />

        {/* Error message */}
        {error && (
          <p className="mt-1.5 text-sm text-red-500 flex items-center">
            <AlertCircle className="w-4 h-4 mr-1 flex-shrink-0" />
            {error}
          </p>
        )}

        {/* Hint message */}
        {hint && !error && (
          <p className="mt-1.5 text-sm text-gray-400 flex items-center">
            <Info className="w-4 h-4 mr-1 flex-shrink-0" />
            {hint}
          </p>
        )}
      </div>
    )
  }
)

Textarea.displayName = 'Textarea'

export default Input
