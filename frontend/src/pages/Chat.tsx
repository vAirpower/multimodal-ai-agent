import React, { useState, useRef, useEffect } from 'react';
import { Send, Paperclip, Mic, StopCircle, Bot, User, Copy, ThumbsUp, ThumbsDown, X, Eye } from 'lucide-react';
import { useWebSocket } from '../contexts/WebSocketContext';
import { useToast } from '../components/ui/Toast';
import Button from '../components/ui/Button';
import Card, { CardSection } from '../components/ui/Card';
import { Textarea } from '../components/ui/Input';
import LoadingSpinner from '../components/ui/LoadingSpinner';
import Modal from '../components/ui/Modal';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  isStreaming?: boolean;
  attachments?: Array<{
    name: string;
    type: string;
    size: number;
  }>;
}

const Chat: React.FC = () => {
  const { sendMessage, connectionStatus, subscribeToEvent } = useWebSocket();
  const isConnected = connectionStatus === 'connected';
  const toast = useToast();
  
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: 'Hello! I\'m your multimodal AI assistant. I can help you with documents, analysis, web searches, and more. How can I assist you today?',
      timestamp: new Date(),
    }
  ]);
  const [input, setInput] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [showFilePreview, setShowFilePreview] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Subscribe to WebSocket events
  useEffect(() => {
    // Handle agent responses
    const unsubscribeAgentResponse = subscribeToEvent('agent_response', (data: any) => {
      console.log('Received agent response:', data);
      const assistantMessage: Message = {
        id: Date.now().toString(),
        role: 'assistant',
        content: data.content || 'I received your message but couldn\'t generate a proper response.',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, assistantMessage]);
      setIsLoading(false);
    });

    // Handle errors
    const unsubscribeError = subscribeToEvent('error', (data: any) => {
      console.error('WebSocket error:', data);
      toast.error(data.error || 'An error occurred');
      setIsLoading(false);
    });

    return () => {
      unsubscribeAgentResponse();
      unsubscribeError();
    };
  }, [subscribeToEvent, toast]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSend = async () => {
    if (!input.trim() || !isConnected) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date(),
      attachments: selectedFile ? [{
        name: selectedFile.name,
        type: selectedFile.type,
        size: selectedFile.size
      }] : undefined
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    setSelectedFile(null);

    try {
      // Send message via WebSocket
      sendMessage('chat', {
        content: input,
        conversation_id: 'current',
        attachments: userMessage.attachments
      });

      console.log('Sent chat message:', input);
    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Failed to send message');
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleFileUpload = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      setSelectedFile(files[0]);
      setShowFilePreview(true);
    }
  };

  const toggleRecording = () => {
    setIsRecording(!isRecording);
    if (!isRecording) {
      toast.info('Recording started...');
    } else {
      toast.success('Recording stopped');
    }
  };

  const copyMessage = (content: string) => {
    navigator.clipboard.writeText(content);
    toast.success('Message copied to clipboard');
  };

  const handleThumbsUp = (messageId: string) => {
    toast.success('Feedback recorded: Helpful');
  };

  const handleThumbsDown = (messageId: string) => {
    toast.warning('Feedback recorded: Not helpful');
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  return (
    <div className="flex flex-col h-full">
      {/* Connection Status */}
      {!isConnected && (
        <div className="bg-yellow-600/10 border border-yellow-600/20 px-4 py-2 text-sm text-yellow-400">
          WebSocket disconnected. Messages may not be sent.
        </div>
      )}

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div className={`flex max-w-3xl ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'} gap-3`}>
              {/* Avatar */}
              <div className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 ${
                message.role === 'user' ? 'bg-blue-600' : 'bg-gray-700'
              }`}>
                {message.role === 'user' ? <User size={18} /> : <Bot size={18} />}
              </div>

              {/* Message Content */}
              <Card 
                variant={message.role === 'user' ? 'gradient' : 'default'}
                className={`${message.role === 'user' ? 'bg-gradient-to-r from-blue-600 to-blue-700' : ''}`}
              >
                <CardSection className="p-4">
                  <p className={`whitespace-pre-wrap ${message.role === 'user' ? 'text-white' : ''}`}>
                    {message.content}
                  </p>
                  
                  {/* Attachments */}
                  {message.attachments && message.attachments.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-gray-600">
                      {message.attachments.map((file, index) => (
                        <div key={index} className="text-xs opacity-80 flex items-center gap-2">
                          <Paperclip size={12} />
                          <span>{file.name} ({formatFileSize(file.size)})</span>
                        </div>
                      ))}
                    </div>
                  )}
                </CardSection>

                {/* Message Actions */}
                {message.role === 'assistant' && (
                  <div className="flex items-center gap-1 px-4 pb-3">
                    <Button
                      variant="ghost"
                      size="xs"
                      onClick={() => copyMessage(message.content)}
                      leftIcon={<Copy size={14} />}
                    >
                      Copy
                    </Button>
                    <Button
                      variant="ghost"
                      size="xs"
                      onClick={() => handleThumbsUp(message.id)}
                      leftIcon={<ThumbsUp size={14} />}
                    />
                    <Button
                      variant="ghost"
                      size="xs"
                      onClick={() => handleThumbsDown(message.id)}
                      leftIcon={<ThumbsDown size={14} />}
                    />
                  </div>
                )}

                {/* Timestamp */}
                <div className={`text-xs px-4 pb-2 ${message.role === 'user' ? 'text-blue-200' : 'text-gray-500'}`}>
                  {message.timestamp.toLocaleTimeString()}
                </div>
              </Card>
            </div>
          </div>
        ))}

        {/* Loading Indicator */}
        {isLoading && (
          <div className="flex justify-start">
            <div className="flex gap-3 max-w-3xl">
              <div className="w-8 h-8 rounded-lg bg-gray-700 flex items-center justify-center">
                <Bot size={18} />
              </div>
              <Card variant="default">
                <CardSection className="p-4">
                  <LoadingSpinner size="sm" color="primary" />
                </CardSection>
              </Card>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-800 p-4">
        <div className="max-w-4xl mx-auto">
          {/* Selected File Preview */}
          {selectedFile && (
            <div className="mb-3 p-3 bg-gray-800 rounded-lg flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Paperclip size={16} className="text-gray-400" />
                <span className="text-sm">{selectedFile.name}</span>
                <span className="text-xs text-gray-500">({formatFileSize(selectedFile.size)})</span>
              </div>
              <Button
                variant="ghost"
                size="xs"
                onClick={() => {
                  setSelectedFile(null);
                  if (fileInputRef.current) fileInputRef.current.value = '';
                }}
                leftIcon={<X size={14} />}
              >
                Remove
              </Button>
            </div>
          )}

          <div className="flex items-end gap-2">
            {/* File Upload */}
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileChange}
              className="hidden"
              accept=".pdf,.doc,.docx,.txt,.png,.jpg,.jpeg"
            />
            <Button
              variant="ghost"
              size="md"
              onClick={handleFileUpload}
              leftIcon={<Paperclip size={20} />}
            />

            {/* Voice Recording */}
            <Button
              variant={isRecording ? 'danger' : 'ghost'}
              size="md"
              onClick={toggleRecording}
              leftIcon={isRecording ? <StopCircle size={20} /> : <Mic size={20} />}
            />

            {/* Text Input */}
            <div className="flex-1">
              <Textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your message..."
                rows={1}
                className="resize-none"
                style={{ minHeight: '48px', maxHeight: '200px' }}
              />
            </div>

            {/* Send Button */}
            <Button
              variant="primary"
              size="md"
              onClick={handleSend}
              disabled={!input.trim() || isLoading || !isConnected}
              isLoading={isLoading}
              leftIcon={<Send size={20} />}
            >
              Send
            </Button>
          </div>

          {/* Input hints */}
          <div className="flex items-center gap-4 mt-2 text-xs text-gray-500">
            <span>Press Enter to send, Shift+Enter for new line</span>
            <span>•</span>
            <span>Supports PDF, Word, Text, and Image files</span>
          </div>
        </div>
      </div>

      {/* File Preview Modal */}
      <Modal
        isOpen={showFilePreview && selectedFile !== null}
        onClose={() => setShowFilePreview(false)}
        title="File Preview"
        size="lg"
      >
        {selectedFile && (
          <div className="space-y-4">
            <div className="p-4 bg-gray-800 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium">{selectedFile.name}</span>
                <span className="text-sm text-gray-400">{formatFileSize(selectedFile.size)}</span>
              </div>
              <div className="text-sm text-gray-500">
                Type: {selectedFile.type || 'Unknown'}
              </div>
              <div className="text-sm text-gray-500">
                Last modified: {new Date(selectedFile.lastModified).toLocaleString()}
              </div>
            </div>
            
            {selectedFile.type.startsWith('image/') && (
              <div className="flex justify-center">
                <img 
                  src={URL.createObjectURL(selectedFile)} 
                  alt={selectedFile.name}
                  className="max-w-full max-h-96 rounded-lg"
                />
              </div>
            )}
            
            <div className="flex justify-end gap-2">
              <Button
                variant="ghost"
                onClick={() => setShowFilePreview(false)}
              >
                Close
              </Button>
              <Button
                variant="primary"
                onClick={() => {
                  setShowFilePreview(false);
                  toast.success(`File "${selectedFile.name}" ready to send`);
                }}
                leftIcon={<Eye size={16} />}
              >
                Confirm
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};

export default Chat;
