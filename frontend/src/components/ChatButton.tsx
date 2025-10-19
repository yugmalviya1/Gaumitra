import React from 'react';
import { MessageCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const ChatButton: React.FC = () => {
  const navigate = useNavigate();
  return (
    <button
      onClick={() => navigate('/chat')}
      className="fixed bottom-4 left-4 z-50 bg-green-600 hover:bg-green-700 text-white rounded-full shadow-xl p-4 flex items-center gap-2"
      aria-label="Open chat assistant"
    >
      <MessageCircle className="w-6 h-6" />
      <span className="hidden sm:inline font-semibold">Chat</span>
    </button>
  );
};

export default ChatButton;



