import { useState, useRef, useEffect } from 'react';
import { Sparkles, SendHorizontal, Zap } from 'lucide-react';
import { api } from '../services/api';
import ChatMessage from '../components/ChatMessage';
import ChatInput from '../components/ChatInput';
import PageContainer from '../components/PageContainer';

const welcomeSuggestions = [
  "What's the most common action?",
  "Show me peak activity times",
  "Analyze group participation",
  "Summarize session trends",
];

export default function ChatAssistant() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Handle automatic initial summary
  useEffect(() => {
    const fetchInitialSummary = async () => {
      if (messages.length === 0 && !loading) {
        setLoading(true);
        try {
          const story = await api.getStory();
          setMessages([{ text: story, isUser: false }]);
        } catch (error) {
          console.error('Initial summary error:', error);
        } finally {
          setLoading(false);
        }
      }
    };

    fetchInitialSummary();
  }, []);

  const handleSend = async (message) => {
    setMessages((prev) => [...prev, { text: message, isUser: true }]);
    setLoading(true);

    const aiMessageIndex = messages.length + 1;
    setMessages((prev) => [...prev, { text: '', isUser: false }]);

    let fullText = '';

    try {
      await api.chatStream(message, (chunk) => {
        fullText += chunk;
        setMessages((prev) => {
          const newMessages = [...prev];
          newMessages[aiMessageIndex] = {
            ...newMessages[aiMessageIndex],
            text: fullText,
          };
          return newMessages;
        });
        setLoading(false);
      });
    } catch (error) {
      console.error('Chat error:', error);
      setMessages((prev) => {
        const newMessages = [...prev];
        newMessages[aiMessageIndex] = {
          text: 'The analysis engine encountered an error. Please refine your query.',
          isUser: false,
          isError: true,
        };
        return newMessages;
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    handleSend(suggestion);
  };

  return (
    <PageContainer
      title="Chat Assistant"
      description="Leverage LLM-powered insights to analyze complex temporal behavioral patterns"
    >
      <div className="flex flex-col h-[calc(100vh-220px)] max-w-4xl mx-auto relative">
        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto scrollbar-thin py-6 pr-4">
          {messages.length === 0 && !loading ? (
            <div className="flex flex-col items-center justify-center h-full text-center px-4 scale-in">
              <div className="w-20 h-20 rounded-[2.5rem] bg-primary shadow-premium flex items-center justify-center mb-8 transform transition-transform hover:rotate-12">
                <Sparkles className="w-10 h-10 text-white" />
              </div>
              <h2 className="text-3xl font-display font-bold text-white mb-4 tracking-tight">
                Academic Intelligence Engine
              </h2>
              <p className="text-sm text-content-muted max-w-md mb-12 leading-relaxed font-sans">
                Ready to translate your temporal session data into pedagogical insights. 
                Ask about group dynamics, activity surges, or session summaries.
              </p>

              {/* Suggestion Chips */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 w-full max-w-2xl">
                {welcomeSuggestions.map((suggestion, index) => (
                  <button
                    key={index}
                    onClick={() => handleSuggestionClick(suggestion)}
                    className="group px-6 py-5 glass-card glass-card-hover text-left flex items-center justify-between transition-all"
                  >
                    <div className="flex items-center gap-4">
                      <div className="p-2 rounded-lg bg-surface-premium text-primary-light group-hover:bg-primary group-hover:text-white transition-all shadow-premium">
                        <Zap size={14} />
                      </div>
                      <span className="text-sm font-semibold text-slate-200 group-hover:text-white">{suggestion}</span>
                    </div>
                    <SendHorizontal className="w-4 h-4 text-content-subtle opacity-0 group-hover:opacity-100 transition-all transform group-hover:translate-x-1" />
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="space-y-8">
              {messages.length === 0 && loading && (
                <div className="flex flex-col items-center justify-center h-full text-center px-4 opacity-50 animate-fadeIn">
                  <div className="relative w-16 h-16 mb-6">
                    <div className="absolute inset-0 rounded-full border-4 border-primary/20"></div>
                    <div className="absolute inset-0 rounded-full border-4 border-t-primary animate-spin"></div>
                  </div>
                  <p className="text-sm font-display font-bold text-white tracking-widest uppercase animate-pulse">
                    Synthesizing Narrative...
                  </p>
                </div>
              )}
              {messages.map((msg, index) => (
                <ChatMessage
                  key={index}
                  message={msg.text}
                  isUser={msg.isUser}
                />
              ))}
              {messages.length > 0 && loading && (
                <div className="flex justify-start animate-fadeIn ml-14">
                  <div className="px-6 py-4 rounded-3xl bg-surface-card border border-white/5 shadow-premium">
                    <div className="flex gap-2">
                      <span className="w-1.5 h-1.5 bg-primary-light rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
                      <span className="w-1.5 h-1.5 bg-primary-light rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></span>
                      <span className="w-1.5 h-1.5 bg-primary-light rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></span>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="mt-6">
          <div className="glass-card p-2 bg-surface-premium border-white/10 shadow-premium focus-within:border-primary/40 transition-all">
            <ChatInput onSend={handleSend} disabled={loading} />
          </div>
          <div className="flex items-center justify-center gap-4 mt-4">
            <p className="text-[10px] font-bold text-content-subtle uppercase tracking-[0.2em]">
              TemporLA Intelligence • v1.0
            </p>
          </div>
        </div>
      </div>
    </PageContainer>
  );
}
