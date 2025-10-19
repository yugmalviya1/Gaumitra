import React, { useEffect, useRef, useState } from 'react';
import { ArrowLeft, Send, Bot, User as UserIcon, Mic, MicOff, Volume2, VolumeX } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import { sendChat } from '../services/chatService';
import { voiceService, ttsService, LANGUAGE_VOICE_MAP } from '../services/voiceService';

interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

const ChatPage: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [messages, setMessages] = useState<ChatMessage[]>([
    { role: 'assistant', content: 'Hi! I am your Gaumitra assistant. Ask me anything about bovine breeds, milk yield, regions, care tips, or how to use this app.' }
  ]);
  const [input, setInput] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voiceSupported, setVoiceSupported] = useState(false);
  const [currentLanguage, setCurrentLanguage] = useState('en');
  const [showTyping, setShowTyping] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    // Check for voice input from navigation
    const voiceInput = location.state?.voiceInput;
    if (voiceInput) {
      setInput(voiceInput);
      handleSend(voiceInput);
    }

    // Initialize voice services
    setVoiceSupported(voiceService.isVoiceSupported() && ttsService.isTTSSupported());
    
    // Set up voice service callbacks
    voiceService.onStart(() => {
      setIsListening(true);
    });

    voiceService.onResult((result) => {
      setInput(result.transcript);
      if (result.isFinal) {
        handleSend(result.transcript);
        setIsListening(false);
      }
    });

    voiceService.onError((error) => {
      console.error('Voice recognition error:', error);
      setIsListening(false);
      alert(error);
    });

    voiceService.onEnd(() => {
      setIsListening(false);
    });

    // Check speaking status
    const checkSpeaking = () => {
      setIsSpeaking(ttsService.isSpeaking());
    };
    const interval = setInterval(checkSpeaking, 100);

    return () => {
      clearInterval(interval);
      voiceService.stopListening();
      ttsService.stop();
    };
  }, [location.state]);

  const handleSend = async (text?: string) => {
    const trimmed = text || input.trim();
    if (!trimmed || isSending) return;
    const nextMessages = [...messages, { role: 'user', content: trimmed }];
    setMessages(nextMessages);
    setInput('');
    setIsSending(true);
    setShowTyping(true);
    
    try {
      const reply = await sendChat(nextMessages);
      
      // Simulate typing delay for better UX
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setMessages([...nextMessages, { role: 'assistant', content: reply }]);
      
      // Auto-speak the response if voice is supported
      if (voiceSupported) {
        const voiceLanguage = LANGUAGE_VOICE_MAP[currentLanguage] || 'en-US';
        ttsService.speak(reply, voiceLanguage);
      }
    } catch (e) {
      const errorMessage = 'Sorry, I could not get a response right now. Please try again.';
      setMessages([...nextMessages, { role: 'assistant', content: errorMessage }]);
      
      if (voiceSupported) {
        const voiceLanguage = LANGUAGE_VOICE_MAP[currentLanguage] || 'en-US';
        ttsService.speak(errorMessage, voiceLanguage);
      }
    } finally {
      setIsSending(false);
      setShowTyping(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleVoiceInput = () => {
    if (isListening) {
      voiceService.stopListening();
    } else {
      const voiceLanguage = LANGUAGE_VOICE_MAP[currentLanguage] || 'en-US';
      voiceService.startListening(voiceLanguage);
    }
  };

  const handleVoiceOutput = () => {
    if (isSpeaking) {
      ttsService.stop();
    } else {
      // Speak the last assistant message
      const lastMessage = messages.filter(m => m.role === 'assistant').pop();
      if (lastMessage) {
        const voiceLanguage = LANGUAGE_VOICE_MAP[currentLanguage] || 'en-US';
        ttsService.speak(lastMessage.content, voiceLanguage);
      }
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-blue-50 to-purple-50 font-figtree flex flex-col">
      <header className="bg-white shadow-lg border-b border-gray-200">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center gap-3">
          <button
            onClick={() => navigate(-1)}
            className="p-2 rounded-full hover:bg-gray-100 transition-colors"
            aria-label="Go back"
          >
            <ArrowLeft className="w-6 h-6" />
          </button>
          <div className="flex items-center gap-3">
            <img 
              src="https://cdn-icons-png.flaticon.com/512/220/220127.png" 
              alt="Cow Icon" 
              className="w-8 h-8 object-contain"
            />
            <h1 className="text-2xl font-extrabold">Gaumitra Assistant</h1>
          </div>
        </div>
      </header>

      <main className="flex-1">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="bg-white/80 backdrop-blur rounded-2xl border border-gray-200 shadow-sm flex flex-col h-[70vh]">
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {messages.map((m, i) => (
                <div key={i} className={`flex items-start gap-3 ${m.role === 'assistant' ? '' : 'justify-end'}`}>
                  {m.role === 'assistant' && (
                    <div className="p-2 bg-green-100 rounded-full text-green-700 flex-shrink-0">
                      <Bot className="w-5 h-5" />
                    </div>
                  )}
                  <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm sm:text-base leading-relaxed ${m.role === 'assistant' ? 'bg-gray-100 text-gray-800' : 'bg-green-600 text-white'}`}>
                    <div className="whitespace-pre-wrap break-words">
                      {m.content.split('\n').map((line, lineIndex) => {
                        // Format bullet points and bold text
                        if (line.startsWith('•') || line.startsWith('-')) {
                          return (
                            <div key={lineIndex} className="flex items-start gap-2 mb-1">
                              <span className="text-green-600 font-bold mt-1">•</span>
                              <span className="flex-1">{line.substring(1).trim()}</span>
                            </div>
                          );
                        }
                        // Format bold text (markdown style)
                        if (line.includes('**')) {
                          const parts = line.split('**');
                          return (
                            <div key={lineIndex} className="mb-2">
                              {parts.map((part, partIndex) => 
                                partIndex % 2 === 1 ? (
                                  <strong key={partIndex} className="font-bold text-green-700">{part}</strong>
                                ) : (
                                  <span key={partIndex}>{part}</span>
                                )
                              )}
                            </div>
                          );
                        }
                        // Regular text
                        return line ? (
                          <div key={lineIndex} className="mb-2">{line}</div>
                        ) : (
                          <br key={lineIndex} />
                        );
                      })}
                    </div>
                  </div>
                  {m.role === 'user' && (
                    <div className="p-2 bg-blue-100 rounded-full text-blue-700 flex-shrink-0">
                      <UserIcon className="w-5 h-5" />
                    </div>
                  )}
                </div>
              ))}
              
              {/* Typing Indicator */}
              {showTyping && (
                <div className="flex items-start gap-3">
                  <div className="p-2 bg-green-100 rounded-full text-green-700 flex-shrink-0">
                    <Bot className="w-5 h-5" />
                  </div>
                  <div className="bg-gray-100 rounded-2xl px-4 py-3">
                    <div className="flex items-center gap-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={scrollRef} />
            </div>

            <div className="border-t border-gray-200 p-3 sm:p-4">
              <div className="flex items-center gap-2 bg-white rounded-full border border-gray-300 px-3 py-2 shadow-sm">
                <input
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Ask about breeds, yield, regions, care tips..."
                  className="flex-1 outline-none text-sm sm:text-base"
                />
                
                {/* Voice Input Button */}
                {voiceSupported && (
                  <button
                    onClick={handleVoiceInput}
                    disabled={isSending}
                    className={`${
                      isListening 
                        ? 'bg-red-500 hover:bg-red-600 animate-pulse' 
                        : 'bg-blue-500 hover:bg-blue-600'
                    } disabled:bg-gray-300 text-white rounded-full p-2 transition-colors`}
                    aria-label={isListening ? 'Stop listening' : 'Start voice input'}
                  >
                    {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
                  </button>
                )}

                {/* Send Button */}
                <button
                  onClick={handleSend}
                  disabled={isSending || !input.trim()}
                  className="bg-green-600 hover:bg-green-700 disabled:bg-gray-300 text-white rounded-full p-2 transition-colors"
                  aria-label="Send"
                >
                  <Send className="w-5 h-5" />
                </button>
              </div>
              
              {/* Voice Output Controls */}
              {voiceSupported && (
                <div className="flex items-center justify-center gap-2 mt-2">
                  <button
                    onClick={handleVoiceOutput}
                    disabled={isSending}
                    className={`${
                      isSpeaking 
                        ? 'bg-purple-500 hover:bg-purple-600' 
                        : 'bg-purple-600 hover:bg-purple-700'
                    } disabled:bg-gray-300 text-white rounded-full p-2 transition-colors`}
                    aria-label={isSpeaking ? 'Stop speaking' : 'Speak last response'}
                  >
                    {isSpeaking ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
                  </button>
                  <span className="text-xs text-gray-500">
                    {isListening ? 'Listening...' : isSpeaking ? 'Speaking...' : 'Voice controls available'}
                  </span>
                </div>
              )}
              
              <p className="text-xs text-gray-500 mt-2 text-center">AI answers may be inaccurate. Verify important information.</p>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default ChatPage;


