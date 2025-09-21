import React, { useState, useEffect } from 'react';
import { useAuthStore } from '../store/authStore';
import { 
  Clock, 
  TrendingUp, 
  Calendar, 
  Activity as ActivityIcon,
  FileText,
  MessageSquare,
  Cpu,
  Database,
  Filter,
  Download,
  RefreshCw
} from 'lucide-react';
import Button from '../components/ui/Button';
import Card, { CardSection } from '../components/ui/Card';
import Dropdown from '../components/ui/Dropdown';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import { useToast } from '../components/ui/Toast';

interface ActivityItem {
  id: string;
  type: 'chat' | 'document' | 'memory' | 'tool' | 'system';
  action: string;
  description: string;
  timestamp: string;
  metadata?: Record<string, any>;
  userId: string;
  icon?: string;
  status?: 'success' | 'error' | 'pending';
}

interface ActivityStats {
  totalActivities: number;
  todayActivities: number;
  weekActivities: number;
  mostActiveHour: number;
  topActivityType: string;
}

const ActivityPage: React.FC = () => {
  const { user } = useAuthStore();
  const toast = useToast();
  const [activities, setActivities] = useState<ActivityItem[]>([]);
  const [filteredActivities, setFilteredActivities] = useState<ActivityItem[]>([]);
  const [stats, setStats] = useState<ActivityStats>({
    totalActivities: 0,
    todayActivities: 0,
    weekActivities: 0,
    mostActiveHour: 14,
    topActivityType: 'chat'
  });
  const [loading, setLoading] = useState(true);
  const [selectedType, setSelectedType] = useState<string>('all');
  const [dateRange, setDateRange] = useState<'today' | 'week' | 'month' | 'all'>('week');
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchActivities();
  }, []);

  useEffect(() => {
    filterActivities();
  }, [activities, selectedType, dateRange]);

  const fetchActivities = async () => {
    try {
      setLoading(true);
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Mock data for demonstration
      const mockActivities: ActivityItem[] = [
        {
          id: '1',
          type: 'chat',
          action: 'New Conversation',
          description: 'Started conversation about project architecture',
          timestamp: new Date(Date.now() - 1000 * 60 * 5).toISOString(),
          userId: user?.id || '',
          status: 'success'
        },
        {
          id: '2',
          type: 'document',
          action: 'Document Upload',
          description: 'Uploaded technical_spec.pdf (2.5 MB)',
          timestamp: new Date(Date.now() - 1000 * 60 * 30).toISOString(),
          userId: user?.id || '',
          status: 'success'
        },
        {
          id: '3',
          type: 'memory',
          action: 'Memory Created',
          description: 'Stored new semantic memory about API endpoints',
          timestamp: new Date(Date.now() - 1000 * 60 * 60).toISOString(),
          userId: user?.id || '',
          status: 'success'
        },
        {
          id: '4',
          type: 'tool',
          action: 'Tool Executed',
          description: 'Web search for "React best practices 2025"',
          timestamp: new Date(Date.now() - 1000 * 60 * 120).toISOString(),
          userId: user?.id || '',
          status: 'success'
        },
        {
          id: '5',
          type: 'system',
          action: 'System Update',
          description: 'Model configuration updated to Claude 3 Opus',
          timestamp: new Date(Date.now() - 1000 * 60 * 180).toISOString(),
          userId: user?.id || '',
          status: 'success'
        },
        {
          id: '6',
          type: 'chat',
          action: 'Message Sent',
          description: 'Asked about database optimization strategies',
          timestamp: new Date(Date.now() - 1000 * 60 * 240).toISOString(),
          userId: user?.id || '',
          status: 'success'
        },
        {
          id: '7',
          type: 'document',
          action: 'Document Processed',
          description: 'Successfully indexed requirements.docx',
          timestamp: new Date(Date.now() - 1000 * 60 * 360).toISOString(),
          userId: user?.id || '',
          status: 'success'
        },
        {
          id: '8',
          type: 'memory',
          action: 'Memory Retrieved',
          description: 'Retrieved 5 relevant memories for context',
          timestamp: new Date(Date.now() - 1000 * 60 * 480).toISOString(),
          userId: user?.id || '',
          status: 'success'
        }
      ];
      
      setActivities(mockActivities);
      calculateStats(mockActivities);
    } catch (error) {
      toast.error('Failed to fetch activities');
    } finally {
      setLoading(false);
    }
  };

  const calculateStats = (activityList: ActivityItem[]) => {
    const now = new Date();
    const todayStart = new Date(now.setHours(0, 0, 0, 0));
    const weekStart = new Date(now.setDate(now.getDate() - 7));
    
    const todayCount = activityList.filter(
      a => new Date(a.timestamp) >= todayStart
    ).length;
    
    const weekCount = activityList.filter(
      a => new Date(a.timestamp) >= weekStart
    ).length;
    
    const typeCounts = activityList.reduce((acc, activity) => {
      acc[activity.type] = (acc[activity.type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
    
    const topType = Object.entries(typeCounts).sort((a, b) => b[1] - a[1])[0]?.[0] || 'chat';
    
    setStats({
      totalActivities: activityList.length,
      todayActivities: todayCount,
      weekActivities: weekCount,
      mostActiveHour: 14,
      topActivityType: topType
    });
  };

  const filterActivities = () => {
    let filtered = [...activities];
    
    // Filter by type
    if (selectedType !== 'all') {
      filtered = filtered.filter(a => a.type === selectedType);
    }
    
    // Filter by date range
    const now = new Date();
    switch (dateRange) {
      case 'today':
        const todayStart = new Date(now.setHours(0, 0, 0, 0));
        filtered = filtered.filter(a => new Date(a.timestamp) >= todayStart);
        break;
      case 'week':
        const weekStart = new Date(now.setDate(now.getDate() - 7));
        filtered = filtered.filter(a => new Date(a.timestamp) >= weekStart);
        break;
      case 'month':
        const monthStart = new Date(now.setMonth(now.getMonth() - 1));
        filtered = filtered.filter(a => new Date(a.timestamp) >= monthStart);
        break;
    }
    
    setFilteredActivities(filtered);
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await fetchActivities();
    setRefreshing(false);
    toast.success('Activities refreshed');
  };

  const handleExport = () => {
    const dataStr = JSON.stringify(filteredActivities, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    const exportFileDefaultName = `activities_${new Date().toISOString()}.json`;
    
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
    
    toast.success('Activities exported');
  };

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'chat':
        return <MessageSquare className="w-4 h-4" />;
      case 'document':
        return <FileText className="w-4 h-4" />;
      case 'memory':
        return <Database className="w-4 h-4" />;
      case 'tool':
        return <Cpu className="w-4 h-4" />;
      case 'system':
        return <ActivityIcon className="w-4 h-4" />;
      default:
        return <ActivityIcon className="w-4 h-4" />;
    }
  };

  const getActivityColor = (type: string) => {
    switch (type) {
      case 'chat':
        return 'text-blue-400 bg-blue-900/20';
      case 'document':
        return 'text-green-400 bg-green-900/20';
      case 'memory':
        return 'text-purple-400 bg-purple-900/20';
      case 'tool':
        return 'text-yellow-400 bg-yellow-900/20';
      case 'system':
        return 'text-gray-400 bg-gray-900/20';
      default:
        return 'text-gray-400 bg-gray-900/20';
    }
  };

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins} minutes ago`;
    if (diffMins < 1440) return `${Math.floor(diffMins / 60)} hours ago`;
    return date.toLocaleDateString();
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  // Options for dropdowns
  const typeOptions = [
    { value: 'all', label: 'All Types' },
    { value: 'chat', label: 'Chat' },
    { value: 'document', label: 'Documents' },
    { value: 'memory', label: 'Memory' },
    { value: 'tool', label: 'Tools' },
    { value: 'system', label: 'System' }
  ];

  const dateRangeOptions = [
    { value: 'today', label: 'Today' },
    { value: 'week', label: 'This Week' },
    { value: 'month', label: 'This Month' },
    { value: 'all', label: 'All Time' }
  ];

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Activity Timeline</h1>
        <p className="text-gray-400">Track your interactions and system events</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <Card variant="bordered" className="p-4">
          <div className="flex items-center justify-between mb-2">
            <ActivityIcon className="w-5 h-5 text-blue-400" />
            <span className="text-xs text-gray-400">Total</span>
          </div>
          <div className="text-2xl font-bold">{stats.totalActivities}</div>
          <div className="text-xs text-gray-400">All activities</div>
        </Card>

        <Card variant="bordered" className="p-4">
          <div className="flex items-center justify-between mb-2">
            <Clock className="w-5 h-5 text-green-400" />
            <span className="text-xs text-gray-400">Today</span>
          </div>
          <div className="text-2xl font-bold">{stats.todayActivities}</div>
          <div className="text-xs text-gray-400">Activities today</div>
        </Card>

        <Card variant="bordered" className="p-4">
          <div className="flex items-center justify-between mb-2">
            <Calendar className="w-5 h-5 text-purple-400" />
            <span className="text-xs text-gray-400">This Week</span>
          </div>
          <div className="text-2xl font-bold">{stats.weekActivities}</div>
          <div className="text-xs text-gray-400">Weekly activities</div>
        </Card>

        <Card variant="bordered" className="p-4">
          <div className="flex items-center justify-between mb-2">
            <TrendingUp className="w-5 h-5 text-yellow-400" />
            <span className="text-xs text-gray-400">Peak Hour</span>
          </div>
          <div className="text-2xl font-bold">{stats.mostActiveHour}:00</div>
          <div className="text-xs text-gray-400">Most active time</div>
        </Card>
      </div>

      {/* Filters and Actions */}
      <Card variant="default" className="p-4 mb-6">
        <div className="flex flex-wrap gap-4 items-center justify-between">
          <div className="flex gap-2">
            <Dropdown
              options={typeOptions}
              value={selectedType}
              onChange={(value) => setSelectedType(Array.isArray(value) ? value[0] : value)}
              placeholder="Select type"
              className="min-w-[150px]"
            />

            <Dropdown
              options={dateRangeOptions}
              value={dateRange}
              onChange={(value) => setDateRange((Array.isArray(value) ? value[0] : value) as any)}
              placeholder="Select range"
              className="min-w-[150px]"
            />
          </div>

          <div className="flex gap-2">
            <Button
              variant="secondary"
              size="md"
              leftIcon={<RefreshCw className="w-4 h-4" />}
              onClick={handleRefresh}
              disabled={refreshing}
              isLoading={refreshing}
            >
              Refresh
            </Button>
            <Button
              variant="secondary"
              size="md"
              leftIcon={<Download className="w-4 h-4" />}
              onClick={handleExport}
            >
              Export
            </Button>
          </div>
        </div>
      </Card>

      {/* Activity Timeline */}
      <div className="space-y-4">
        {filteredActivities.length === 0 ? (
          <Card variant="default" className="p-8 text-center">
            <ActivityIcon className="w-12 h-12 text-gray-600 mx-auto mb-3" />
            <p className="text-gray-400">No activities found for the selected filters</p>
          </Card>
        ) : (
          filteredActivities.map((activity) => (
            <Card
              key={activity.id}
              variant="bordered"
              hoverable
              className="p-4"
            >
              <div className="flex items-start gap-4">
                <div className={`p-2 rounded-lg ${getActivityColor(activity.type)}`}>
                  {getActivityIcon(activity.type)}
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between mb-1">
                    <h3 className="font-semibold">{activity.action}</h3>
                    <span className="text-xs text-gray-400">
                      {formatTimestamp(activity.timestamp)}
                    </span>
                  </div>
                  <p className="text-sm text-gray-400 mb-2">{activity.description}</p>
                  <div className="flex items-center gap-4 text-xs text-gray-500">
                    <span className="flex items-center gap-1">
                      <Filter className="w-3 h-3" />
                      {activity.type}
                    </span>
                    {activity.status && (
                      <span className={`flex items-center gap-1 ${
                        activity.status === 'success' ? 'text-green-400' :
                        activity.status === 'error' ? 'text-red-400' :
                        'text-yellow-400'
                      }`}>
                        • {activity.status}
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
};

export default ActivityPage;
