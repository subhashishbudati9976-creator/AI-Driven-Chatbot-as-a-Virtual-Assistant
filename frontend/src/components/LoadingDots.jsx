import React from 'react';
import { Bot } from 'lucide-react';

/**
 * Animated typing indicator displayed while waiting for Gemini AI response.
 */
const LoadingDots = () => {
  return (
    <div className="flex items-start gap-3 my-4 animate-fade-in">
      <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 shrink-0 mt-0.5">
        <Bot size={18} className="animate-spin" />
      </div>
      <div className="glass-panel px-4 py-3 rounded-2xl rounded-tl-sm text-slate-300 flex items-center gap-1.5 shadow-lg">
        <span className="text-xs font-medium text-indigo-400 mr-1">Virtual Assistant is thinking</span>
        <span className="w-1.5 h-1.5 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
        <span className="w-1.5 h-1.5 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></span>
        <span className="w-1.5 h-1.5 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></span>
      </div>
    </div>
  );
};

export default LoadingDots;
