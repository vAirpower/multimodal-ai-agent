import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Activity,
  FileText,
  MessageSquare,
  Brain,
  Zap,
  ArrowUp,
  ArrowDown,
  Server,
  AlertCircle,
  CheckCircle
} from 'lucide-react';

// Import reusable UI components
import Card, { CardSection, CardGrid } from '@/components/ui/Card';
import Button from '@/components/ui/Button';
import LoadingSpinner from '@/components/ui/LoadingSpinner';
import { useToast } from '@/components/ui/Toast';

interface StatCard {
  title: string;
  value: string | number;
  change?: number;
  icon: React.ElementType;
  color: string;
}

interface ActivityItem {
  id: number;
  type: 'chat' | 'document' | 'memory' | 'tool';
  title: string;
  description: string;
  timestamp: string;
  icon: React.ElementType;
}

interface SystemStatus {
  service: string;
  status: 'operational' | 'degraded' | 'down';
  latency?: number;
}

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const toast = useToast();
  const [isLoading, setIsLoading] = useState(true);
  const [statsData, setStatsData] = useState<StatCard[]>([]);
  const [activityData, setActivityData] = useState<ActivityItem[]>([]);
  const [systemStatus, setSystemStatus] = useState<SystemStatus[]>([]);

  // Simulated data loading
  useEffect(() => {
    const loadDashboardData = async () => {
      setIsLoading(true);
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Mock data
      setStatsData([
        {
          title: 'Total Conversations',
          value: '1,284',
          change: 12,
          icon: MessageSquare,
          color: 'from-blue-500 to-blue-600'
        },
        {
          title: 'Documents Processed',
          value: '423',
          change: 8,
          icon: FileText,
          color: 'from-purple-500 to-purple-600'
        },
        {
          title: 'Memory Items',
          value: '8,492',
          change: -2,
          icon: Brain,
          color: 'from-green-500 to-green-600'
        },
        {
          title: 'Tools Executed',
          value: '2,847',
          change: 15,
          icon: Zap,
          color: 'from-orange-500 to-orange-600'
        }
      ]);

      setActivityData([
        {
          id: 1,
          type: 'chat',
          title: 'New conversation started',
          description: 'Discussion about machine learning algorithms',
          timestamp: '10 minutes ago',
          icon: MessageSquare
        },
        {
          id: 2,
          type: 'document',
          title: 'Document uploaded',
          description: 'research-paper-2024.pdf (2.4 MB)',
          timestamp: '1 hour ago',
          icon: FileText
        },
        {
          id: 3,
          type: 'memory',
          title: 'Memory optimized',
          description: 'Consolidated 147 memory fragments',
          timestamp: '2 hours ago',
          icon: Brain
        },
        {
          id: 4,
          type: 'tool',
          title: 'Web search completed',
          description: 'Found 23 relevant results for "quantum computing"',
          timestamp: '3 hours ago',
          icon: Zap
        }
      ]);

      setSystemStatus([
        { service: 'API Server', status: 'operational', latency: 124 },
        { service: 'Database', status: 'operational', latency: 45 },
        { service: 'Memory System', status: 'operational', latency: 67 },
        { service: 'LLM Provider', status: 'operational', latency: 320 }
      ]);

      setIsLoading(false);
    };

    loadDashboardData();
  }, []);

  const handleQuickAction = (action: string) => {
    switch (action) {
      case 'chat':
        navigate('/chat');
        break;
      case 'document':
        navigate('/documents');
        break;
      case 'memory':
        navigate('/memory');
        break;
      case 'tools':
        navigate('/tools');
        break;
      default:
        toast.info(`${action} action triggered`);
    }
  };

  const handleRefresh = async () => {
    toast.info('Refreshing dashboard data...');
    setIsLoading(true);
    await new Promise(resolve => setTimeout(resolve, 1500));
    setIsLoading(false);
    toast.success('Dashboard refreshed successfully');
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <LoadingSpinner size="lg" color="primary" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <Card variant="gradient" className="bg-gradient-to-r from-blue-600 to-purple-600">
        <CardSection className="p-6">
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-2xl font-bold mb-2">Welcome back!</h1>
              <p className="text-gray-200">
                Your AI agent is ready to assist. Here's your activity overview.
              </p>
            </div>
            <Button
              variant="secondary"
              size="sm"
              leftIcon={<Activity size={16} />}
              onClick={handleRefresh}
            >
              Refresh
            </Button>
          </div>
        </CardSection>
      </Card>

      {/* Stats Grid */}
      <CardGrid columns={4}>
        {statsData.map((stat) => {
          const Icon = stat.icon;
          const isPositive = (stat.change ?? 0) >= 0;
          
          return (
            <Card key={stat.title} variant="bordered" hoverable>
              <CardSection className="p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className={`p-3 rounded-lg bg-gradient-to-r ${stat.color}`}>
                    <Icon size={24} className="text-white" />
                  </div>
                  {stat.change !== undefined && (
                    <div className={`flex items-center space-x-1 text-sm ${isPositive ? 'text-green-400' : 'text-red-400'}`}>
                      {isPositive ? <ArrowUp size={16} /> : <ArrowDown size={16} />}
                      <span>{Math.abs(stat.change)}%</span>
                    </div>
                  )}
                </div>
                <h3 className="text-gray-400 text-sm mb-1">{stat.title}</h3>
                <p className="text-2xl font-bold">{stat.value}</p>
              </CardSection>
            </Card>
          );
        })}
      </CardGrid>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Activity - 2 columns */}
        <Card 
          variant="default" 
          className="lg:col-span-2"
        >
          <CardSection className="p-6 border-b border-gray-700">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold">Recent Activity</h2>
              <Activity size={20} className="text-gray-400" />
            </div>
          </CardSection>
          <CardSection className="p-6">
            <div className="space-y-4">
              {activityData.map((item) => {
                const Icon = item.icon;
                return (
                  <Card
                    key={item.id}
                    variant="default"
                    hoverable
                    className="bg-gray-700/50"
                  >
                    <CardSection className="p-4">
                      <div className="flex items-start space-x-4">
                        <div className="p-2 bg-gray-700 rounded-lg">
                          <Icon size={20} className="text-gray-400" />
                        </div>
                        <div className="flex-1">
                          <h4 className="text-sm font-medium mb-1">{item.title}</h4>
                          <p className="text-xs text-gray-400">{item.description}</p>
                          <p className="text-xs text-gray-500 mt-2">{item.timestamp}</p>
                        </div>
                      </div>
                    </CardSection>
                  </Card>
                );
              })}
            </div>
          </CardSection>
        </Card>

        {/* System Status - 1 column */}
        <Card 
          variant="default"
        >
          <CardSection className="p-6 border-b border-gray-700">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold">System Status</h2>
              <Server size={20} className="text-gray-400" />
            </div>
          </CardSection>
          <CardSection className="p-6">
            <div className="space-y-4">
              {systemStatus.map((item) => (
                <Card
                  key={item.service}
                  variant="default"
                  className="bg-gray-700/50"
                >
                  <CardSection className="p-3">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className={`w-3 h-3 rounded-full animate-pulse ${
                          item.status === 'operational' ? 'bg-green-500' : 
                          item.status === 'degraded' ? 'bg-yellow-500' : 'bg-red-500'
                        }`} />
                        <span className="text-sm">{item.service}</span>
                      </div>
                      <span className={`text-xs ${
                        item.status === 'operational' ? 'text-green-400' : 
                        item.status === 'degraded' ? 'text-yellow-400' : 'text-red-400'
                      }`}>
                        {item.status === 'operational' ? <CheckCircle size={14} className="inline" /> : <AlertCircle size={14} className="inline" />}
                        {' '}{item.status}
                      </span>
                    </div>
                  </CardSection>
                </Card>
              ))}
            </div>
            
            {/* Performance Metrics */}
            <div className="mt-6 pt-6 border-t border-gray-700">
              <h3 className="text-sm font-medium mb-4">Performance</h3>
              <div className="space-y-3">
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-gray-400">Response Time</span>
                    <span>124ms</span>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-1.5">
                    <div className="bg-green-500 h-1.5 rounded-full" style={{ width: '82%' }} />
                  </div>
                </div>
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-gray-400">Memory Usage</span>
                    <span>67%</span>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-1.5">
                    <div className="bg-yellow-500 h-1.5 rounded-full" style={{ width: '67%' }} />
                  </div>
                </div>
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-gray-400">Queue Length</span>
                    <span>3 tasks</span>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-1.5">
                    <div className="bg-blue-500 h-1.5 rounded-full" style={{ width: '15%' }} />
                  </div>
                </div>
              </div>
            </div>
          </CardSection>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card 
        variant="default"
      >
        <CardSection className="p-6 border-b border-gray-700">
          <h2 className="text-lg font-semibold">Quick Actions</h2>
        </CardSection>
        <CardSection className="p-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Button
              variant="secondary"
              size="lg"
              className="flex-col h-auto py-4"
              onClick={() => handleQuickAction('chat')}
            >
              <MessageSquare size={24} className="mb-2 text-blue-400" />
              <span className="text-sm">New Chat</span>
            </Button>
            <Button
              variant="secondary"
              size="lg"
              className="flex-col h-auto py-4"
              onClick={() => handleQuickAction('document')}
            >
              <FileText size={24} className="mb-2 text-purple-400" />
              <span className="text-sm">Upload Document</span>
            </Button>
            <Button
              variant="secondary"
              size="lg"
              className="flex-col h-auto py-4"
              onClick={() => handleQuickAction('memory')}
            >
              <Brain size={24} className="mb-2 text-green-400" />
              <span className="text-sm">View Memory</span>
            </Button>
            <Button
              variant="secondary"
              size="lg"
              className="flex-col h-auto py-4"
              onClick={() => handleQuickAction('tools')}
            >
              <Zap size={24} className="mb-2 text-orange-400" />
              <span className="text-sm">Run Tool</span>
            </Button>
          </div>
        </CardSection>
      </Card>
    </div>
  );
};
