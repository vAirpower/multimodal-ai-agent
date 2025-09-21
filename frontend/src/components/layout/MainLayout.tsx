import React, { ReactNode } from 'react';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { useLocation } from 'react-router-dom';

interface MainLayoutProps {
  children: ReactNode;
  title?: string;
  subtitle?: string;
}

// Map routes to their display titles
const routeTitles: Record<string, { title: string; subtitle?: string }> = {
  '/dashboard': { title: 'Dashboard', subtitle: 'Overview of your AI agent activity' },
  '/chat': { title: 'Chat', subtitle: 'Interact with your multimodal AI assistant' },
  '/documents': { title: 'Documents', subtitle: 'Manage and analyze your documents' },
  '/memory': { title: 'Memory', subtitle: 'View and manage agent memory' },
  '/tools': { title: 'Tools', subtitle: 'Available tools and integrations' },
  '/activity': { title: 'Activity', subtitle: 'View your recent activity' },
  '/settings': { title: 'Settings', subtitle: 'Configure your preferences' },
  '/profile': { title: 'Profile', subtitle: 'Manage your account' },
  '/help': { title: 'Help & Support', subtitle: 'Get help and documentation' },
  '/notifications': { title: 'Notifications', subtitle: 'View all notifications' },
  '/search': { title: 'Search Results', subtitle: 'Search across all content' },
};

export const MainLayout: React.FC<MainLayoutProps> = ({ 
  children, 
  title: propTitle, 
  subtitle: propSubtitle 
}) => {
  const location = useLocation();
  
  // Get title from route if not provided via props
  const routeInfo = routeTitles[location.pathname] || {};
  const title = propTitle || routeInfo.title;
  const subtitle = propSubtitle || routeInfo.subtitle;

  return (
    <div className="flex h-screen bg-gray-950 text-white overflow-hidden">
      {/* Sidebar */}
      <Sidebar />
      
      {/* Main Content Area */}
      <div className="flex-1 flex flex-col lg:ml-64">
        {/* Header */}
        <Header title={title} subtitle={subtitle} />
        
        {/* Page Content */}
        <main className="flex-1 overflow-y-auto">
          <div className="container mx-auto px-6 py-8">
            {children}
          </div>
        </main>
        
        {/* Footer (optional) */}
        <footer className="bg-gray-900 border-t border-gray-800 px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="text-xs text-gray-500">
              © 2025 Multimodal AI Agent. All rights reserved.
            </div>
            <div className="flex items-center space-x-4">
              <a href="#" className="text-xs text-gray-500 hover:text-gray-300">
                Terms
              </a>
              <a href="#" className="text-xs text-gray-500 hover:text-gray-300">
                Privacy
              </a>
              <a href="#" className="text-xs text-gray-500 hover:text-gray-300">
                API Status
              </a>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
};

// Export a wrapper component for easy use in routes
export const withMainLayout = (Component: React.ComponentType<any>, layoutProps?: Omit<MainLayoutProps, 'children'>) => {
  return (props: any) => (
    <MainLayout {...layoutProps}>
      <Component {...props} />
    </MainLayout>
  );
};
