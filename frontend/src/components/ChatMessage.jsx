import { User, Sparkles } from 'lucide-react';

export default function ChatMessage({ message, isUser }) {
  return (
    <div className={`flex gap-4 ${isUser ? 'flex-row-reverse' : 'flex-row'} mb-6 scale-in`}>
      {/* Avatar */}
      <div className={`flex-shrink-0 w-10 h-10 rounded-2xl flex items-center justify-center shadow-premium transform transition-all duration-300 hover:scale-110 ${
        isUser ? 'bg-primary text-white' : 'bg-surface-premium border border-white/5 text-primary-light'
      }`}>
        {isUser ? (
          <User className="w-5 h-5" />
        ) : (
          <Sparkles className="w-5 h-5" />
        )}
      </div>

      {/* Message Bubble Container */}
      <div className={`flex flex-col max-w-[85%] ${isUser ? 'items-end' : 'items-start'}`}>
        {/* Message Bubble */}
        <div
          className={`px-6 py-4 rounded-3xl text-[14px] leading-relaxed transition-all duration-300 ${
            isUser
              ? 'bg-primary text-white rounded-tr-none shadow-premium'
              : 'bg-surface-card border border-white/5 text-slate-100 rounded-tl-none shadow-premium'
          }`}
        >
          <p className="whitespace-pre-wrap font-sans font-medium tracking-tight">{message}</p>
        </div>
      </div>
    </div>
  );
}
