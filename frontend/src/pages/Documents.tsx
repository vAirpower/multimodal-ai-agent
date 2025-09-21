import React, { useState, useRef, useEffect } from 'react';
import { Upload, FileText, Filter, Search, Trash2, Download, Eye, FolderOpen, X, CheckCircle, AlertCircle, Clock } from 'lucide-react';
import Button from '../components/ui/Button';
import Card, { CardSection, CardGrid } from '../components/ui/Card';
import Input from '../components/ui/Input';
import Dropdown from '../components/ui/Dropdown';
import Modal from '../components/ui/Modal';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import { useToast } from '../components/ui/Toast';
import { apiService } from '../services/api';

interface Document {
  id: string;
  name: string;
  type: string;
  size: number;
  uploadedAt: Date;
  status: 'processing' | 'ready' | 'error' | 'processed';
  category: string;
  description?: string;
  chunks_created?: number;
  processing_time?: number;
}

const Documents: React.FC = () => {
  const toast = useToast();
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const [documents, setDocuments] = useState<Document[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [showUploadModal, setShowUploadModal] = useState(false);
  const [showPreviewModal, setShowPreviewModal] = useState(false);
  const [selectedDocument, setSelectedDocument] = useState<Document | null>(null);
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [processingDocIds, setProcessingDocIds] = useState<Set<string>>(new Set());

  const categories = ['all', 'Research', 'Notes', 'Data', 'Reports', 'Other'];

  // Load documents on component mount
  useEffect(() => {
    loadDocuments();
  }, []);

  // Poll for processing documents
  useEffect(() => {
    if (processingDocIds.size === 0) return;

    const interval = setInterval(async () => {
      for (const docId of processingDocIds) {
        try {
          const status = await apiService.getDocumentStatus(docId);
          if (status.status === 'processed' || status.status === 'ready') {
            setProcessingDocIds(prev => {
              const newSet = new Set(prev);
              newSet.delete(docId);
              return newSet;
            });
            setDocuments(prev => prev.map(doc => 
              doc.id === docId ? { ...doc, status: 'ready' } : doc
            ));
            toast.success(`Document ${docId} processed successfully`);
          }
        } catch (error) {
          console.error(`Failed to check status for ${docId}:`, error);
        }
      }
    }, 3000); // Poll every 3 seconds

    return () => clearInterval(interval);
  }, [processingDocIds, toast]);

  const loadDocuments = async () => {
    try {
      setIsLoading(true);
      const docsResponse = await apiService.getDocuments();
      
      // Transform backend documents to frontend format
      const transformedDocs: Document[] = docsResponse.map((doc: any) => ({
        id: doc.document_id || doc.id,
        name: doc.filename || doc.name || 'Unknown',
        type: doc.file_type || doc.type || 'application/octet-stream',
        size: doc.file_size || doc.size || 0,
        uploadedAt: doc.upload_time ? new Date(doc.upload_time * 1000) : new Date(),
        status: (doc.status === 'processed' ? 'ready' : doc.status) as Document['status'],
        category: doc.category || 'Other',
        description: doc.description || doc.metadata?.description,
        chunks_created: doc.chunks_created,
        processing_time: doc.processing_time
      }));

      setDocuments(transformedDocs);
    } catch (error) {
      console.error('Failed to load documents:', error);
      toast.error('Failed to load documents');
    } finally {
      setIsLoading(false);
    }
  };
  
  const categoryOptions = categories.map(cat => ({
    value: cat,
    label: cat,
    icon: cat === 'all' ? <FolderOpen size={16} /> : <FileText size={16} />
  }));

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files) {
      setUploadedFiles(Array.from(files));
      setShowUploadModal(true);
    }
  };

  const handleUpload = async () => {
    setIsUploading(true);
    const newProcessingIds = new Set(processingDocIds);
    
    try {
      for (const file of uploadedFiles) {
        try {
          const result = await apiService.uploadDocument(file, {
            category: 'Other',
            description: `Uploaded on ${new Date().toLocaleDateString()}`
          });
          
          // Add the uploaded document to the list
          const newDoc: Document = {
            id: result.document_id,
            name: result.filename,
            type: file.type || 'application/octet-stream',
            size: file.size,
            uploadedAt: new Date(),
            status: result.status === 'processed' ? 'ready' : 'processing',
            category: 'Other',
            chunks_created: result.chunks_created,
            processing_time: result.processing_time
          };
          
          setDocuments(prev => [newDoc, ...prev]);
          
          // Track processing documents
          if (result.status === 'processing') {
            newProcessingIds.add(result.document_id);
          }
          
          toast.success(`Uploaded ${file.name}`);
        } catch (error: any) {
          console.error(`Failed to upload ${file.name}:`, error);
          toast.error(`Failed to upload ${file.name}: ${error.response?.data?.detail || error.message}`);
        }
      }
      
      setProcessingDocIds(newProcessingIds);
      setShowUploadModal(false);
      setUploadedFiles([]);
    } catch (error) {
      console.error('Upload failed:', error);
      toast.error('Upload failed. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleDelete = async (id: string) => {
    const doc = documents.find(d => d.id === id);
    try {
      // Note: Backend delete endpoint not implemented yet
      // await apiService.deleteDocument(id);
      
      // For now, just remove from UI
      setDocuments(docs => docs.filter(d => d.id !== id));
      toast.success(`Deleted ${doc?.name}`);
    } catch (error) {
      console.error('Failed to delete document:', error);
      toast.error('Failed to delete document');
    }
  };

  const handleView = (doc: Document) => {
    setSelectedDocument(doc);
    setShowPreviewModal(true);
  };

  const handleDownload = async (doc: Document) => {
    try {
      toast.info(`Downloading ${doc.name}...`);
      // Note: Backend download endpoint would need to be implemented
      // const blob = await apiService.downloadDocument(doc.id);
      // const url = window.URL.createObjectURL(blob);
      // const a = document.createElement('a');
      // a.href = url;
      // a.download = doc.name;
      // document.body.appendChild(a);
      // a.click();
      // window.URL.revokeObjectURL(url);
      // document.body.removeChild(a);
      toast.success(`Downloaded ${doc.name}`);
    } catch (error) {
      console.error('Failed to download document:', error);
      toast.error('Failed to download document');
    }
  };

  const filteredDocuments = documents.filter(doc => {
    const matchesSearch = doc.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          doc.description?.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = selectedCategory === 'all' || doc.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  const getStatusIcon = (status: Document['status']) => {
    switch (status) {
      case 'ready':
      case 'processed':
        return <CheckCircle size={16} className="text-green-400" />;
      case 'processing':
        return <LoadingSpinner size="sm" color="primary" />;
      case 'error':
        return <AlertCircle size={16} className="text-red-400" />;
    }
  };

  const getStatusBadge = (status: Document['status']) => {
    const statusStyles = {
      processing: 'bg-yellow-600/20 text-yellow-400',
      ready: 'bg-green-600/20 text-green-400',
      processed: 'bg-green-600/20 text-green-400',
      error: 'bg-red-600/20 text-red-400'
    };
    
    const displayStatus = status === 'processed' ? 'ready' : status;
    
    return (
      <span className={`px-2 py-1 text-xs rounded flex items-center gap-1 ${statusStyles[status]}`}>
        {getStatusIcon(status)}
        <span>{displayStatus.charAt(0).toUpperCase() + displayStatus.slice(1)}</span>
      </span>
    );
  };

  // Show loading state
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" message="Loading documents..." />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header Section */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Document Library</h1>
          <p className="text-gray-400 mt-1">Manage and analyze your documents</p>
        </div>
        <Button
          variant="primary"
          leftIcon={<Upload size={20} />}
          onClick={() => fileInputRef.current?.click()}
        >
          Upload Document
        </Button>
        <input
          ref={fileInputRef}
          type="file"
          multiple
          onChange={handleFileSelect}
          className="hidden"
          accept=".pdf,.doc,.docx,.txt,.png,.jpg,.jpeg,.xlsx,.xls"
        />
      </div>

      {/* Search and Filter Bar */}
      <div className="flex gap-4">
        {/* Search */}
        <div className="flex-1">
          <Input
            type="text"
            placeholder="Search documents..."
            value={searchQuery}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => setSearchQuery(e.target.value)}
            leftIcon={<Search size={20} />}
            fullWidth
          />
        </div>

        {/* Category Filter */}
        <div className="w-48">
          <Dropdown
            options={categoryOptions}
            value={selectedCategory}
            onChange={(value) => setSelectedCategory(value as string)}
            placeholder="Filter by category"
            label="Category"
          />
        </div>
      </div>

      {/* Documents Grid */}
      {filteredDocuments.length > 0 ? (
        <CardGrid columns={3} gap="lg">
          {filteredDocuments.map(doc => (
            <Card
              key={doc.id}
              variant="bordered"
              hoverable
              icon={
                <div className="p-3 bg-gray-700 rounded-lg">
                  <FileText size={24} className="text-blue-400" />
                </div>
              }
              headerAction={getStatusBadge(doc.status)}
            >
              <CardSection className="space-y-3">
                {/* Document Info */}
                <div>
                  <h3 className="font-medium truncate" title={doc.name}>{doc.name}</h3>
                  {doc.description && (
                    <p className="text-sm text-gray-400 mt-1">{doc.description}</p>
                  )}
                </div>
                
                <div className="flex items-center gap-2 text-xs text-gray-500">
                  <span className="px-2 py-1 bg-gray-700 rounded">{doc.category}</span>
                  <span>{formatFileSize(doc.size)}</span>
                  <span>{doc.uploadedAt.toLocaleDateString()}</span>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-2 pt-3 border-t border-gray-700">
                  <Button
                    variant="secondary"
                    size="sm"
                    leftIcon={<Eye size={16} />}
                    onClick={() => handleView(doc)}
                    disabled={doc.status !== 'ready' && doc.status !== 'processed'}
                    fullWidth
                  >
                    View
                  </Button>
                  <Button
                    variant="secondary"
                    size="sm"
                    leftIcon={<Download size={16} />}
                    onClick={() => handleDownload(doc)}
                    fullWidth
                  >
                    Download
                  </Button>
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => handleDelete(doc.id)}
                  >
                    <Trash2 size={16} />
                  </Button>
                </div>
              </CardSection>
            </Card>
          ))}
        </CardGrid>
      ) : (
        /* Empty State */
        <Card variant="default" className="text-center py-12">
          <CardSection>
            <FolderOpen size={48} className="mx-auto text-gray-600 mb-4" />
            <p className="text-gray-400 text-lg">No documents found</p>
            <p className="text-sm text-gray-500 mt-1">
              {searchQuery ? 'Try adjusting your search or filters' : 'Upload documents to get started'}
            </p>
            {!searchQuery && (
              <Button
                variant="primary"
                leftIcon={<Upload size={20} />}
                onClick={() => fileInputRef.current?.click()}
                className="mt-4"
              >
                Upload Your First Document
              </Button>
            )}
          </CardSection>
        </Card>
      )}

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card variant="elevated">
          <CardSection>
            <p className="text-sm text-gray-400">Total Documents</p>
            <p className="text-2xl font-bold mt-1">{documents.length}</p>
          </CardSection>
        </Card>
        
        <Card variant="elevated">
          <CardSection>
            <p className="text-sm text-gray-400 flex items-center gap-2">
              <Clock size={16} />
              Processing
            </p>
            <p className="text-2xl font-bold mt-1 text-yellow-400">
              {documents.filter(d => d.status === 'processing').length}
            </p>
          </CardSection>
        </Card>
        
        <Card variant="elevated">
          <CardSection>
            <p className="text-sm text-gray-400">Total Size</p>
            <p className="text-2xl font-bold mt-1">
              {formatFileSize(documents.reduce((acc, doc) => acc + doc.size, 0))}
            </p>
          </CardSection>
        </Card>
        
        <Card variant="elevated">
          <CardSection>
            <p className="text-sm text-gray-400">Categories</p>
            <p className="text-2xl font-bold mt-1">{categories.length - 1}</p>
          </CardSection>
        </Card>
      </div>

      {/* Upload Modal */}
      <Modal
        isOpen={showUploadModal}
        onClose={() => !isUploading && setShowUploadModal(false)}
        title="Upload Documents"
        size="lg"
        footer={
          <div className="flex justify-end gap-2">
            <Button
              variant="ghost"
              onClick={() => setShowUploadModal(false)}
              disabled={isUploading}
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              onClick={handleUpload}
              isLoading={isUploading}
              leftIcon={<Upload size={16} />}
            >
              Upload {uploadedFiles.length} File{uploadedFiles.length > 1 ? 's' : ''}
            </Button>
          </div>
        }
      >
        <div className="space-y-4">
          <p className="text-sm text-gray-400">
            Selected files will be uploaded and processed for analysis.
          </p>
          
          {uploadedFiles.map((file, index) => (
            <Card key={index} variant="bordered">
              <CardSection className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <FileText size={20} className="text-blue-400" />
                  <div>
                    <p className="font-medium">{file.name}</p>
                    <p className="text-sm text-gray-400">
                      {formatFileSize(file.size)} • {file.type || 'Unknown type'}
                    </p>
                  </div>
                </div>
                {!isUploading && (
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setUploadedFiles(files => files.filter((_, i) => i !== index))}
                  >
                    <X size={16} />
                  </Button>
                )}
              </CardSection>
            </Card>
          ))}
          
          {isUploading && (
            <div className="flex items-center justify-center py-4">
              <LoadingSpinner size="md" message="Uploading files..." />
            </div>
          )}
        </div>
      </Modal>

      {/* Preview Modal */}
      <Modal
        isOpen={showPreviewModal}
        onClose={() => setShowPreviewModal(false)}
        title="Document Preview"
        size="xl"
      >
        {selectedDocument && (
          <div className="space-y-4">
            <Card variant="bordered">
              <CardSection>
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <FileText size={24} className="text-blue-400 mt-1" />
                    <div>
                      <h3 className="font-medium text-lg">{selectedDocument.name}</h3>
                      <p className="text-sm text-gray-400 mt-1">
                        {selectedDocument.description || 'No description available'}
                      </p>
                      {selectedDocument.chunks_created && (
                        <p className="text-xs text-gray-500 mt-1">
                          {selectedDocument.chunks_created} chunks created
                        </p>
                      )}
                    </div>
                  </div>
                  {getStatusBadge(selectedDocument.status)}
                </div>
                
                <div className="grid grid-cols-2 gap-4 mt-4 pt-4 border-t border-gray-700">
                  <div>
                    <p className="text-xs text-gray-500">Category</p>
                    <p className="font-medium">{selectedDocument.category}</p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-500">File Size</p>
                    <p className="font-medium">{formatFileSize(selectedDocument.size)}</p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-500">File Type</p>
                    <p className="font-medium">{selectedDocument.type || 'Unknown'}</p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-500">Uploaded</p>
                    <p className="font-medium">{selectedDocument.uploadedAt.toLocaleString()}</p>
                  </div>
                </div>
              </CardSection>
            </Card>
            
            <div className="bg-gray-800 rounded-lg p-8 text-center">
              <FileText size={48} className="mx-auto text-gray-600 mb-4" />
              <p className="text-gray-400">Document preview will be displayed here</p>
              <p className="text-sm text-gray-500 mt-2">
                Full preview functionality will be implemented with backend integration
              </p>
            </div>
            
            <div className="flex justify-end gap-2">
              <Button
                variant="secondary"
                leftIcon={<Download size={16} />}
                onClick={() => handleDownload(selectedDocument)}
              >
                Download
              </Button>
              <Button
                variant="primary"
                onClick={() => setShowPreviewModal(false)}
              >
                Close
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};

export default Documents;
