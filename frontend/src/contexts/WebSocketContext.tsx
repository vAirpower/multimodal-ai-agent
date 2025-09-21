/**
 * WebSocket Context Provider for real-time communication
 */

import React, { createContext, useContext, useEffect, useState, useCallback, useRef } from 'react';
import { io, Socket } from 'socket.io-client';
import { toast } from 'react-hot-toast';
import { WebSocketMessage, ConnectionStatus } from '../types';

interface WebSocketContextType {
  socket: Socket | null;
  connectionStatus: ConnectionStatus;
  sendMessage: (event: string, data: any) => void;
  subscribeToEvent: (event: string, handler: (data: any) => void) => () => void;
  reconnect: () => void;
}

const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined);

export const useWebSocket = () => {
  const context = useContext(WebSocketContext);
  if (!context) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
};

interface WebSocketProviderProps {
  children: React.ReactNode;
  url?: string;
  token?: string;
}

export const WebSocketProvider: React.FC<WebSocketProviderProps> = ({ 
  children, 
  url = import.meta.env.VITE_WS_URL || 'ws://localhost:8000',
  token 
}) => {
  const [socket, setSocket] = useState<Socket | null>(null);
  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>('disconnected');
  const eventHandlers = useRef<Map<string, Set<(data: any) => void>>>(new Map());
  const reconnectAttempts = useRef(0);
  const maxReconnectAttempts = 5;
  const reconnectDelay = useRef(1000);

  // Initialize socket connection
  const initializeSocket = useCallback(() => {
    const authToken = token || localStorage.getItem('access_token');
    
    const newSocket = io(url, {
      auth: authToken ? { token: authToken } : undefined,
      transports: ['websocket'],
      reconnection: true,
      reconnectionAttempts: maxReconnectAttempts,
      reconnectionDelay: 1000,
      reconnectionDelayMax: 5000,
      timeout: 20000,
    });

    // Connection event handlers
    newSocket.on('connect', () => {
      console.log('WebSocket connected');
      setConnectionStatus('connected');
      reconnectAttempts.current = 0;
      reconnectDelay.current = 1000;
      toast.success('Connected to server');
    });

    newSocket.on('disconnect', (reason) => {
      console.log('WebSocket disconnected:', reason);
      setConnectionStatus('disconnected');
      
      if (reason === 'io server disconnect') {
        // Server initiated disconnect, attempt to reconnect
        toast.error('Disconnected from server');
      }
    });

    newSocket.on('connect_error', (error) => {
      console.error('Connection error:', error.message);
      setConnectionStatus('error');
      
      // Implement exponential backoff for reconnection
      if (reconnectAttempts.current < maxReconnectAttempts) {
        reconnectAttempts.current++;
        reconnectDelay.current = Math.min(reconnectDelay.current * 2, 30000);
        
        setTimeout(() => {
          console.log(`Reconnection attempt ${reconnectAttempts.current}`);
          newSocket.connect();
        }, reconnectDelay.current);
      } else {
        toast.error('Failed to connect to server. Please refresh the page.');
      }
    });

    newSocket.on('reconnect', (attemptNumber) => {
      console.log('Reconnected after', attemptNumber, 'attempts');
      setConnectionStatus('connected');
      toast.success('Reconnected to server');
    });

    newSocket.on('reconnect_attempt', (attemptNumber) => {
      console.log('Reconnection attempt', attemptNumber);
      setConnectionStatus('reconnecting');
    });

    // Message event handlers
    newSocket.on('message', (data: WebSocketMessage) => {
      console.log('Received message:', data);
      // Handle general messages
      const handlers = eventHandlers.current.get('message');
      if (handlers) {
        handlers.forEach(handler => handler(data));
      }
    });

    // Streaming response handler
    newSocket.on('stream', (data: { content: string; done: boolean; metadata?: any }) => {
      const handlers = eventHandlers.current.get('stream');
      if (handlers) {
        handlers.forEach(handler => handler(data));
      }
    });

    // Error handler
    newSocket.on('error', (error: any) => {
      console.error('WebSocket error:', error);
      const handlers = eventHandlers.current.get('error');
      if (handlers) {
        handlers.forEach(handler => handler(error));
      }
      toast.error(error.message || 'WebSocket error occurred');
    });

    // Agent status updates
    newSocket.on('agent_status', (status: any) => {
      const handlers = eventHandlers.current.get('agent_status');
      if (handlers) {
        handlers.forEach(handler => handler(status));
      }
    });

    // Tool execution updates
    newSocket.on('tool_execution', (data: any) => {
      const handlers = eventHandlers.current.get('tool_execution');
      if (handlers) {
        handlers.forEach(handler => handler(data));
      }
    });

    setSocket(newSocket);

    return newSocket;
  }, [url, token]);

  // Send message through socket
  const sendMessage = useCallback((event: string, data: any) => {
    if (socket && connectionStatus === 'connected') {
      socket.emit(event, data);
    } else {
      console.warn('Cannot send message: socket not connected');
      toast.error('Not connected to server');
    }
  }, [socket, connectionStatus]);

  // Subscribe to socket events
  const subscribeToEvent = useCallback((event: string, handler: (data: any) => void) => {
    if (!eventHandlers.current.has(event)) {
      eventHandlers.current.set(event, new Set());
      
      // Register the event with the socket if it exists
      if (socket) {
        socket.on(event, (data) => {
          const handlers = eventHandlers.current.get(event);
          if (handlers) {
            handlers.forEach(h => h(data));
          }
        });
      }
    }
    
    eventHandlers.current.get(event)?.add(handler);

    // Return unsubscribe function
    return () => {
      const handlers = eventHandlers.current.get(event);
      if (handlers) {
        handlers.delete(handler);
        if (handlers.size === 0) {
          eventHandlers.current.delete(event);
          if (socket) {
            socket.off(event);
          }
        }
      }
    };
  }, [socket]);

  // Manual reconnect
  const reconnect = useCallback(() => {
    if (socket) {
      socket.disconnect();
    }
    reconnectAttempts.current = 0;
    reconnectDelay.current = 1000;
    initializeSocket();
  }, [socket, initializeSocket]);

  // Initialize socket on mount
  useEffect(() => {
    const newSocket = initializeSocket();

    return () => {
      if (newSocket) {
        newSocket.disconnect();
      }
    };
  }, [initializeSocket]);

  // Re-register event handlers when socket changes
  useEffect(() => {
    if (socket) {
      // Re-register all event handlers
      eventHandlers.current.forEach((handlers, event) => {
        socket.on(event, (data) => {
          handlers.forEach(handler => handler(data));
        });
      });
    }
  }, [socket]);

  const contextValue: WebSocketContextType = {
    socket,
    connectionStatus,
    sendMessage,
    subscribeToEvent,
    reconnect,
  };

  return (
    <WebSocketContext.Provider value={contextValue}>
      {children}
    </WebSocketContext.Provider>
  );
};
