import React, { useState, useRef, useEffect } from 'react'
import { ChevronDown, Check, Search, X } from 'lucide-react'

export interface DropdownOption {
  value: string
  label: string
  disabled?: boolean
  icon?: React.ReactNode
  description?: string
}

export interface DropdownProps {
  options: DropdownOption[]
  value?: string | string[]
  onChange?: (value: string | string[]) => void
  placeholder?: string
  label?: string
  error?: string
  hint?: string
  multiple?: boolean
  searchable?: boolean
  clearable?: boolean
  disabled?: boolean
  required?: boolean
  size?: 'sm' | 'md' | 'lg'
  variant?: 'default' | 'filled' | 'outline'
  maxHeight?: number
  fullWidth?: boolean
  className?: string
}

const Dropdown: React.FC<DropdownProps> = ({
  options,
  value,
  onChange,
  placeholder = 'Select an option',
  label,
  error,
  hint,
  multiple = false,
  searchable = false,
  clearable = false,
  disabled = false,
  required = false,
  size = 'md',
  variant = 'default',
  maxHeight = 300,
  fullWidth = false,
  className = ''
}) => {
  const [isOpen, setIsOpen] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const dropdownRef = useRef<HTMLDivElement>(null)
  const searchInputRef = useRef<HTMLInputElement>(null)

  // Handle clicks outside dropdown
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false)
        setSearchTerm('')
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  // Focus search input when dropdown opens
  useEffect(() => {
    if (isOpen && searchable && searchInputRef.current) {
      searchInputRef.current.focus()
    }
  }, [isOpen, searchable])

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
    ? 'border-red-500 focus-within:border-red-500 focus-within:ring-red-500/20'
    : 'focus-within:border-blue-500 focus-within:ring-blue-500/20'

  // Filter options based on search term
  const filteredOptions = searchTerm
    ? options.filter(option =>
        option.label.toLowerCase().includes(searchTerm.toLowerCase()) ||
        option.value.toLowerCase().includes(searchTerm.toLowerCase()) ||
        option.description?.toLowerCase().includes(searchTerm.toLowerCase())
      )
    : options

  // Get selected option(s) labels
  const getSelectedLabel = () => {
    if (!value || (Array.isArray(value) && value.length === 0)) {
      return null
    }

    if (multiple && Array.isArray(value)) {
      if (value.length === 1) {
        const option = options.find(opt => opt.value === value[0])
        return option?.label || value[0]
      }
      return `${value.length} selected`
    }

    const option = options.find(opt => opt.value === value)
    return option?.label || value
  }

  // Handle option selection
  const handleSelect = (optionValue: string) => {
    if (multiple && Array.isArray(value)) {
      const newValue = value.includes(optionValue)
        ? value.filter(v => v !== optionValue)
        : [...value, optionValue]
      onChange?.(newValue)
    } else {
      onChange?.(optionValue)
      setIsOpen(false)
      setSearchTerm('')
    }
  }

  // Handle clear
  const handleClear = (e: React.MouseEvent) => {
    e.stopPropagation()
    onChange?.(multiple ? [] : '')
  }

  // Check if option is selected
  const isSelected = (optionValue: string) => {
    if (multiple && Array.isArray(value)) {
      return value.includes(optionValue)
    }
    return value === optionValue
  }

  const selectedLabel = getSelectedLabel()
  const showClearButton = clearable && selectedLabel && !disabled

  return (
    <div ref={dropdownRef} className={`relative ${fullWidth ? 'w-full' : ''}`}>
      {/* Label */}
      {label && (
        <label className="block mb-1.5 text-sm font-medium text-gray-200">
          {label}
          {required && <span className="ml-1 text-red-500">*</span>}
        </label>
      )}

      {/* Dropdown trigger */}
      <button
        type="button"
        onClick={() => !disabled && setIsOpen(!isOpen)}
        disabled={disabled}
        className={`
          w-full flex items-center justify-between rounded-md border
          ${variantStyles[variant]}
          ${sizeStyles[size]}
          ${stateStyles}
          ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
          text-left
          focus:outline-none focus:ring-2
          transition-colors duration-200
          ${className}
        `}
      >
        <span className={`flex-1 truncate ${selectedLabel ? 'text-gray-100' : 'text-gray-500'}`}>
          {selectedLabel || placeholder}
        </span>
        
        <div className="flex items-center space-x-1 ml-2">
          {/* Clear button */}
          {showClearButton && (
            <button
              onClick={handleClear}
              className="p-0.5 hover:bg-gray-700 rounded"
              aria-label="Clear selection"
            >
              <X className="w-4 h-4 text-gray-400" />
            </button>
          )}
          
          {/* Dropdown arrow */}
          <ChevronDown 
            className={`
              w-4 h-4 text-gray-400 transition-transform duration-200
              ${isOpen ? 'rotate-180' : ''}
            `}
          />
        </div>
      </button>

      {/* Dropdown menu */}
      {isOpen && (
        <div className="absolute z-50 w-full mt-1 bg-gray-800 border border-gray-600 rounded-md shadow-xl">
          {/* Search input */}
          {searchable && (
            <div className="p-2 border-b border-gray-700">
              <div className="relative">
                <Search className="absolute left-2 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  ref={searchInputRef}
                  type="text"
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  placeholder="Search..."
                  className="w-full pl-8 pr-3 py-1.5 bg-gray-700 border border-gray-600 rounded text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:border-blue-500"
                />
              </div>
            </div>
          )}

          {/* Options list */}
          <div 
            className="py-1 overflow-y-auto"
            style={{ maxHeight: `${maxHeight}px` }}
          >
            {filteredOptions.length === 0 ? (
              <div className="px-3 py-2 text-sm text-gray-500 text-center">
                No options found
              </div>
            ) : (
              filteredOptions.map((option) => (
                <button
                  key={option.value}
                  type="button"
                  onClick={() => !option.disabled && handleSelect(option.value)}
                  disabled={option.disabled}
                  className={`
                    w-full flex items-start px-3 py-2 text-left
                    ${option.disabled 
                      ? 'opacity-50 cursor-not-allowed' 
                      : 'hover:bg-gray-700 cursor-pointer'
                    }
                    ${isSelected(option.value) ? 'bg-gray-700/50' : ''}
                    transition-colors duration-150
                  `}
                >
                  {/* Checkbox for multiple selection */}
                  {multiple && (
                    <div className="mr-2 mt-0.5">
                      <div className={`
                        w-4 h-4 border rounded
                        ${isSelected(option.value) 
                          ? 'bg-blue-600 border-blue-600' 
                          : 'border-gray-600'
                        }
                        flex items-center justify-center
                      `}>
                        {isSelected(option.value) && (
                          <Check className="w-3 h-3 text-white" />
                        )}
                      </div>
                    </div>
                  )}

                  {/* Option icon */}
                  {option.icon && (
                    <div className="mr-2 mt-0.5 text-gray-400">
                      {option.icon}
                    </div>
                  )}

                  {/* Option content */}
                  <div className="flex-1">
                    <div className="text-sm text-gray-100">
                      {option.label}
                    </div>
                    {option.description && (
                      <div className="text-xs text-gray-500 mt-0.5">
                        {option.description}
                      </div>
                    )}
                  </div>

                  {/* Single selection checkmark */}
                  {!multiple && isSelected(option.value) && (
                    <Check className="w-4 h-4 text-blue-500 ml-2" />
                  )}
                </button>
              ))
            )}
          </div>
        </div>
      )}

      {/* Error message */}
      {error && (
        <p className="mt-1.5 text-sm text-red-500">
          {error}
        </p>
      )}

      {/* Hint message */}
      {hint && !error && (
        <p className="mt-1.5 text-sm text-gray-400">
          {hint}
        </p>
      )}
    </div>
  )
}

export default Dropdown
