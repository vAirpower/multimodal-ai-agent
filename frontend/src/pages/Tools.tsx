import React, { useState, useEffect } from 'react';
import { 
  Wrench, 
  Plus, 
  Search,
  Code,
  Globe,
  Calculator,
  Database,
  Terminal,
  FileSearch,
  Settings2,
  PlayCircle,
  CheckCircle,
  AlertCircle,
  Clock,
  Edit,
  Trash2,
  Copy,
  ExternalLink
} from 'lucide-react';
import { Tool, ToolParameter } from '../types';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import Card, { CardSection } from '../components/ui/Card';
import { useToast } from '../components/ui/Toast';
import LoadingSpinner from '../components/ui/LoadingSpinner';

const Tools: React.FC = () => {
  const [tools, setTools] = useState<Tool[]>([]);
  const [selectedTool, setSelectedTool] = useState<Tool | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [isExecuting, setIsExecuting] = useState(false);
  const [executionResult, setExecutionResult] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const toast = useToast();

  // Mock data for development
  useEffect(() => {
    const mockTools: Tool[] = [
      {
        id: '1',
        name: 'Web Search',
        description: 'Search the web for information using multiple search engines',
        category: 'search',
        status: 'active',
        enabled: true,
        icon: 'globe',
        parameters: [
          {
            name: 'query',
            type: 'string',
            required: true,
            description: 'Search query string'
          },
          {
            name: 'limit',
            type: 'number',
            required: false,
            default: 10,
            description: 'Maximum number of results'
          }
        ],
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      },
      {
        id: '2',
        name: 'Calculator',
        description: 'Perform mathematical calculations and evaluations',
        category: 'utility',
        status: 'active',
        enabled: true,
        icon: 'calculator',
        parameters: [
          {
            name: 'expression',
            type: 'string',
            required: true,
            description: 'Mathematical expression to evaluate'
          }
        ],
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      },
      {
        id: '3',
        name: 'Database Query',
        description: 'Query vector database for relevant documents',
        category: 'data',
        status: 'active',
        enabled: true,
        icon: 'database',
        parameters: [
          {
            name: 'query',
            type: 'string',
            required: true,
            description: 'Query text'
          },
          {
            name: 'collection',
            type: 'string',
            required: false,
            default: 'default',
            description: 'Collection name'
          },
          {
            name: 'top_k',
            type: 'number',
            required: false,
            default: 5,
            description: 'Number of results'
          }
        ],
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      },
      {
        id: '4',
        name: 'Code Executor',
        description: 'Execute Python code in a sandboxed environment',
        category: 'code',
        status: 'inactive',
        enabled: false,
        icon: 'terminal',
        parameters: [
          {
            name: 'code',
            type: 'string',
            required: true,
            description: 'Python code to execute'
          },
          {
            name: 'timeout',
            type: 'number',
            required: false,
            default: 30,
            description: 'Execution timeout in seconds'
          }
        ],
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      },
      {
        id: '5',
        name: 'File Search',
        description: 'Search through uploaded documents and files',
        category: 'search',
        status: 'active',
        enabled: true,
        icon: 'file-search',
        parameters: [
          {
            name: 'query',
            type: 'string',
            required: true,
            description: 'Search query'
          },
          {
            name: 'file_types',
            type: 'array',
            required: false,
            default: ['pdf', 'txt', 'docx'],
            description: 'File types to search'
          }
        ],
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      }
    ];

    // Simulate loading
    setTimeout(() => {
      setTools(mockTools);
      setIsLoading(false);
    }, 1000);
  }, []);

  const filteredTools = tools.filter(tool =>
    tool.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    tool.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
    tool.category.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const categoryIcons: Record<string, React.ReactNode> = {
    search: <Globe className="w-5 h-5" />,
    utility: <Calculator className="w-5 h-5" />,
    data: <Database className="w-5 h-5" />,
    code: <Terminal className="w-5 h-5" />,
  };

  const handleExecuteTool = async (tool: Tool) => {
    setIsExecuting(true);
    toast.info('Executing tool...');
    
    // Simulate tool execution
    setTimeout(() => {
      setExecutionResult({
        status: 'success',
        result: `Tool "${tool.name}" executed successfully with mock result`,
        timestamp: new Date().toISOString()
      });
      setIsExecuting(false);
      toast.success('Tool executed successfully!');
    }, 2000);
  };

  const handleDeleteTool = (id: string) => {
    toast.success('Tool deleted');
    setTools(tools.filter(t => t.id !== id));
    if (selectedTool?.id === id) {
      setSelectedTool(null);
    }
  };

  const handleDuplicateTool = (tool: Tool) => {
    const newTool = {
      ...tool,
      id: `${Date.now()}`,
      name: `${tool.name} (Copy)`,
      createdAt: new Date().toISOString()
    };
    setTools([...tools, newTool]);
    toast.success('Tool duplicated!');
  };

  if (isLoading) {
    return (
      <div className="h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="h-screen bg-gray-50 dark:bg-gray-900">
      <div className="h-full flex">
        {/* Left Sidebar - Tools List */}
        <div className="w-80 bg-white dark:bg-gray-800 border-r dark:border-gray-700 flex flex-col">
          <div className="p-4 border-b dark:border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Available Tools
              </h2>
              <Button
                variant="primary"
                size="sm"
                leftIcon={<Plus className="w-4 h-4" />}
                onClick={() => toast.info('Add tool feature coming soon!')}
              />
            </div>

            {/* Search */}
            <Input
              type="text"
              placeholder="Search tools..."
              value={searchQuery}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setSearchQuery(e.target.value)}
              leftIcon={<Search className="w-4 h-4" />}
              fullWidth
            />
          </div>

          {/* Tools List */}
          <div className="flex-1 overflow-y-auto">
            {filteredTools.map((tool) => (
              <Card
                key={tool.id}
                variant="default"
                hoverable
                selected={selectedTool?.id === tool.id}
                onClick={() => setSelectedTool(tool)}
                className="rounded-none border-0 border-b dark:border-gray-700"
              >
                <div className="flex items-start space-x-3">
                  <div className="text-gray-600 dark:text-gray-400 mt-1">
                    {categoryIcons[tool.category]}
                  </div>
                  <div className="flex-1">
                    <h3 className="font-medium text-gray-900 dark:text-white">
                      {tool.name}
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400 line-clamp-2 mt-1">
                      {tool.description}
                    </p>
                    <div className="flex items-center space-x-2 mt-2">
                      <span className={`text-xs px-2 py-0.5 rounded-full ${
                        tool.status === 'active' 
                          ? 'bg-green-100 text-green-700 dark:bg-green-900/20 dark:text-green-400'
                          : 'bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-400'
                      }`}>
                        {tool.status}
                      </span>
                      <span className="text-xs text-gray-500 dark:text-gray-400">
                        {tool.category}
                      </span>
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </div>

        {/* Main Content - Tool Details */}
        <div className="flex-1 flex flex-col">
          {selectedTool ? (
            <>
              {/* Tool Header */}
              <div className="bg-white dark:bg-gray-800 border-b dark:border-gray-700 p-6">
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-4">
                    <div className="p-3 bg-gray-100 dark:bg-gray-700 rounded-lg">
                      {categoryIcons[selectedTool.category]}
                    </div>
                    <div>
                      <h1 className="text-2xl font-semibold text-gray-900 dark:text-white">
                        {selectedTool.name}
                      </h1>
                      <p className="text-gray-600 dark:text-gray-400 mt-1">
                        {selectedTool.description}
                      </p>
                      <div className="flex items-center space-x-4 mt-3">
                        <span className={`text-sm px-3 py-1 rounded-full ${
                          selectedTool.status === 'active' 
                            ? 'bg-green-100 text-green-700 dark:bg-green-900/20 dark:text-green-400'
                            : 'bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-400'
                        }`}>
                          {selectedTool.status === 'active' ? 'Active' : 'Inactive'}
                        </span>
                        <span className="text-sm text-gray-500 dark:text-gray-400">
                          Category: {selectedTool.category}
                        </span>
                      </div>
                    </div>
                  </div>

                  <div className="flex space-x-2">
                    <Button
                      variant="primary"
                      size="md"
                      leftIcon={<PlayCircle className="w-4 h-4" />}
                      onClick={() => handleExecuteTool(selectedTool)}
                      disabled={isExecuting || selectedTool.status !== 'active'}
                      isLoading={isExecuting}
                    >
                      Execute
                    </Button>
                    <Button
                      variant="ghost"
                      size="md"
                      leftIcon={<Copy className="w-5 h-5" />}
                      onClick={() => handleDuplicateTool(selectedTool)}
                    />
                    <Button
                      variant="ghost"
                      size="md"
                      leftIcon={<Edit className="w-5 h-5" />}
                      onClick={() => toast.info('Edit feature coming soon!')}
                    />
                    <Button
                      variant="danger"
                      size="md"
                      leftIcon={<Trash2 className="w-5 h-5" />}
                      onClick={() => handleDeleteTool(selectedTool.id)}
                    />
                  </div>
                </div>
              </div>

              {/* Tool Content */}
              <div className="flex-1 overflow-y-auto p-6">
                <div className="max-w-4xl">
                  {/* Parameters */}
                  <Card variant="default" className="mb-8">
                    <CardSection title="Parameters">
                      <div className="space-y-4">
                        {selectedTool.parameters.map((param, index) => (
                          <Card
                            key={index}
                            variant="bordered"
                            className="bg-gray-50 dark:bg-gray-700"
                          >
                            <div className="flex items-center justify-between mb-2">
                              <h3 className="font-medium text-gray-900 dark:text-white">
                                {param.name}
                              </h3>
                              <div className="flex items-center space-x-2">
                                <span className="text-sm px-2 py-0.5 bg-blue-100 text-blue-700 dark:bg-blue-900/20 dark:text-blue-400 rounded">
                                  {param.type}
                                </span>
                                {param.required && (
                                  <span className="text-sm px-2 py-0.5 bg-red-100 text-red-700 dark:bg-red-900/20 dark:text-red-400 rounded">
                                    Required
                                  </span>
                                )}
                              </div>
                            </div>
                            <p className="text-sm text-gray-600 dark:text-gray-400">
                              {param.description}
                            </p>
                            {param.default !== undefined && (
                              <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
                                Default: {JSON.stringify(param.default)}
                              </p>
                            )}
                          </Card>
                        ))}
                      </div>
                    </CardSection>
                  </Card>

                  {/* Execution Result */}
                  {executionResult && (
                    <Card variant="default" className="mb-8">
                      <CardSection title="Execution Result">
                        <div className="p-4 bg-gray-900 rounded-lg">
                          <pre className="text-sm text-green-400 font-mono">
                            {JSON.stringify(executionResult, null, 2)}
                          </pre>
                        </div>
                      </CardSection>
                    </Card>
                  )}

                  {/* Tool Info */}
                  <Card variant="default">
                    <CardSection title="Information">
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                            Created
                          </label>
                          <p className="mt-1 text-gray-900 dark:text-white">
                            {new Date(selectedTool.createdAt).toLocaleString()}
                          </p>
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                            Last Updated
                          </label>
                          <p className="mt-1 text-gray-900 dark:text-white">
                            {new Date(selectedTool.updatedAt).toLocaleString()}
                          </p>
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                            Tool ID
                          </label>
                          <p className="mt-1 text-gray-900 dark:text-white font-mono text-sm">
                            {selectedTool.id}
                          </p>
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                            Version
                          </label>
                          <p className="mt-1 text-gray-900 dark:text-white">
                            1.0.0
                          </p>
                        </div>
                      </div>
                    </CardSection>
                  </Card>
                </div>
              </div>
            </>
          ) : (
            <div className="flex-1 flex items-center justify-center">
              <div className="text-center">
                <Wrench className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500 dark:text-gray-400">
                  Select a tool to view details
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Tools;
