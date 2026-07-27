import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import ChatBox from './components/ChatBox';
import MessageInput from './components/MessageInput';
import {
  checkHealth,
  fetchSessions,
  fetchSessionDetails,
  createSession,
  deleteSession,
  sendChatMessage,
} from './services/api';
import { AlertCircle, X } from 'lucide-react';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sessions, setSessions] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isHealthy, setIsHealthy] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);

  // 1. Initial health check and load session list
  useEffect(() => {
    const initApp = async () => {
      try {
        const healthData = await checkHealth();
        setIsHealthy(healthData.status === 'healthy' || healthData.status === 'degraded');
      } catch (err) {
        console.error('API health check failed:', err);
        setIsHealthy(false);
      }

      await loadSessions();
    };

    initApp();

    // Poll health status every 30 seconds
    const interval = setInterval(async () => {
      try {
        const healthData = await checkHealth();
        setIsHealthy(healthData.status === 'healthy' || healthData.status === 'degraded');
      } catch (err) {
        setIsHealthy(false);
      }
    }, 30000);

    return () => clearInterval(interval);
  }, []);

  // 2. Fetch session history list from backend
  const loadSessions = async () => {
    try {
      const list = await fetchSessions();
      setSessions(list);
    } catch (err) {
      console.error('Error fetching sessions:', err);
    }
  };

  // 3. Select active session & load messages
  const handleSelectSession = async (sessionId) => {
    setActiveSessionId(sessionId);
    setErrorMsg(null);
    try {
      const details = await fetchSessionDetails(sessionId);
      setMessages(details.messages || []);
    } catch (err) {
      console.error('Error fetching session details:', err);
      setErrorMsg('Failed to load session message history.');
    }
  };

  // 4. Trigger creation of new session
  const handleNewChat = () => {
    setActiveSessionId(null);
    setMessages([]);
    setErrorMsg(null);
  };

  // 5. Delete session
  const handleDeleteSession = async (sessionId) => {
    try {
      await deleteSession(sessionId);
      if (activeSessionId === sessionId) {
        handleNewChat();
      }
      await loadSessions();
    } catch (err) {
      console.error('Error deleting session:', err);
      setErrorMsg('Failed to delete chat session.');
    }
  };

  // 6. Send user message to assistant
  const handleSendMessage = async (text) => {
    if (!text.trim() || isLoading) return;

    // Optimistically add user message to UI state
    const tempUserMsg = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, tempUserMsg]);
    setIsLoading(true);
    setErrorMsg(null);

    try {
      const response = await sendChatMessage(text, activeSessionId);

      // Update active session ID if this was a new conversation
      if (!activeSessionId && response.session_id) {
        setActiveSessionId(response.session_id);
      }

      // Replace messages with updated list from backend
      setMessages((prev) => {
        const filtered = prev.filter((m) => !m.id.startsWith('temp-'));
        return [...filtered, response.user_message, response.assistant_message];
      });

      // Refresh session history list in sidebar
      await loadSessions();
    } catch (err) {
      console.error('Error sending message:', err);
      setErrorMsg(
        err.response?.data?.detail ||
          'Failed to communicate with AI Virtual Assistant. Check backend server logs.'
      );
      // Remove optimistic user message on failure
      setMessages((prev) => prev.filter((m) => !m.id.startsWith('temp-')));
    } finally {
      setIsLoading(false);
    }
  };

  const activeSessionObj = sessions.find((s) => s.id === activeSessionId);

  return (
    <div className="flex h-screen bg-slate-950 text-slate-100 overflow-hidden">
      {/* Navigation Sidebar */}
      <Sidebar
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        sessions={sessions}
        activeSessionId={activeSessionId}
        onSelectSession={handleSelectSession}
        onNewChat={handleNewChat}
        onDeleteSession={handleDeleteSession}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col h-full overflow-hidden">
        <Navbar
          onToggleSidebar={() => setSidebarOpen((prev) => !prev)}
          onNewChat={handleNewChat}
          isHealthy={isHealthy}
          currentSessionTitle={activeSessionObj?.title}
        />

        {/* Error Toast Notification Banner */}
        {errorMsg && (
          <div className="bg-rose-500/10 border-b border-rose-500/20 px-4 py-2 text-rose-300 text-xs flex items-center justify-between animate-fade-in">
            <div className="flex items-center gap-2">
              <AlertCircle size={16} className="shrink-0 text-rose-400" />
              <span>{errorMsg}</span>
            </div>
            <button
              onClick={() => setErrorMsg(null)}
              className="p-1 hover:bg-rose-500/20 rounded transition-colors text-rose-400"
            >
              <X size={14} />
            </button>
          </div>
        )}

        {/* Main Chatbox Area */}
        <ChatBox
          messages={messages}
          isLoading={isLoading}
          onPromptSelect={handleSendMessage}
        />

        {/* User Input Bar */}
        <MessageInput
          onSendMessage={handleSendMessage}
          isLoading={isLoading}
          disabled={false}
        />
      </div>
    </div>
  );
}

export default App;
