import React, { useEffect, useRef } from 'react';
import MessageItem from './MessageItem';
import LoadingDots from './LoadingDots';
import { Bot, Terminal, ShieldCheck, Zap } from 'lucide-react';

const SUGGESTIONS = [
  { icon: Terminal, title: "DevOps Concepts", prompt: "Explain the difference between CI and CD in DevOps." },
  { icon: Zap, title: "FastAPI & Python", prompt: "How does FastAPI handle asynchronous REST requests?" },
  { icon: ShieldCheck, title: "Docker Deployment", prompt: "Why do we use multi-stage Docker builds for React apps?" },
];

/**
 * Chat stream display area containing message history and quick suggestion prompts.
 */
const ChatBox = ({ messages, isLoading, onPromptSelect }) => {
  const scrollRef = useRef(null);

  const scrollToBottom = () => {
    scrollRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6">
      <div className="max-w-4xl mx-auto">
        {messages.length === 0 ? (
          /* Empty State / Welcome Screen */
          <div className="py-12 text-center animate-fade-in">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center text-white mx-auto mb-4 shadow-xl shadow-indigo-500/20 ring-4 ring-indigo-500/10">
              <Bot size={36} />
            </div>

            <h2 className="text-xl font-semibold text-slate-100 mb-2">
              Welcome to your AI Virtual Assistant
            </h2>
            <p className="text-sm text-slate-400 max-w-md mx-auto mb-8 leading-relaxed">
              Powered by <span className="text-indigo-400 font-medium">Google Gemini</span> & integrated into a production DevOps pipeline. Ask questions about your project, DevOps, software engineering, or technical concepts.
            </p>

            {/* Quick Suggestion Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 max-w-3xl mx-auto">
              {SUGGESTIONS.map((item, idx) => {
                const IconComponent = item.icon;
                return (
                  <button
                    key={idx}
                    onClick={() => onPromptSelect(item.prompt)}
                    className="glass-panel p-4 rounded-xl text-left hover:border-indigo-500/50 hover:bg-slate-800/80 transition-all group cursor-pointer"
                  >
                    <div className="w-8 h-8 rounded-lg bg-indigo-500/10 text-indigo-400 flex items-center justify-center mb-3 group-hover:scale-110 transition-transform">
                      <IconComponent size={18} />
                    </div>
                    <h3 className="text-xs font-semibold text-slate-200 mb-1">{item.title}</h3>
                    <p className="text-[11px] text-slate-400 line-clamp-2">{item.prompt}</p>
                  </button>
                );
              })}
            </div>
          </div>
        ) : (
          /* Conversation Message List */
          <div className="space-y-2">
            {messages.map((msg, index) => (
              <MessageItem key={msg.id || index} message={msg} />
            ))}

            {isLoading && <LoadingDots />}
          </div>
        )}

        <div ref={scrollRef} />
      </div>
    </div>
  );
};

export default ChatBox;
