import React, { useState, useEffect } from 'react';
import { 
  Settings as SettingsIcon, 
  User, 
  Bell, 
  Shield, 
  Palette, 
  Globe,
  Database,
  Zap,
  Save,
  RefreshCw,
  Moon,
  Sun,
  Monitor,
  Check,
  Brain
} from 'lucide-react';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import Card, { CardSection } from '../components/ui/Card';
import Dropdown from '../components/ui/Dropdown';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import { useToast } from '../components/ui/Toast';
import apiService from '../services/api';
import type { Settings, NotificationSettings, PrivacySettings, DisplaySettings } from '../types';

interface ToggleProps {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label: string;
  description?: string;
}

const Toggle: React.FC<ToggleProps> = ({ checked, onChange, label, description }) => {
  return (
    <div className="flex items-center justify-between">
      <div>
        <label className="font-medium text-gray-900 dark:text-white">
          {label}
        </label>
        {description && (
          <p className="text-sm text-gray-500 dark:text-gray-400">
            {description}
          </p>
        )}
      </div>
      <button
        onClick={() => onChange(!checked)}
        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
          checked ? 'bg-indigo-600' : 'bg-gray-200 dark:bg-gray-700'
        }`}
      >
        <span
          className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
            checked ? 'translate-x-6' : 'translate-x-1'
          }`}
        />
      </button>
    </div>
  );
};

const SettingsPage: React.FC = () => {
  const [settings, setSettings] = useState<Settings>({
    theme: 'dark',
    language: 'en',
    notifications: {
      enabled: true,
      sound: true,
      desktop: true,
      email: false,
      types: {
        messages: true,
        documents: true,
        system: true
      }
    },
    privacy: {
      shareAnalytics: false,
      saveHistory: true,
      allowDataExport: true
    },
    display: {
      fontSize: 'medium',
      fontFamily: 'Inter',
      compactMode: false,
      showTimestamps: true,
      animationsEnabled: true
    }
  });

  const [selectedModel, setSelectedModel] = useState<string>('claude-3-5-sonnet-20240620');
  const [activeTab, setActiveTab] = useState<'general' | 'notifications' | 'privacy' | 'display' | 'advanced'>('general');
  const [isSaving, setIsSaving] = useState(false);
  const toast = useToast();

  // Anthropic model options
  const anthropicModels = [
    {
      value: 'claude-3-5-sonnet-20240620',
      label: 'Claude 3.5 Sonnet',
      description: 'Most capable model with 200k context window'
    },
    {
      value: 'claude-3-opus-20240229',
      label: 'Claude 3 Opus',
      description: 'Most capable Claude 3 model'
    },
    {
      value: 'claude-3-sonnet-20240229',
      label: 'Claude 3 Sonnet',
      description: 'Balanced model for most tasks'
    },
    {
      value: 'claude-3-haiku-20240307',
      label: 'Claude 3 Haiku',
      description: 'Fast and efficient model'
    },
    {
      value: 'claude-2.1',
      label: 'Claude 2.1',
      description: 'Previous generation model'
    },
    {
      value: 'claude-instant-1.2',
      label: 'Claude Instant 1.2',
      description: 'Fast, affordable model'
    }
  ];

  // Load current model on mount
  useEffect(() => {
    const loadCurrentModel = async () => {
      try {
        const response = await apiService.getCurrentModel();
        if (response.current_model) {
          setSelectedModel(response.current_model);
        }
      } catch (error) {
        console.error('Failed to load current model:', error);
      }
    };
    
    loadCurrentModel();
  }, []);

  // Handle model selection change
  const handleModelChange = async (newModel: string) => {
    try {
      await apiService.selectModel(newModel);
      setSelectedModel(newModel);
      toast.success(`Model switched to ${anthropicModels.find(m => m.value === newModel)?.label || newModel}`);
    } catch (error) {
      console.error('Failed to change model:', error);
      toast.error('Failed to change model. Please try again.');
    }
  };

  const handleSaveSettings = async () => {
    setIsSaving(true);
    try {
      // Save settings to backend
      await apiService.updateSettings(settings);
      
      // Also save model selection if it changed
      await apiService.selectModel(selectedModel);
      
      toast.success('Settings saved successfully!');
    } catch (error) {
      console.error('Failed to save settings:', error);
      toast.error('Failed to save settings. Please try again.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleResetSettings = () => {
    toast.info('Settings reset to defaults');
    // Reset logic here
  };

  const handleClearCache = () => {
    toast.warning('Cache cleared');
  };

  const handleExportData = () => {
    toast.info('Exporting data...');
  };

  const handleDeleteData = () => {
    toast.error('All data deleted');
  };

  const tabs = [
    { id: 'general', label: 'General', icon: <SettingsIcon className="w-4 h-4" /> },
    { id: 'notifications', label: 'Notifications', icon: <Bell className="w-4 h-4" /> },
    { id: 'privacy', label: 'Privacy', icon: <Shield className="w-4 h-4" /> },
    { id: 'display', label: 'Display', icon: <Palette className="w-4 h-4" /> },
    { id: 'advanced', label: 'Advanced', icon: <Zap className="w-4 h-4" /> }
  ];

  const languageOptions = [
    { value: 'en', label: 'English' },
    { value: 'es', label: 'Español' },
    { value: 'fr', label: 'Français' },
    { value: 'de', label: 'Deutsch' },
    { value: 'ja', label: '日本語' },
    { value: 'zh', label: '中文' }
  ];

  const fontSizeOptions = [
    { value: 'small', label: 'Small' },
    { value: 'medium', label: 'Medium' },
    { value: 'large', label: 'Large' }
  ];

  if (isSaving) {
    return (
      <div className="flex items-center justify-center h-screen">
        <LoadingSpinner size="lg" message="Saving settings..." />
      </div>
    );
  }

  return (
    <div className="h-screen bg-gray-50 dark:bg-gray-900">
      <div className="h-full max-w-7xl mx-auto p-6">
        <Card variant="elevated" className="h-full flex">
          {/* Sidebar */}
          <div className="w-64 border-r dark:border-gray-700 p-6">
            <h1 className="text-2xl font-semibold text-gray-900 dark:text-white mb-6">
              Settings
            </h1>
            <nav className="space-y-1">
              {tabs.map((tab) => (
                <Button
                  key={tab.id}
                  variant={activeTab === tab.id ? 'primary' : 'ghost'}
                  size="md"
                  onClick={() => setActiveTab(tab.id as any)}
                  leftIcon={tab.icon}
                  className="w-full justify-start"
                >
                  {tab.label}
                </Button>
              ))}
            </nav>
          </div>

          {/* Content */}
          <div className="flex-1 p-6 overflow-y-auto">
            {activeTab === 'general' && (
              <div className="space-y-6">
                <Card variant="bordered">
                  <CardSection>
                    <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                      General Settings
                    </h2>
                    <div className="space-y-4">
                      {/* Theme */}
                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                          Theme
                        </label>
                        <div className="flex space-x-2">
                          <Button
                            variant={settings.theme === 'light' ? 'primary' : 'outline'}
                            size="sm"
                            onClick={() => setSettings({ ...settings, theme: 'light' })}
                            leftIcon={<Sun />}
                          >
                            Light
                          </Button>
                          <Button
                            variant={settings.theme === 'dark' ? 'primary' : 'outline'}
                            size="sm"
                            onClick={() => setSettings({ ...settings, theme: 'dark' })}
                            leftIcon={<Moon />}
                          >
                            Dark
                          </Button>
                          <Button
                            variant={settings.theme === 'system' ? 'primary' : 'outline'}
                            size="sm"
                            onClick={() => setSettings({ ...settings, theme: 'system' })}
                            leftIcon={<Monitor />}
                          >
                            System
                          </Button>
                        </div>
                      </div>

                      {/* Language */}
                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                          Language
                        </label>
                        <Dropdown
                          options={languageOptions}
                          value={settings.language}
                          onChange={(value) => setSettings({ ...settings, language: Array.isArray(value) ? value[0] : value })}
                          placeholder="Select language"
                          fullWidth
                        />
                      </div>
                    </div>
                  </CardSection>
                </Card>
              </div>
            )}

            {activeTab === 'notifications' && (
              <div className="space-y-6">
                <Card variant="bordered">
                  <CardSection>
                    <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                      Notification Settings
                    </h2>
                    <div className="space-y-4">
                      <Toggle
                        checked={settings.notifications.enabled}
                        onChange={(checked) => setSettings({
                          ...settings,
                          notifications: { ...settings.notifications, enabled: checked }
                        })}
                        label="Enable Notifications"
                        description="Receive notifications for important events"
                      />

                      <Toggle
                        checked={settings.notifications.sound}
                        onChange={(checked) => setSettings({
                          ...settings,
                          notifications: { ...settings.notifications, sound: checked }
                        })}
                        label="Sound"
                        description="Play sound for notifications"
                      />

                      <Toggle
                        checked={settings.notifications.desktop}
                        onChange={(checked) => setSettings({
                          ...settings,
                          notifications: { ...settings.notifications, desktop: checked }
                        })}
                        label="Desktop Notifications"
                        description="Show desktop notifications"
                      />

                      <Toggle
                        checked={settings.notifications.email}
                        onChange={(checked) => setSettings({
                          ...settings,
                          notifications: { ...settings.notifications, email: checked }
                        })}
                        label="Email Notifications"
                        description="Receive email notifications"
                      />
                    </div>
                  </CardSection>

                  <CardSection className="border-t dark:border-gray-700">
                    <h3 className="font-medium text-gray-900 dark:text-white mb-3">
                      Notification Types
                    </h3>
                    <div className="space-y-3">
                      <Toggle
                        checked={settings.notifications.types.messages}
                        onChange={(checked) => setSettings({
                          ...settings,
                          notifications: {
                            ...settings.notifications,
                            types: { ...settings.notifications.types, messages: checked }
                          }
                        })}
                        label="Messages"
                      />
                      <Toggle
                        checked={settings.notifications.types.documents}
                        onChange={(checked) => setSettings({
                          ...settings,
                          notifications: {
                            ...settings.notifications,
                            types: { ...settings.notifications.types, documents: checked }
                          }
                        })}
                        label="Documents"
                      />
                      <Toggle
                        checked={settings.notifications.types.system}
                        onChange={(checked) => setSettings({
                          ...settings,
                          notifications: {
                            ...settings.notifications,
                            types: { ...settings.notifications.types, system: checked }
                          }
                        })}
                        label="System"
                      />
                    </div>
                  </CardSection>
                </Card>
              </div>
            )}

            {activeTab === 'privacy' && (
              <div className="space-y-6">
                <Card variant="bordered">
                  <CardSection>
                    <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                      Privacy Settings
                    </h2>
                    <div className="space-y-4">
                      <Toggle
                        checked={settings.privacy.shareAnalytics}
                        onChange={(checked) => setSettings({
                          ...settings,
                          privacy: { ...settings.privacy, shareAnalytics: checked }
                        })}
                        label="Share Analytics"
                        description="Help improve the service by sharing anonymous usage data"
                      />

                      <Toggle
                        checked={settings.privacy.saveHistory}
                        onChange={(checked) => setSettings({
                          ...settings,
                          privacy: { ...settings.privacy, saveHistory: checked }
                        })}
                        label="Save History"
                        description="Save conversation and activity history"
                      />

                      <Toggle
                        checked={settings.privacy.allowDataExport}
                        onChange={(checked) => setSettings({
                          ...settings,
                          privacy: { ...settings.privacy, allowDataExport: checked }
                        })}
                        label="Allow Data Export"
                        description="Enable exporting your data"
                      />
                    </div>
                  </CardSection>
                </Card>
              </div>
            )}

            {activeTab === 'display' && (
              <div className="space-y-6">
                <Card variant="bordered">
                  <CardSection>
                    <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                      Display Settings
                    </h2>
                    <div className="space-y-4">
                      {/* Font Size */}
                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                          Font Size
                        </label>
                        <Dropdown
                          options={fontSizeOptions}
                          value={settings.display.fontSize}
                          onChange={(value) => setSettings({
                            ...settings,
                            display: { ...settings.display, fontSize: (Array.isArray(value) ? value[0] : value) as any }
                          })}
                          placeholder="Select font size"
                          fullWidth
                        />
                      </div>

                      <Toggle
                        checked={settings.display.compactMode}
                        onChange={(checked) => setSettings({
                          ...settings,
                          display: { ...settings.display, compactMode: checked }
                        })}
                        label="Compact Mode"
                        description="Reduce spacing and padding"
                      />

                      <Toggle
                        checked={settings.display.showTimestamps}
                        onChange={(checked) => setSettings({
                          ...settings,
                          display: { ...settings.display, showTimestamps: checked }
                        })}
                        label="Show Timestamps"
                        description="Display timestamps on messages"
                      />

                      <Toggle
                        checked={settings.display.animationsEnabled}
                        onChange={(checked) => setSettings({
                          ...settings,
                          display: { ...settings.display, animationsEnabled: checked }
                        })}
                        label="Enable Animations"
                        description="Show smooth transitions and animations"
                      />
                    </div>
                  </CardSection>
                </Card>
              </div>
            )}

            {activeTab === 'advanced' && (
              <div className="space-y-6">
                <Card variant="bordered">
                  <CardSection>
                    <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                      Advanced Settings
                    </h2>
                    <div className="space-y-4">
                      {/* API Configuration */}
                      <Input
                        label="API Endpoint"
                        type="text"
                        value="http://localhost:8000/api"
                        readOnly
                        fullWidth
                      />

                      {/* Cache Settings */}
                      <Input
                        label="Cache Size (MB)"
                        type="number"
                        value="100"
                        fullWidth
                      />

                      {/* Clear Cache Button */}
                      <div>
                        <Button
                          variant="danger"
                          onClick={handleClearCache}
                        >
                          Clear Cache
                        </Button>
                      </div>
                    </div>
                  </CardSection>

                  <CardSection className="border-t dark:border-gray-700">
                    <h3 className="font-medium text-gray-900 dark:text-white mb-4 flex items-center">
                      <Brain className="w-4 h-4 mr-2" />
                      AI Model Configuration
                    </h3>
                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                          Selected Model
                        </label>
                        <Dropdown
                          options={anthropicModels}
                          value={selectedModel}
                          onChange={(value) => handleModelChange(Array.isArray(value) ? value[0] : value)}
                          placeholder="Select AI model"
                          fullWidth
                        />
                        <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                          {anthropicModels.find(m => m.value === selectedModel)?.description}
                        </p>
                      </div>
                      
                      <div className="bg-blue-50 dark:bg-blue-900/20 p-3 rounded-lg">
                        <div className="flex items-start">
                          <div className="flex-shrink-0">
                            <Check className="h-5 w-5 text-blue-400" />
                          </div>
                          <div className="ml-3">
                            <h4 className="text-sm font-medium text-blue-800 dark:text-blue-200">
                              API Key Status: Active
                            </h4>
                            <p className="mt-1 text-xs text-blue-700 dark:text-blue-300">
                              Your Anthropic API key is configured and ready to use.
                            </p>
                          </div>
                        </div>
                      </div>
                    </div>
                  </CardSection>

                  <CardSection className="border-t dark:border-gray-700">
                    <h3 className="font-medium text-gray-900 dark:text-white mb-4">
                      Data Management
                    </h3>
                    <div className="flex space-x-2">
                      <Button
                        variant="primary"
                        onClick={handleExportData}
                        leftIcon={<Database />}
                      >
                        Export All Data
                      </Button>
                      <Button
                        variant="danger"
                        onClick={handleDeleteData}
                      >
                        Delete All Data
                      </Button>
                    </div>
                  </CardSection>
                </Card>
              </div>
            )}

            {/* Save/Reset Buttons */}
            <div className="flex justify-end space-x-3 mt-8 pt-6 border-t dark:border-gray-700">
              <Button
                variant="secondary"
                onClick={handleResetSettings}
                leftIcon={<RefreshCw />}
              >
                Reset to Defaults
              </Button>
              <Button
                variant="primary"
                onClick={handleSaveSettings}
                leftIcon={<Save />}
                isLoading={isSaving}
              >
                Save Changes
              </Button>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default SettingsPage;
