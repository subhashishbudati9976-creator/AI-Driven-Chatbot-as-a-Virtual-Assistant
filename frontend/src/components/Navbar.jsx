import React from 'react';
import { Bot, PanelLeft, Plus, Activity } from 'lucide-react';

const Navbar = ({ onToggleSidebar, onNewChat, isHealthy, currentSessionTitle }) => {
  return (
    <header className="h-16 bg-slate-900/80 backdrop-blur-md border-b border-slate-800 px-4 flex items-center justify-between sticky top-0 z-20">
      <div className="flex items-center gap-3">
        <button
          onClick={onToggleSidebar}
          className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          title="Toggle Navigation Sidebar"
        >
          <PanelLeft size={20} />
        </button>

        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center text-white shadow-md shadow-indigo-500/20">
            <Bot size={22} />
          </div>
          <div>
            <h1 className="font-semibold text-slate-100 text-sm tracking-wide flex items-center gap-2">
              Virtual Assistant
              <span className="text-[10px] uppercase font-mono tracking-wider bg-indigo-500/10 text-indigo-400 px-2 py-0.5 rounded border border-indigo-500/20">
                DevOps AI
              </span>
            </h1>
            <p className="text-xs text-slate-400 truncate max-w-[200px] sm:max-w-xs">
              {currentSessionTitle || "Powered by Google Gemini"}
            </p>
          </div>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {/* API Health Indicator Badge */}
        <div
          className={`flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-full border ${
            isHealthy
              ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
              : 'bg-amber-500/10 text-amber-400 border-amber-500/20'
          }`}
          title={isHealthy ? "API Backend Connected & Healthy" : "Checking Backend Connection..."}
        >
          <span className={`w-2 h-2 rounded-full ${isHealthy ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`}></span>
          <span className="hidden sm:inline font-medium">{isHealthy ? 'API Online' : 'Connecting'}</span>
        </div>

        {/* New Conversation Button */}
        <button
          onClick={onNewChat}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg transition-colors shadow-sm shadow-indigo-500/20 active:scale-95"
        >
          <Plus size={16} />
          <span className="hidden sm:inline">New Chat</span>
        </button>
      </div>
    </header>
  );
};

export default Navbar;
