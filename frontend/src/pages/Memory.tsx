import React, { useState, useEffect } from 'react';
import { 
  Brain, 
  Clock, 
  FileText, 
  Hash, 
  Search,
  Filter,
  BarChart3,
  Network,
  Layers,
  Sparkles,
  ChevronRight,
  Eye,
  Trash2,
  Download
} from 'lucide-react';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import Card, { CardSection, CardGrid } from '../components/ui/Card';
import Modal from '../components/ui/Modal';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import { useToast } from '../components/ui/Toast';
import Dropdown from '../components/ui/Dropdown';
import type { Memory } from '../types';

type MemoryViewType = 'episodic' | 'semantic' | 'procedural';

const MemoryPage: React.FC = () => {
  const [memories, setMemories] = useState<Memory[]>([]);
  const [selectedMemory, setSelectedMemory] = useState<Memory | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedType, setSelectedType] = useState<MemoryViewType | 'all'>('all');
  const [isLoading, setIsLoading] = useState(false);
  const [view, setView] = useState<'list' | 'graph'>('list');
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [memoryToDelete, setMemoryToDelete] = useState<string | null>(null);
  const toast = useToast();

  // Mock data for development
  useEffect(() => {
    setIsLoading(true);
    // Simulate loading delay
    setTimeout(() => {
      const mockMemories: Memory[] = [
        {
          id: '1',
          type: 'episodic',
          content: 'User discussed implementing a RAG system with ChromaDB',
          embedding: [],
          metadata: {
            timestamp: new Date().toISOString(),
            userId: 'user1',
            conversationId: 'conv1',
            tags: ['RAG', 'ChromaDB', 'implementation'],
            confidence: 0.95
          },
          userId: 'user1',
          accessCount: 5,
          lastAccessedAt: new Date().toISOString(),
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        },
        {
          id: '2',
          type: 'semantic',
          content: 'Technical specification for multimodal AI agent architecture',
          embedding: [],
          metadata: {
            timestamp: new Date().toISOString(),
            documentId: 'doc1',
            documentName: 'architecture_spec.pdf',
            pageNumber: 5,
            section: 'System Design'
          },
          userId: 'user1',
          accessCount: 3,
          lastAccessedAt: new Date().toISOString(),
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        },
        {
          id: '3',
          type: 'procedural',
          content: 'User prefers dark mode and compact UI layouts',
          embedding: [],
          metadata: {
            timestamp: new Date().toISOString(),
            userId: 'user1',
            category: 'UI Preferences'
          },
          userId: 'user1',
          accessCount: 10,
          lastAccessedAt: new Date().toISOString(),
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        },
        {
          id: '4',
          type: 'episodic',
          content: 'Agent successfully completed document ingestion task',
          embedding: [],
          metadata: {
            timestamp: new Date().toISOString(),
            taskId: 'task1',
            duration: 2500,
            status: 'completed'
          },
          userId: 'user1',
          accessCount: 2,
          lastAccessedAt: new Date().toISOString(),
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        }
      ];

      setMemories(mockMemories);
      setIsLoading(false);
    }, 1000);
  }, []);

  const filteredMemories = memories.filter(memory => {
    const matchesSearch = memory.content.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (memory.metadata?.tags && memory.metadata.tags.some((tag: string) => 
        tag.toLowerCase().includes(searchQuery.toLowerCase())
      ));
    const matchesType = selectedType === 'all' || memory.type === selectedType;
    return matchesSearch && matchesType;
  });

  const memoryTypeIcons: Record<MemoryViewType, React.ReactNode> = {
    episodic: <Clock className="w-4 h-4" />,
    semantic: <FileText className="w-4 h-4" />,
    procedural: <Brain className="w-4 h-4" />
  };

  const memoryTypeColors: Record<MemoryViewType, string> = {
    episodic: 'text-blue-500',
    semantic: 'text-green-500',
    procedural: 'text-purple-500'
  };

  const handleDeleteMemory = (id: string) => {
    setMemoryToDelete(id);
    setShowDeleteModal(true);
  };

  const confirmDelete = () => {
    if (memoryToDelete) {
      setMemories(memories.filter(m => m.id !== memoryToDelete));
      toast.success('Memory deleted successfully');
      setShowDeleteModal(false);
      setMemoryToDelete(null);
      if (selectedMemory?.id === memoryToDelete) {
        setSelectedMemory(null);
      }
    }
  };

  const handleViewDetails = (memory: Memory) => {
    setSelectedMemory(memory);
  };

  const handleExportMemories = async () => {
    setIsLoading(true);
    try {
      // Simulate export
      await new Promise(resolve => setTimeout(resolve, 1500));
      toast.success('Memories exported successfully');
    } catch (error) {
      toast.error('Failed to export memories');
    } finally {
      setIsLoading(false);
    }
  };

  const handleRefreshMemories = async () => {
    setIsLoading(true);
    try {
      // Simulate refresh
      await new Promise(resolve => setTimeout(resolve, 1000));
      toast.info('Memories refreshed');
    } catch (error) {
      toast.error('Failed to refresh memories');
    } finally {
      setIsLoading(false);
    }
  };

  const viewOptions = [
    { value: 'list', label: 'List View', icon: <Layers className="w-4 h-4" /> },
    { value: 'graph', label: 'Graph View', icon: <Network className="w-4 h-4" /> }
  ];

  const typeFilterOptions = [
    { value: 'all', label: 'All Types' },
    { value: 'episodic', label: 'Episodic', icon: <Clock className="w-4 h-4" /> },
    { value: 'semantic', label: 'Semantic', icon: <FileText className="w-4 h-4" /> },
    { value: 'procedural', label: 'Procedural', icon: <Brain className="w-4 h-4" /> }
  ];

  if (isLoading && memories.length === 0) {
    return (
      <div className="flex items-center justify-center h-screen">
        <LoadingSpinner size="lg" message="Loading memories..." />
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-gray-50 dark:bg-gray-900">
      {/* Left Sidebar - Memory List */}
      <div className="w-1/3 bg-white dark:bg-gray-800 border-r dark:border-gray-700">
        <Card variant="default" className="h-full rounded-none">
          <CardSection className="border-b dark:border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Memory Bank
              </h2>
              <div className="flex items-center space-x-2">
                <Dropdown
                  options={viewOptions}
                  value={view}
                  onChange={(value) => setView(value as 'list' | 'graph')}
                  placeholder="View"
                  size="sm"
                />
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleRefreshMemories}
                  leftIcon={<Sparkles />}
                  isLoading={isLoading}
                />
              </div>
            </div>

            {/* Search Bar */}
            <div className="mb-3">
              <Input
                type="text"
                placeholder="Search memories..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                leftIcon={<Search />}
                fullWidth
              />
            </div>

            {/* Type Filter */}
            <div className="flex space-x-2">
              <Dropdown
                options={typeFilterOptions}
                value={selectedType}
                onChange={(value) => setSelectedType(value as MemoryViewType | 'all')}
                placeholder="Filter by type"
                fullWidth
              />
            </div>
          </CardSection>

          {/* Memory List */}
          <div className="overflow-y-auto h-[calc(100vh-220px)]">
            {filteredMemories.length === 0 ? (
              <div className="p-8 text-center">
                <Brain className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500 dark:text-gray-400">
                  {searchQuery ? 'No memories found matching your search' : 'No memories available'}
                </p>
              </div>
            ) : (
              filteredMemories.map((memory) => (
                <Card
                  key={memory.id}
                  variant={selectedMemory?.id === memory.id ? 'gradient' : 'default'}
                  onClick={() => handleViewDetails(memory)}
                  hoverable
                  selected={selectedMemory?.id === memory.id}
                  className="rounded-none border-b dark:border-gray-700 cursor-pointer"
                >
                  <div className="flex items-start space-x-3">
                    <div className={`mt-1 ${memoryTypeColors[memory.type]}`}>
                      {memoryTypeIcons[memory.type]}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-gray-900 dark:text-white line-clamp-2">
                        {memory.content}
                      </p>
                      <div className="mt-2 flex items-center space-x-2">
                        <span className="text-xs text-gray-500 dark:text-gray-400">
                          {new Date(memory.createdAt).toLocaleDateString()}
                        </span>
                        {memory.metadata?.tags && (
                          <div className="flex space-x-1">
                            {memory.metadata.tags.slice(0, 2).map((tag: string, idx: number) => (
                              <span
                                key={idx}
                                className="text-xs px-2 py-0.5 bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 rounded"
                              >
                                {tag}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </Card>
              ))
            )}
          </div>
        </Card>
      </div>

      {/* Right Panel - Details/Visualization */}
      <div className="flex-1 bg-gray-50 dark:bg-gray-900">
        {selectedMemory ? (
          <div className="h-full p-6">
            <Card variant="elevated" className="h-full">
              <CardSection className="border-b dark:border-gray-700">
                <div className="flex items-center justify-between">
                  <h3 className="text-xl font-semibold text-gray-900 dark:text-white">
                    Memory Details
                  </h3>
                  <div className="flex space-x-2">
                    <Button
                      variant="danger"
                      size="sm"
                      onClick={() => handleDeleteMemory(selectedMemory.id)}
                      leftIcon={<Trash2 />}
                    >
                      Delete
                    </Button>
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={handleExportMemories}
                      leftIcon={<Download />}
                      isLoading={isLoading}
                    >
                      Export
                    </Button>
                  </div>
                </div>
              </CardSection>

              {/* Memory Content */}
              <CardSection className="space-y-4">
                <div>
                  <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                    Type
                  </label>
                  <p className={`mt-1 capitalize flex items-center space-x-2 ${memoryTypeColors[selectedMemory.type]}`}>
                    {memoryTypeIcons[selectedMemory.type]}
                    <span>{selectedMemory.type.replace('_', ' ')}</span>
                  </p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                    Content
                  </label>
                  <Card variant="bordered" className="mt-2">
                    <p className="text-gray-900 dark:text-white">
                      {selectedMemory.content}
                    </p>
                  </Card>
                </div>

                {selectedMemory.metadata && (
                  <div>
                    <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                      Metadata
                    </label>
                    <Card variant="bordered" className="mt-2">
                      <pre className="text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap">
                        {JSON.stringify(selectedMemory.metadata, null, 2)}
                      </pre>
                    </Card>
                  </div>
                )}

                <CardGrid columns={2}>
                  <div>
                    <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                      Created
                    </label>
                    <p className="mt-1 text-gray-900 dark:text-white">
                      {new Date(selectedMemory.createdAt).toLocaleString()}
                    </p>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-gray-500 dark:text-gray-400">
                      Access Count
                    </label>
                    <p className="mt-1 text-gray-900 dark:text-white">
                      {selectedMemory.accessCount} times
                    </p>
                  </div>
                </CardGrid>

                {/* Embedding Visualization */}
                {view === 'graph' && (
                  <div className="mt-6">
                    <label className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-2 block">
                      Embedding Visualization
                    </label>
                    <Card variant="bordered" className="h-64 flex items-center justify-center">
                      <p className="text-gray-500 dark:text-gray-400 text-sm">
                        Graph visualization would appear here
                      </p>
                    </Card>
                  </div>
                )}
              </CardSection>
            </Card>
          </div>
        ) : (
          <div className="h-full flex items-center justify-center">
            <Card variant="elevated" className="text-center p-8">
              <Brain className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500 dark:text-gray-400 mb-4">
                Select a memory to view details
              </p>
              <Button
                variant="primary"
                size="sm"
                onClick={handleExportMemories}
                leftIcon={<Download />}
                isLoading={isLoading}
              >
                Export All Memories
              </Button>
            </Card>
          </div>
        )}
      </div>

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={showDeleteModal}
        onClose={() => setShowDeleteModal(false)}
        title="Delete Memory"
        size="sm"
        footer={
          <>
            <Button
              variant="ghost"
              onClick={() => setShowDeleteModal(false)}
            >
              Cancel
            </Button>
            <Button
              variant="danger"
              onClick={confirmDelete}
              leftIcon={<Trash2 />}
            >
              Delete Memory
            </Button>
          </>
        }
      >
        <p className="text-gray-600 dark:text-gray-300">
          Are you sure you want to delete this memory? This action cannot be undone.
        </p>
      </Modal>
    </div>
  );
};

export default MemoryPage;
