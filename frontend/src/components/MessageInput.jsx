import React, { useState } from 'react';
import { Send, Loader2, Sparkles } from 'lucide-react';

/**
 * Text input component for submitting user messages to the virtual assistant.
 */
const MessageInput = ({ onSendMessage, isLoading, disabled }) => {
  const [text, setText] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!text.trim() || isLoading || disabled) return;
    onSendMessage(text.trim());
    setText('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="p-4 bg-slate-900/90 border-t border-slate-800/80 sticky bottom-0 z-10">
      <form onSubmit={handleSubmit} className="max-w-4xl mx-auto relative flex items-center">
        <textarea
          rows={1}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask your Virtual Assistant anything (e.g. 'Explain CI/CD in DevOps')..."
          disabled={disabled || isLoading}
          className="w-full bg-slate-800/80 border border-slate-700/80 rounded-2xl py-3.5 pl-4 pr-12 text-sm text-slate-100 placeholder-slate-400 focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 resize-none transition-all disabled:opacity-50"
        />

        <button
          type="submit"
          disabled={!text.trim() || isLoading || disabled}
          className="absolute right-2 p-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white disabled:opacity-40 disabled:hover:bg-indigo-600 transition-all shadow-md shadow-indigo-500/20 active:scale-95 flex items-center justify-center"
          title="Send Message"
        >
          {isLoading ? (
            <Loader2 size={18} className="animate-spin text-white" />
          ) : (
            <Send size={18} />
          )}
        </button>
      </form>

      <div className="flex items-center justify-center gap-1.5 mt-2 text-[11px] text-slate-500">
        <Sparkles size={12} className="text-indigo-400" />
        <span>Press <kbd className="px-1 py-0.5 bg-slate-800 rounded border border-slate-700 text-slate-400 font-mono text-[10px]">Enter</kbd> to send, <kbd className="px-1 py-0.5 bg-slate-800 rounded border border-slate-700 text-slate-400 font-mono text-[10px]">Shift + Enter</kbd> for new line</span>
      </div>
    </div>
  );
};

export default MessageInput;
