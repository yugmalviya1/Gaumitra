import React, { useState, useEffect } from 'react';
import { Bot, Mic, MicOff, Volume2, VolumeX, X } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { voiceService, ttsService, LANGUAGE_VOICE_MAP } from '../services/voiceService';

interface VoiceChatButtonProps {
  currentLanguage?: string;
}

const VoiceChatButton: React.FC<VoiceChatButtonProps> = ({ currentLanguage = 'en' }) => {
  const navigate = useNavigate();
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [showPopup, setShowPopup] = useState(false);
  const [voiceSupported, setVoiceSupported] = useState(false);

  useEffect(() => {
    setVoiceSupported(voiceService.isVoiceSupported() && ttsService.isTTSSupported());
    
    // Set up voice service callbacks
    voiceService.onStart(() => {
      setIsListening(true);
      setTranscript('');
    });

    voiceService.onResult((result) => {
      setTranscript(result.transcript);
      if (result.isFinal) {
        // Navigate to chat with the transcript
        navigate('/chat', { state: { voiceInput: result.transcript } });
        setIsListening(false);
        setShowPopup(false);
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

    // Check if speaking status changes
    const checkSpeaking = () => {
      setIsSpeaking(ttsService.isSpeaking());
    };
    const interval = setInterval(checkSpeaking, 100);

    return () => {
      clearInterval(interval);
      voiceService.stopListening();
      ttsService.stop();
    };
  }, [navigate]);

  const handleVoiceClick = () => {
    if (isListening) {
      voiceService.stopListening();
    } else {
      const voiceLanguage = LANGUAGE_VOICE_MAP[currentLanguage] || 'en-US';
      voiceService.startListening(voiceLanguage);
    }
  };

  const handleChatClick = () => {
    navigate('/chat');
  };

  const handleSpeakClick = () => {
    if (isSpeaking) {
      ttsService.stop();
    } else {
      // This will be handled in ChatPage
      setShowPopup(!showPopup);
    }
  };

  return (
    <div className="fixed bottom-4 left-4 z-50">
      {/* Main AI Assistant Button */}
      <button
        onClick={() => setShowPopup(!showPopup)}
        className="bg-gradient-to-r from-green-500 to-blue-500 hover:from-green-600 hover:to-blue-600 text-white rounded-full shadow-xl p-4 flex items-center gap-2 transition-all duration-300 transform hover:scale-105"
        aria-label="AI Assistant"
      >
        <Bot className="w-6 h-6" />
        <span className="hidden sm:inline font-semibold">AI Assistant</span>
      </button>

      {/* Voice Controls Popup */}
      {showPopup && (
        <div className="absolute bottom-16 left-0 bg-white rounded-2xl shadow-2xl p-4 w-80 border border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-bold text-gray-800">AI Assistant</h3>
            <button
              onClick={() => setShowPopup(false)}
              className="text-gray-500 hover:text-gray-700"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          <div className="space-y-3">
            {/* Chat Button */}
            <button
              onClick={handleChatClick}
              className="w-full bg-green-600 hover:bg-green-700 text-white rounded-lg p-3 flex items-center gap-2 transition-colors"
            >
              <Bot className="w-5 h-5" />
              <span>Open Chat</span>
            </button>

            {/* Voice Controls */}
            {voiceSupported && (
              <>
                <div className="border-t pt-3">
                  <p className="text-sm text-gray-600 mb-2">Voice Features:</p>
                  
                  {/* Voice Input Button */}
                  <button
                    onClick={handleVoiceClick}
                    className={`w-full rounded-lg p-3 flex items-center gap-2 transition-colors ${
                      isListening 
                        ? 'bg-red-500 hover:bg-red-600 text-white' 
                        : 'bg-blue-500 hover:bg-blue-600 text-white'
                    }`}
                  >
                    {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
                    <span>{isListening ? 'Stop Listening' : 'Start Voice Input'}</span>
                  </button>

                  {/* Voice Output Button */}
                  <button
                    onClick={handleSpeakClick}
                    className={`w-full rounded-lg p-3 flex items-center gap-2 transition-colors mt-2 ${
                      isSpeaking 
                        ? 'bg-purple-500 hover:bg-purple-600 text-white' 
                        : 'bg-purple-600 hover:bg-purple-700 text-white'
                    }`}
                  >
                    {isSpeaking ? <VolumeX className="w-5 h-5" /> : <Volume2 className="w-5 h-5" />}
                    <span>{isSpeaking ? 'Stop Speaking' : 'Enable Voice Output'}</span>
                  </button>
                </div>
              </>
            )}

            {/* Transcript Display */}
            {transcript && (
              <div className="bg-gray-100 rounded-lg p-3">
                <p className="text-sm text-gray-700">
                  <span className="font-semibold">Listening:</span> {transcript}
                </p>
              </div>
            )}

            {/* Voice Status Indicator */}
            {isListening && (
              <div className="bg-red-500 text-white rounded-lg px-3 py-2 text-sm font-semibold text-center animate-pulse">
                Listening...
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default VoiceChatButton;
