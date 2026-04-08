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
      <div className="relative bg-white rounded-2xl border border-border shadow-sm focus-within:shadow-md focus-within:border-accent focus-within:ring-2 focus-within:ring-accent/5 transition-all duration-300">
        <textarea
          rows={1}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          placeholder="Ask a question..."
          className="w-full px-5 py-4 pr-16 bg-transparent text-[14px] text-text-primary placeholder:text-text-secondary focus:outline-none disabled:opacity-50 disabled:cursor-not-allowed resize-none overflow-hidden"
          style={{ height: 'auto', minHeight: '56px' }}
        />
        <button
          type="submit"
          disabled={disabled || !message.trim()}
          className="absolute right-2.5 top-1/2 -translate-y-1/2 w-10 h-10 flex items-center justify-center rounded-xl bg-gray-900 text-white hover:bg-black disabled:opacity-20 disabled:hover:bg-gray-900 transition-all duration-300 shadow-sm"
        >
          <SendHorizontal className="w-4.5 h-4.5" />
        </button>
      </div>
    </form>
  );
}
