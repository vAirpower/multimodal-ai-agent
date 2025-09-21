import React, { forwardRef, ButtonHTMLAttributes } from 'react'
import { Loader2 } from 'lucide-react'

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost' | 'outline' | 'success'
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl'
  isLoading?: boolean
  loadingText?: string
  leftIcon?: React.ReactNode
  rightIcon?: React.ReactNode
  fullWidth?: boolean
  disabled?: boolean
  className?: string
}

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      variant = 'primary',
      size = 'md',
      isLoading = false,
      loadingText,
      leftIcon,
      rightIcon,
      fullWidth = false,
      disabled = false,
      className = '',
      children,
      ...props
    },
    ref
  ) => {
    // Variant styles
    const variantStyles = {
      primary:
        'bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white shadow-lg hover:shadow-xl disabled:from-blue-600/50 disabled:to-blue-700/50',
      secondary:
        'bg-gray-700 hover:bg-gray-600 text-gray-100 shadow-md hover:shadow-lg disabled:bg-gray-700/50',
      danger:
        'bg-gradient-to-r from-red-600 to-red-700 hover:from-red-700 hover:to-red-800 text-white shadow-lg hover:shadow-xl disabled:from-red-600/50 disabled:to-red-700/50',
      ghost:
        'bg-transparent hover:bg-gray-700/50 text-gray-300 hover:text-gray-100 disabled:hover:bg-transparent',
      outline:
        'bg-transparent border-2 border-gray-600 hover:border-gray-500 text-gray-300 hover:text-gray-100 disabled:border-gray-700 disabled:text-gray-500',
      success:
        'bg-gradient-to-r from-green-600 to-green-700 hover:from-green-700 hover:to-green-800 text-white shadow-lg hover:shadow-xl disabled:from-green-600/50 disabled:to-green-700/50'
    }

    // Size styles
    const sizeStyles = {
      xs: 'px-2 py-1 text-xs rounded',
      sm: 'px-3 py-1.5 text-sm rounded-md',
      md: 'px-4 py-2 text-sm rounded-md',
      lg: 'px-5 py-2.5 text-base rounded-lg',
      xl: 'px-6 py-3 text-lg rounded-lg'
    }

    // Icon size based on button size
    const iconSizes = {
      xs: 'w-3 h-3',
      sm: 'w-4 h-4',
      md: 'w-4 h-4',
      lg: 'w-5 h-5',
      xl: 'w-6 h-6'
    }

    const isDisabled = disabled || isLoading

    return (
      <button
        ref={ref}
        disabled={isDisabled}
        className={`
          inline-flex items-center justify-center
          font-medium transition-all duration-200
          focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 focus:ring-offset-gray-900
          ${variantStyles[variant]}
          ${sizeStyles[size]}
          ${fullWidth ? 'w-full' : ''}
          ${isDisabled ? 'cursor-not-allowed opacity-60' : 'cursor-pointer'}
          ${className}
        `}
        {...props}
      >
        {/* Loading spinner or left icon */}
        {isLoading ? (
          <Loader2 className={`${iconSizes[size]} animate-spin ${children ? 'mr-2' : ''}`} />
        ) : leftIcon ? (
          <span className={`${iconSizes[size]} ${children ? 'mr-2' : ''}`}>{leftIcon}</span>
        ) : null}

        {/* Button text */}
        {isLoading && loadingText ? loadingText : children}

        {/* Right icon */}
        {!isLoading && rightIcon && (
          <span className={`${iconSizes[size]} ${children ? 'ml-2' : ''}`}>{rightIcon}</span>
        )}
      </button>
    )
  }
)

Button.displayName = 'Button'

export default Button
