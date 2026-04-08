import { useState, useRef, useEffect } from 'react';
import { Sparkles, SendHorizontal } from 'lucide-react';
import { api } from '../services/api';
import ChatMessage from '../components/ChatMessage';
import ChatInput from '../components/ChatInput';
import PageContainer from '../components/PageContainer';

const welcomeSuggestions = [
  "What's the most common action?",
  "Show me peak activity times",
  "Analyze group participation",
  "Summarize recent trends",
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
          // Don't show an error message automatically on load,
          // just let the user use the suggestions if it fails.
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

    // Add a placeholder for the AI response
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
        setLoading(false); // Hide spinner once we start receiving text
      });
    } catch (error) {
      console.error('Chat error:', error);
      setMessages((prev) => {
        const newMessages = [...prev];
        newMessages[aiMessageIndex] = {
          text: 'Sorry, something went wrong. Please try again.',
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
      description="Ask questions and get AI-powered insights about your data"
    >
      <div className="flex flex-col h-[calc(100vh-220px)] max-w-3xl mx-auto">
        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto scrollbar-thin py-6">
          {messages.length === 0 && !loading ? (
            <div className="flex flex-col items-center justify-center h-full text-center px-4">
              <div className="w-16 h-16 rounded-3xl bg-white shadow-sm border border-border flex items-center justify-center mb-6">
                <Sparkles className="w-7 h-7 text-accent" />
              </div>
              <h2 className="text-xl font-bold text-text-primary mb-3">
                How can I help you today?
              </h2>
              <p className="text-sm text-text-secondary max-w-sm mb-10 leading-relaxed">
                Analyze your temporal data, discover behavioral patterns, and get AI-powered insights in seconds.
              </p>

              {/* Suggestion Chips */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full max-w-xl">
                {welcomeSuggestions.map((suggestion, index) => (
                  <button
                    key={index}
                    onClick={() => handleSuggestionClick(suggestion)}
                    className="px-5 py-4 bg-white border border-border rounded-2xl text-sm font-medium text-text-secondary hover:border-accent hover:text-accent hover:shadow-md transition-all duration-300 text-left group flex items-center justify-between"
                  >
                    <span>{suggestion}</span>
                    <div className="opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                      <SendHorizontal className="w-4 h-4" />
                    </div>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="space-y-5">
              {messages.length === 0 && loading && (
                <div className="flex flex-col items-center justify-center h-full text-center px-4 opacity-50">
                  <p className="text-sm text-text-secondary animate-pulse">
                    Generating your temporal narrative...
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
                <div className="flex justify-start animate-fadeIn">
                  <div className="max-w-[70%] px-4 py-3 rounded-2xl bg-white border border-border rounded-bl-md shadow-sm">
                    <div className="flex gap-1.5">
                      <span className="w-2 h-2 bg-text-secondary rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></span>
                      <span className="w-2 h-2 bg-text-secondary rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></span>
                      <span className="w-2 h-2 bg-text-secondary rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></span>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="pt-4 pb-2">
          <div className="relative">
            <ChatInput onSend={handleSend} disabled={loading} />
            <p className="text-xs text-text-secondary text-center mt-3">
              Press Enter to send, Shift+Enter for new line
            </p>
          </div>
        </div>
      </div>
    </PageContainer>
  );
}
