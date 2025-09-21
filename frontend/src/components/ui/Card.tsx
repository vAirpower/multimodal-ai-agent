import React from 'react'

export interface CardProps {
  title?: string
  subtitle?: string
  children?: React.ReactNode
  footer?: React.ReactNode
  variant?: 'default' | 'bordered' | 'elevated' | 'gradient'
  padding?: 'none' | 'sm' | 'md' | 'lg' | 'xl'
  className?: string
  onClick?: () => void
  hoverable?: boolean
  selected?: boolean
  headerAction?: React.ReactNode
  icon?: React.ReactNode
}

const Card: React.FC<CardProps> = ({
  title,
  subtitle,
  children,
  footer,
  variant = 'default',
  padding = 'md',
  className = '',
  onClick,
  hoverable = false,
  selected = false,
  headerAction,
  icon
}) => {
  // Variant styles
  const variantStyles = {
    default: 'bg-gray-800 border border-gray-700',
    bordered: 'bg-gray-800/50 border-2 border-gray-600',
    elevated: 'bg-gray-800 shadow-xl',
    gradient: 'bg-gradient-to-br from-gray-800 to-gray-900 border border-gray-700'
  }

  // Padding styles
  const paddingStyles = {
    none: '',
    sm: 'p-3',
    md: 'p-4',
    lg: 'p-6',
    xl: 'p-8'
  }

  // Interactive styles
  const interactiveStyles = [
    hoverable && 'hover:shadow-lg hover:border-gray-600 transition-all duration-200',
    onClick && 'cursor-pointer',
    selected && 'ring-2 ring-blue-500 ring-offset-2 ring-offset-gray-900'
  ]
    .filter(Boolean)
    .join(' ')

  const CardWrapper = onClick ? 'button' : 'div'

  return (
    <CardWrapper
      onClick={onClick}
      className={`
        rounded-lg
        ${variantStyles[variant]}
        ${interactiveStyles}
        ${onClick ? 'w-full text-left' : ''}
        ${className}
      `}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
    >
      {/* Header */}
      {(title || subtitle || icon || headerAction) && (
        <div 
          className={`
            ${padding !== 'none' ? paddingStyles[padding] : 'px-4 py-3'}
            ${children || footer ? 'border-b border-gray-700' : ''}
          `}
        >
          <div className="flex items-start justify-between">
            <div className="flex items-start space-x-3">
              {/* Icon */}
              {icon && (
                <div className="flex-shrink-0 mt-0.5">
                  {icon}
                </div>
              )}
              
              {/* Title and subtitle */}
              <div className="flex-1 min-w-0">
                {title && (
                  <h3 className="text-lg font-semibold text-gray-100 truncate">
                    {title}
                  </h3>
                )}
                {subtitle && (
                  <p className="mt-1 text-sm text-gray-400">
                    {subtitle}
                  </p>
                )}
              </div>
            </div>

            {/* Header action */}
            {headerAction && (
              <div className="flex-shrink-0 ml-4">
                {headerAction}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Content */}
      {children && (
        <div className={padding !== 'none' ? paddingStyles[padding] : ''}>
          {children}
        </div>
      )}

      {/* Footer */}
      {footer && (
        <div 
          className={`
            ${padding !== 'none' ? paddingStyles[padding] : 'px-4 py-3'}
            border-t border-gray-700 bg-gray-900/30 rounded-b-lg
          `}
        >
          {footer}
        </div>
      )}
    </CardWrapper>
  )
}

// Card Section Component for grouping related content within a card
export const CardSection: React.FC<{
  title?: string
  children: React.ReactNode
  className?: string
}> = ({ title, children, className = '' }) => {
  return (
    <div className={`space-y-2 ${className}`}>
      {title && (
        <h4 className="text-sm font-medium text-gray-400 uppercase tracking-wider">
          {title}
        </h4>
      )}
      <div>{children}</div>
    </div>
  )
}

// Card Grid Component for laying out multiple cards
export const CardGrid: React.FC<{
  children: React.ReactNode
  columns?: 1 | 2 | 3 | 4 | 'auto'
  gap?: 'sm' | 'md' | 'lg'
  className?: string
}> = ({ children, columns = 'auto', gap = 'md', className = '' }) => {
  const columnStyles = {
    1: 'grid-cols-1',
    2: 'grid-cols-1 md:grid-cols-2',
    3: 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3',
    4: 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4',
    auto: 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 2xl:grid-cols-5'
  }

  const gapStyles = {
    sm: 'gap-2',
    md: 'gap-4',
    lg: 'gap-6'
  }

  return (
    <div className={`grid ${columnStyles[columns]} ${gapStyles[gap]} ${className}`}>
      {children}
    </div>
  )
}

export default Card
