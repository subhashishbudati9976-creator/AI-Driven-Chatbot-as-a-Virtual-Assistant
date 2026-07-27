import React, { useState } from 'react';
import { Bot, User, Copy, Check } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

/**
 * Individual chat message item displaying user or assistant bubbles with Markdown support.
 */
const MessageItem = ({ message }) => {
  const isUser = message.role === 'user';
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const formattedTime = message.timestamp
    ? new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    : '';

  return (
    <div className={`flex items-start gap-3 my-4 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      {/* Avatar Icon */}
      <div
        className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 shadow-md ${
          isUser
            ? 'bg-gradient-to-tr from-slate-700 to-slate-600 text-slate-200 border border-slate-600/40'
            : 'bg-gradient-to-tr from-indigo-600 to-violet-600 text-white border border-indigo-500/40'
        }`}
      >
        {isUser ? <User size={18} /> : <Bot size={18} />}
      </div>

      {/* Message Bubble Container */}
      <div className={`group relative max-w-[85%] sm:max-w-[75%] rounded-2xl px-4 py-3 text-sm shadow-md ${
        isUser
          ? 'bg-indigo-600 text-white rounded-tr-sm'
          : 'glass-panel text-slate-100 rounded-tl-sm border border-slate-700/60'
      }`}>
        {/* Header Label */}
        <div className="flex items-center justify-between gap-4 mb-1 text-[11px] opacity-75">
          <span className="font-medium tracking-wide">
            {isUser ? 'You' : 'Virtual Assistant'}
          </span>
          {formattedTime && <span className="font-mono text-[10px]">{formattedTime}</span>}
        </div>

        {/* Message Content */}
        <div className="prose prose-invert max-w-none text-sm leading-relaxed overflow-x-auto">
          {isUser ? (
            <p className="whitespace-pre-wrap">{message.content}</p>
          ) : (
            <ReactMarkdown>{message.content}</ReactMarkdown>
          )}
        </div>

        {/* Copy Button for Assistant responses */}
        {!isUser && (
          <button
            onClick={handleCopy}
            className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 p-1 text-slate-400 hover:text-white bg-slate-800/80 hover:bg-slate-700 rounded transition-all"
            title="Copy Message Text"
          >
            {copied ? <Check size={14} className="text-emerald-400" /> : <Copy size={14} />}
          </button>
        )}
      </div>
    </div>
  );
};

export default MessageItem;
