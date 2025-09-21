import React, { useState, useRef } from 'react';
import { useAuthStore } from '../store/authStore';
import { 
  User,
  Mail,
  Phone,
  MapPin,
  Calendar,
  Shield,
  Bell,
  Eye,
  Key,
  LogOut,
  Camera,
  Edit2,
  Save,
  X,
  Activity,
  Award,
  TrendingUp,
  Clock
} from 'lucide-react';
import Button from '../components/ui/Button';
import Card, { CardSection } from '../components/ui/Card';
import Input, { Textarea } from '../components/ui/Input';
import { useToast } from '../components/ui/Toast';

interface UserProfile {
  id: string;
  username: string;
  email: string;
  fullName: string;
  phone?: string;
  location?: string;
  bio?: string;
  avatar?: string;
  createdAt: string;
  lastLogin: string;
  role: 'user' | 'admin';
  preferences: {
    emailNotifications: boolean;
    pushNotifications: boolean;
    twoFactorAuth: boolean;
    publicProfile: boolean;
  };
  stats: {
    totalConversations: number;
    totalMessages: number;
    documentsUploaded: number;
    memoriesCreated: number;
    toolsUsed: number;
    accountAge: number;
  };
}

const ProfilePage: React.FC = () => {
  const toast = useToast();
  const { user, logout } = useAuthStore();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'security' | 'activity'>('overview');
  
  const [profile, setProfile] = useState<UserProfile>({
    id: user?.id || '1',
    username: user?.email?.split('@')[0] || 'johndoe',
    email: user?.email || 'john.doe@example.com',
    fullName: user?.name || 'John Doe',
    phone: '+1 (555) 123-4567',
    location: 'San Francisco, CA',
    bio: 'AI enthusiast and software developer. Building the future of intelligent applications.',
    avatar: '',
    createdAt: '2024-01-15T00:00:00Z',
    lastLogin: new Date().toISOString(),
    role: 'user',
    preferences: {
      emailNotifications: true,
      pushNotifications: false,
      twoFactorAuth: false,
      publicProfile: false
    },
    stats: {
      totalConversations: 47,
      totalMessages: 892,
      documentsUploaded: 23,
      memoriesCreated: 156,
      toolsUsed: 78,
      accountAge: 348
    }
  });

  const [editedProfile, setEditedProfile] = useState(profile);

  const handleEditToggle = () => {
    if (isEditing) {
      setEditedProfile(profile);
    }
    setIsEditing(!isEditing);
  };

  const handleSave = async () => {
    setLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      setProfile(editedProfile);
      setIsEditing(false);
      toast.success('Profile updated successfully');
    } catch (error) {
      toast.error('Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  const handleAvatarClick = () => {
    if (isEditing) {
      fileInputRef.current?.click();
    }
  };

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setEditedProfile({ ...editedProfile, avatar: reader.result as string });
      };
      reader.readAsDataURL(file);
      toast.success('Avatar uploaded successfully');
    }
  };

  const handlePreferenceToggle = (key: keyof UserProfile['preferences']) => {
    setProfile({
      ...profile,
      preferences: {
        ...profile.preferences,
        [key]: !profile.preferences[key]
      }
    });
    toast.success(`${key.replace(/([A-Z])/g, ' $1').trim()} ${!profile.preferences[key] ? 'enabled' : 'disabled'}`);
  };

  const handlePasswordChange = () => {
    toast.success('Password reset email sent');
  };

  const handleLogout = () => {
    logout();
    toast.success('Logged out successfully');
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const getInitials = (name: string) => {
    return name
      .split(' ')
      .map(n => n[0])
      .join('')
      .toUpperCase();
  };

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Profile</h1>
        <p className="text-gray-400">Manage your personal information and preferences</p>
      </div>

      {/* Profile Header */}
      <Card variant="default" className="mb-6">
        <CardSection>
          <div className="flex items-start justify-between">
          <div className="flex items-center gap-6">
            {/* Avatar */}
            <div 
              className={`relative ${isEditing ? 'cursor-pointer' : ''}`}
              onClick={handleAvatarClick}
            >
              <div className="w-24 h-24 rounded-full bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center text-white text-2xl font-bold">
                {editedProfile.avatar ? (
                  <img src={editedProfile.avatar} alt={editedProfile.fullName} className="w-full h-full rounded-full object-cover" />
                ) : (
                  getInitials(editedProfile.fullName)
                )}
              </div>
              {isEditing && (
                <div className="absolute bottom-0 right-0 bg-blue-600 rounded-full p-2">
                  <Camera className="w-4 h-4 text-white" />
                </div>
              )}
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileChange}
                className="hidden"
              />
            </div>

            {/* Basic Info */}
            <div>
              {isEditing ? (
                <input
                  type="text"
                  value={editedProfile.fullName}
                  onChange={(e) => setEditedProfile({ ...editedProfile, fullName: e.target.value })}
                  className="text-2xl font-bold bg-gray-700 px-3 py-1 rounded-lg mb-2"
                />
              ) : (
                <h2 className="text-2xl font-bold mb-1">{profile.fullName}</h2>
              )}
              <p className="text-gray-400">@{profile.username}</p>
              <div className="flex items-center gap-4 mt-3 text-sm text-gray-500">
                <span className="flex items-center gap-1">
                  <Calendar className="w-4 h-4" />
                  Joined {formatDate(profile.createdAt)}
                </span>
                <span className="flex items-center gap-1">
                  <Shield className="w-4 h-4" />
                  {profile.role}
                </span>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-2">
            {isEditing ? (
              <>
                <Button
                  variant="primary"
                  onClick={handleSave}
                  disabled={loading}
                  isLoading={loading}
                  leftIcon={<Save size={16} />}
                >
                  Save
                </Button>
                <Button
                  variant="ghost"
                  onClick={handleEditToggle}
                  leftIcon={<X size={16} />}
                >
                  Cancel
                </Button>
              </>
            ) : (
              <Button
                variant="secondary"
                onClick={handleEditToggle}
                leftIcon={<Edit2 size={16} />}
              >
                Edit Profile
              </Button>
            )}
          </div>
          </div>
        </CardSection>
      </Card>

      {/* Tabs */}
      <div className="flex gap-4 mb-6">
        <Button
          variant={activeTab === 'overview' ? 'primary' : 'ghost'}
          onClick={() => setActiveTab('overview')}
        >
          Overview
        </Button>
        <Button
          variant={activeTab === 'security' ? 'primary' : 'ghost'}
          onClick={() => setActiveTab('security')}
        >
          Security & Privacy
        </Button>
        <Button
          variant={activeTab === 'activity' ? 'primary' : 'ghost'}
          onClick={() => setActiveTab('activity')}
        >
          Activity Stats
        </Button>
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Contact Information */}
          <Card variant="default">
            <CardSection>
              <h3 className="text-lg font-semibold mb-4">Contact Information</h3>
              <div className="space-y-4">
                <div>
                  {isEditing ? (
                    <Input
                      type="email"
                      label="Email"
                      value={editedProfile.email}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => setEditedProfile({ ...editedProfile, email: e.target.value })}
                      fullWidth
                    />
                  ) : (
                    <div>
                      <label className="text-sm text-gray-400 mb-1 block">Email</label>
                      <div className="flex items-center gap-2">
                        <Mail className="w-4 h-4 text-gray-400" />
                        <span>{profile.email}</span>
                      </div>
                    </div>
                  )}
                </div>
                <div>
                  {isEditing ? (
                    <Input
                      type="tel"
                      label="Phone"
                      value={editedProfile.phone}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => setEditedProfile({ ...editedProfile, phone: e.target.value })}
                      fullWidth
                    />
                  ) : (
                    <div>
                      <label className="text-sm text-gray-400 mb-1 block">Phone</label>
                      <div className="flex items-center gap-2">
                        <Phone className="w-4 h-4 text-gray-400" />
                        <span>{profile.phone || 'Not provided'}</span>
                      </div>
                    </div>
                  )}
                </div>
                <div>
                  {isEditing ? (
                    <Input
                      type="text"
                      label="Location"
                      value={editedProfile.location}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => setEditedProfile({ ...editedProfile, location: e.target.value })}
                      fullWidth
                    />
                  ) : (
                    <div>
                      <label className="text-sm text-gray-400 mb-1 block">Location</label>
                      <div className="flex items-center gap-2">
                        <MapPin className="w-4 h-4 text-gray-400" />
                        <span>{profile.location || 'Not provided'}</span>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </CardSection>
          </Card>

          {/* Bio */}
          <Card variant="default">
            <CardSection>
              <h3 className="text-lg font-semibold mb-4">Bio</h3>
              {isEditing ? (
                <Textarea
                  value={editedProfile.bio}
                  onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => setEditedProfile({ ...editedProfile, bio: e.target.value })}
                  rows={6}
                  placeholder="Tell us about yourself..."
                  fullWidth
                />
              ) : (
                <p className="text-gray-300">{profile.bio || 'No bio provided'}</p>
              )}
            </CardSection>
          </Card>
        </div>
      )}

      {activeTab === 'security' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Security Settings */}
          <Card variant="default">
            <CardSection>
              <h3 className="text-lg font-semibold mb-4">Security Settings</h3>
              <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Shield className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="font-medium">Two-Factor Authentication</p>
                    <p className="text-sm text-gray-400">Add an extra layer of security</p>
                  </div>
                </div>
                <button
                  onClick={() => handlePreferenceToggle('twoFactorAuth')}
                  className={`w-12 h-6 rounded-full transition-colors ${
                    profile.preferences.twoFactorAuth ? 'bg-blue-600' : 'bg-gray-600'
                  }`}
                >
                  <div className={`w-5 h-5 rounded-full bg-white transition-transform ${
                    profile.preferences.twoFactorAuth ? 'translate-x-6' : 'translate-x-0.5'
                  }`} />
                </button>
              </div>

                <div className="pt-4 border-t border-gray-700">
                  <Button
                    variant="secondary"
                    onClick={handlePasswordChange}
                    leftIcon={<Key size={16} />}
                    fullWidth
                  >
                    Change Password
                  </Button>
                </div>

                <div>
                  <Button
                    variant="danger"
                    onClick={handleLogout}
                    leftIcon={<LogOut size={16} />}
                    fullWidth
                  >
                    Sign Out
                  </Button>
                </div>
              </div>
            </CardSection>
          </Card>

          {/* Privacy Settings */}
          <Card variant="default">
            <CardSection>
              <h3 className="text-lg font-semibold mb-4">Privacy Settings</h3>
              <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Bell className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="font-medium">Email Notifications</p>
                    <p className="text-sm text-gray-400">Receive updates via email</p>
                  </div>
                </div>
                <button
                  onClick={() => handlePreferenceToggle('emailNotifications')}
                  className={`w-12 h-6 rounded-full transition-colors ${
                    profile.preferences.emailNotifications ? 'bg-blue-600' : 'bg-gray-600'
                  }`}
                >
                  <div className={`w-5 h-5 rounded-full bg-white transition-transform ${
                    profile.preferences.emailNotifications ? 'translate-x-6' : 'translate-x-0.5'
                  }`} />
                </button>
              </div>

              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Eye className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="font-medium">Public Profile</p>
                    <p className="text-sm text-gray-400">Make profile visible to others</p>
                  </div>
                </div>
                <button
                  onClick={() => handlePreferenceToggle('publicProfile')}
                  className={`w-12 h-6 rounded-full transition-colors ${
                    profile.preferences.publicProfile ? 'bg-blue-600' : 'bg-gray-600'
                  }`}
                >
                  <div className={`w-5 h-5 rounded-full bg-white transition-transform ${
                    profile.preferences.publicProfile ? 'translate-x-6' : 'translate-x-0.5'
                  }`} />
                </button>
                </div>
              </div>
            </CardSection>
          </Card>
        </div>
      )}

      {activeTab === 'activity' && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Activity Stats */}
          <Card variant="elevated">
            <CardSection>
              <div className="flex items-center justify-between mb-4">
                <Activity className="w-5 h-5 text-blue-400" />
                <span className="text-xs text-gray-400">Lifetime</span>
              </div>
              <div className="text-2xl font-bold mb-1">{profile.stats.totalConversations}</div>
              <div className="text-sm text-gray-400">Total Conversations</div>
              <div className="mt-2 text-xs text-green-400">+12% from last month</div>
            </CardSection>
          </Card>

          <Card variant="elevated">
            <CardSection>
              <div className="flex items-center justify-between mb-4">
                <TrendingUp className="w-5 h-5 text-green-400" />
                <span className="text-xs text-gray-400">Lifetime</span>
              </div>
              <div className="text-2xl font-bold mb-1">{profile.stats.totalMessages}</div>
              <div className="text-sm text-gray-400">Messages Sent</div>
              <div className="mt-2 text-xs text-green-400">+24% from last month</div>
            </CardSection>
          </Card>

          <Card variant="elevated">
            <CardSection>
              <div className="flex items-center justify-between mb-4">
                <Award className="w-5 h-5 text-purple-400" />
                <span className="text-xs text-gray-400">Lifetime</span>
              </div>
              <div className="text-2xl font-bold mb-1">{profile.stats.memoriesCreated}</div>
              <div className="text-sm text-gray-400">Memories Created</div>
              <div className="mt-2 text-xs text-green-400">+18% from last month</div>
            </CardSection>
          </Card>

          {/* Activity Summary */}
          <Card variant="default" className="md:col-span-3">
            <CardSection>
              <h3 className="text-lg font-semibold mb-4">Account Summary</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                <div>
                  <p className="text-sm text-gray-400 mb-1">Documents Uploaded</p>
                  <p className="text-xl font-semibold">{profile.stats.documentsUploaded}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-400 mb-1">Tools Used</p>
                  <p className="text-xl font-semibold">{profile.stats.toolsUsed}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-400 mb-1">Account Age</p>
                  <p className="text-xl font-semibold">{profile.stats.accountAge} days</p>
                </div>
                <div>
                  <p className="text-sm text-gray-400 mb-1">Last Login</p>
                  <p className="text-xl font-semibold">Today</p>
                </div>
              </div>
            </CardSection>
          </Card>
        </div>
      )}
    </div>
  );
};

export const Profile = ProfilePage;
export default ProfilePage;
