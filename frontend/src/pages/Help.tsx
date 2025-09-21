import React, { useState } from 'react';
import { 
  HelpCircle, 
  Book, 
  MessageSquare, 
  Video,
  FileText,
  ExternalLink,
  Search,
  ChevronRight,
  ChevronDown,
  Mail,
  Github,
  Globe,
  Zap,
  Shield,
  Code,
  Settings,
  Users
} from 'lucide-react';
import Button from '../components/ui/Button';
import Card, { CardSection } from '../components/ui/Card';
import Input from '../components/ui/Input';
import Dropdown from '../components/ui/Dropdown';
import { useToast } from '../components/ui/Toast';

interface FAQItem {
  id: string;
  question: string;
  answer: string;
  category: string;
}

interface GuideSection {
  id: string;
  title: string;
  icon: React.ReactNode;
  description: string;
  articles: {
    title: string;
    url: string;
  }[];
}

interface ResourceLink {
  title: string;
  description: string;
  url: string;
  icon: React.ReactNode;
}

const HelpPage: React.FC = () => {
  const toast = useToast();
  const [searchQuery, setSearchQuery] = useState('');
  const [expandedFAQ, setExpandedFAQ] = useState<string | null>(null);
  const [selectedCategory, setSelectedCategory] = useState('all');

  const faqItems: FAQItem[] = [
    {
      id: '1',
      question: 'How do I get started with the AI Agent?',
      answer: 'To get started, simply navigate to the Chat page and begin a conversation. The AI agent will guide you through available features and capabilities.',
      category: 'Getting Started'
    },
    {
      id: '2',
      question: 'What file formats are supported for document upload?',
      answer: 'We support PDF, DOCX, TXT, MD, CSV, JSON, and many common code file formats. The maximum file size is 50MB per file.',
      category: 'Documents'
    },
    {
      id: '3',
      question: 'How does the memory system work?',
      answer: 'The memory system automatically stores important information from your conversations and documents. It uses episodic, semantic, and procedural memory types to provide context-aware responses.',
      category: 'Memory'
    },
    {
      id: '4',
      question: 'Can I customize the AI model being used?',
      answer: 'Yes! Go to Settings > Model Configuration to choose between different AI models including GPT-4, Claude 3, and open-source alternatives.',
      category: 'Settings'
    },
    {
      id: '5',
      question: 'How secure is my data?',
      answer: 'All data is encrypted in transit and at rest. We use industry-standard security practices and never share your data with third parties.',
      category: 'Security'
    },
    {
      id: '6',
      question: 'What tools can the AI agent use?',
      answer: 'The agent can use web search, calculator, memory retrieval, document analysis, and custom tools you configure in the Tools section.',
      category: 'Tools'
    },
    {
      id: '7',
      question: 'How do I export my conversation history?',
      answer: 'Navigate to the Chat page, click on the menu button for a conversation, and select "Export". You can export as JSON, PDF, or Markdown.',
      category: 'Export'
    },
    {
      id: '8',
      question: 'Is there an API available?',
      answer: 'Yes, we provide a comprehensive REST API and WebSocket endpoints. Check the API documentation in the Developer Resources section below.',
      category: 'API'
    }
  ];

  const guideSections: GuideSection[] = [
    {
      id: '1',
      title: 'Quick Start Guide',
      icon: <Zap className="w-5 h-5" />,
      description: 'Get up and running in minutes',
      articles: [
        { title: 'Creating your first conversation', url: '#' },
        { title: 'Uploading and analyzing documents', url: '#' },
        { title: 'Understanding AI responses', url: '#' },
        { title: 'Basic configuration', url: '#' }
      ]
    },
    {
      id: '2',
      title: 'Advanced Features',
      icon: <Code className="w-5 h-5" />,
      description: 'Master powerful capabilities',
      articles: [
        { title: 'Custom tool integration', url: '#' },
        { title: 'Memory management strategies', url: '#' },
        { title: 'Prompt engineering tips', url: '#' },
        { title: 'Workflow automation', url: '#' }
      ]
    },
    {
      id: '3',
      title: 'Security & Privacy',
      icon: <Shield className="w-5 h-5" />,
      description: 'Keep your data safe',
      articles: [
        { title: 'Security best practices', url: '#' },
        { title: 'Privacy settings guide', url: '#' },
        { title: 'Data retention policies', url: '#' },
        { title: 'Access control management', url: '#' }
      ]
    },
    {
      id: '4',
      title: 'Troubleshooting',
      icon: <Settings className="w-5 h-5" />,
      description: 'Solve common issues',
      articles: [
        { title: 'Connection problems', url: '#' },
        { title: 'Performance optimization', url: '#' },
        { title: 'Error messages explained', url: '#' },
        { title: 'Reset and recovery options', url: '#' }
      ]
    }
  ];

  const resourceLinks: ResourceLink[] = [
    {
      title: 'API Documentation',
      description: 'Complete REST API and WebSocket reference',
      url: 'https://api.docs.example.com',
      icon: <FileText className="w-6 h-6" />
    },
    {
      title: 'Video Tutorials',
      description: 'Step-by-step video guides and walkthroughs',
      url: 'https://youtube.example.com',
      icon: <Video className="w-6 h-6" />
    },
    {
      title: 'Community Forum',
      description: 'Connect with other users and get help',
      url: 'https://forum.example.com',
      icon: <Users className="w-6 h-6" />
    },
    {
      title: 'GitHub Repository',
      description: 'Source code and contribution guidelines',
      url: 'https://github.com/example/repo',
      icon: <Github className="w-6 h-6" />
    }
  ];

  const filteredFAQs = faqItems.filter(item => {
    const matchesSearch = item.question.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          item.answer.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = selectedCategory === 'all' || item.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  const categories = ['all', ...Array.from(new Set(faqItems.map(item => item.category)))];

  const toggleFAQ = (id: string) => {
    setExpandedFAQ(expandedFAQ === id ? null : id);
  };

  const handleContactSupport = () => {
    toast.success('Opening support ticket form...');
    // In production, this would open a support ticket modal or redirect
  };

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Help Center</h1>
        <p className="text-gray-400">Find answers, guides, and resources to help you get the most out of our platform</p>
      </div>

      {/* Search Bar */}
      <Card variant="default" className="mb-8">
        <CardSection>
          <div className="max-w-2xl mx-auto">
            <Input
              type="text"
              value={searchQuery}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setSearchQuery(e.target.value)}
              placeholder="Search for help articles, FAQs, and guides..."
              leftIcon={<Search size={20} />}
              fullWidth
            />
          </div>
        </CardSection>
      </Card>

      {/* Quick Links */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        {guideSections.map((section) => (
          <Card
            key={section.id}
            variant="bordered"
            hoverable
            className="cursor-pointer"
          >
            <CardSection>
              <div className="flex items-center gap-3 mb-3">
                <div className="p-2 bg-blue-900/20 rounded-lg text-blue-400">
                  {section.icon}
                </div>
                <h3 className="font-semibold">{section.title}</h3>
              </div>
              <p className="text-sm text-gray-400 mb-3">{section.description}</p>
              <div className="flex items-center text-xs text-blue-400 hover:text-blue-300">
                <span>{section.articles.length} articles</span>
                <ChevronRight className="w-3 h-3 ml-1" />
              </div>
            </CardSection>
          </Card>
        ))}
      </div>

      {/* FAQ Section */}
      <Card variant="default" className="mb-8">
        <CardSection>
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold">Frequently Asked Questions</h2>
            <div className="w-48">
              <Dropdown
                options={categories.map(cat => ({
                  value: cat,
                  label: cat === 'all' ? 'All Categories' : cat
                }))}
                value={selectedCategory}
                onChange={(value) => setSelectedCategory(value as string)}
                placeholder="Select category"
              />
            </div>
          </div>

        <div className="space-y-3">
          {filteredFAQs.length === 0 ? (
            <p className="text-gray-400 text-center py-8">No FAQs found matching your search</p>
          ) : (
            filteredFAQs.map((faq) => (
              <div
                key={faq.id}
                className="border border-gray-700 rounded-lg overflow-hidden"
              >
                <button
                  onClick={() => toggleFAQ(faq.id)}
                  className="w-full px-4 py-3 flex items-center justify-between text-left hover:bg-gray-700/50 transition-colors"
                >
                  <div className="flex-1">
                    <h3 className="font-medium">{faq.question}</h3>
                    <span className="text-xs text-gray-400 mt-1">{faq.category}</span>
                  </div>
                  {expandedFAQ === faq.id ? (
                    <ChevronDown className="w-4 h-4 text-gray-400" />
                  ) : (
                    <ChevronRight className="w-4 h-4 text-gray-400" />
                  )}
                </button>
                {expandedFAQ === faq.id && (
                  <div className="px-4 py-3 bg-gray-700/30 border-t border-gray-700">
                    <p className="text-sm text-gray-300">{faq.answer}</p>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
        </CardSection>
      </Card>

      {/* Resources */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4">Developer Resources</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {resourceLinks.map((resource, index) => (
            <Card
              key={index}
              variant="bordered"
              hoverable
              onClick={() => window.open(resource.url, '_blank')}
              className="cursor-pointer"
            >
              <CardSection className="flex items-start gap-4">
                <div className="p-2 bg-gray-700 rounded-lg text-gray-400">
                  {resource.icon}
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold flex items-center gap-2">
                    {resource.title}
                    <ExternalLink className="w-3 h-3 text-gray-400" />
                  </h3>
                  <p className="text-sm text-gray-400 mt-1">{resource.description}</p>
                </div>
              </CardSection>
            </Card>
          ))}
        </div>
      </div>

      {/* Contact Support */}
      <Card variant="gradient" className="bg-gradient-to-r from-blue-900/20 to-purple-900/20">
        <CardSection>
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold mb-2">Still need help?</h2>
              <p className="text-gray-400">Our support team is here to assist you 24/7</p>
            </div>
            <Button
              variant="primary"
              onClick={handleContactSupport}
              leftIcon={<Mail size={16} />}
            >
              Contact Support
            </Button>
          </div>
        </CardSection>
      </Card>
    </div>
  );
};

export const Help = HelpPage;
export default HelpPage;
