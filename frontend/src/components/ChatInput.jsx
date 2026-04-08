import { useState } from 'react';
import { SendHorizontal } from 'lucide-react';

export default function ChatInput({ onSend, disabled }) {
  const [message, setMessage] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (message.trim() && !disabled) {
      onSend(message.trim());
      setMessage('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="relative group">
      <div className="relative bg-surface-premium rounded-2xl border border-white/5 focus-within:border-primary/40 focus-within:bg-surface-card/80 transition-all duration-300">
        <textarea
          rows={1}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder="Ask a question about the session..."
          className="w-full px-6 py-4 pr-16 bg-transparent text-[14px] text-white placeholder:text-content-muted focus:outline-none disabled:opacity-50 disabled:cursor-not-allowed resize-none overflow-hidden font-sans font-medium"
          style={{ height: 'auto', minHeight: '56px' }}
        />
        <button
          type="submit"
          disabled={disabled || !message.trim()}
          className="absolute right-3 top-1/2 -translate-y-1/2 w-10 h-10 flex items-center justify-center rounded-xl bg-primary text-white shadow-premium disabled:opacity-20 disabled:hover:shadow-none transition-all duration-300"
        >
          <SendHorizontal className="w-4.5 h-4.5" />
        </button>
      </div>
    </form>
  );
}
