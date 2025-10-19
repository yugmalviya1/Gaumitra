// Voice Service for Gaumitra
// Provides voice input and text-to-speech functionality

export interface VoiceResult {
  transcript: string;
  isFinal: boolean;
  confidence?: number;
}

export interface VoiceService {
  isVoiceSupported(): boolean;
  startListening(language?: string): void;
  stopListening(): void;
  onStart(callback: () => void): void;
  onResult(callback: (result: VoiceResult) => void): void;
  onError(callback: (error: string) => void): void;
  onEnd(callback: () => void): void;
}

export interface TTSService {
  isTTSSupported(): boolean;
  speak(text: string, language?: string): void;
  stop(): void;
  isSpeaking(): boolean;
}

// Voice Recognition Service
class WebSpeechVoiceService implements VoiceService {
  private recognition: any = null;
  private isListening = false;
  private onStartCallback?: () => void;
  private onResultCallback?: (result: VoiceResult) => void;
  private onErrorCallback?: (error: string) => void;
  private onEndCallback?: () => void;

  constructor() {
    this.initializeRecognition();
  }

  private initializeRecognition() {
    if (typeof window !== 'undefined') {
      const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
      if (SpeechRecognition) {
        this.recognition = new SpeechRecognition();
        this.recognition.continuous = true;
        this.recognition.interimResults = true;
        this.recognition.lang = 'en-US';

        this.recognition.onstart = () => {
          this.isListening = true;
          this.onStartCallback?.();
        };

        this.recognition.onresult = (event: any) => {
          let transcript = '';
          let isFinal = false;

          for (let i = event.resultIndex; i < event.results.length; i++) {
            const result = event.results[i];
            transcript += result[0].transcript;
            if (result.isFinal) {
              isFinal = true;
            }
          }

          this.onResultCallback?.({
            transcript: transcript.trim(),
            isFinal,
            confidence: event.results[event.resultIndex]?.[0]?.confidence
          });
        };

        this.recognition.onerror = (event: any) => {
          this.isListening = false;
          this.onErrorCallback?.(event.error);
        };

        this.recognition.onend = () => {
          this.isListening = false;
          this.onEndCallback?.();
        };
      }
    }
  }

  isVoiceSupported(): boolean {
    return this.recognition !== null;
  }

  startListening(language: string = 'en-US'): void {
    if (this.recognition && !this.isListening) {
      this.recognition.lang = language;
      this.recognition.start();
    }
  }

  stopListening(): void {
    if (this.recognition && this.isListening) {
      this.recognition.stop();
    }
  }

  onStart(callback: () => void): void {
    this.onStartCallback = callback;
  }

  onResult(callback: (result: VoiceResult) => void): void {
    this.onResultCallback = callback;
  }

  onError(callback: (error: string) => void): void {
    this.onErrorCallback = callback;
  }

  onEnd(callback: () => void): void {
    this.onEndCallback = callback;
  }
}

// Text-to-Speech Service
class WebSpeechTTSService implements TTSService {
  private synthesis: SpeechSynthesis | null = null;
  private currentUtterance: SpeechSynthesisUtterance | null = null;

  constructor() {
    if (typeof window !== 'undefined') {
      this.synthesis = window.speechSynthesis;
    }
  }

  isTTSSupported(): boolean {
    return this.synthesis !== null;
  }

  speak(text: string, language: string = 'en-US'): void {
    if (!this.synthesis) return;

    // Stop any current speech
    this.stop();

    this.currentUtterance = new SpeechSynthesisUtterance(text);
    this.currentUtterance.lang = language;
    this.currentUtterance.rate = 0.9;
    this.currentUtterance.pitch = 1;
    this.currentUtterance.volume = 1;

    this.synthesis.speak(this.currentUtterance);
  }

  stop(): void {
    if (this.synthesis) {
      this.synthesis.cancel();
    }
    this.currentUtterance = null;
  }

  isSpeaking(): boolean {
    return this.synthesis ? this.synthesis.speaking : false;
  }
}

// Language to Voice Mapping
export const LANGUAGE_VOICE_MAP: Record<string, string> = {
  'en': 'en-US',
  'hi': 'hi-IN',
  'hi-IN': 'hi-IN',
  'en-US': 'en-US',
  'en-GB': 'en-GB',
  'es': 'es-ES',
  'fr': 'fr-FR',
  'de': 'de-DE',
  'it': 'it-IT',
  'pt': 'pt-PT',
  'ru': 'ru-RU',
  'ja': 'ja-JP',
  'ko': 'ko-KR',
  'zh': 'zh-CN',
  'ar': 'ar-SA',
  'bn': 'bn-BD',
  'gu': 'gu-IN',
  'kn': 'kn-IN',
  'ml': 'ml-IN',
  'mr': 'mr-IN',
  'ne': 'ne-NP',
  'pa': 'pa-IN',
  'ta': 'ta-IN',
  'te': 'te-IN',
  'ur': 'ur-PK'
};

// Create service instances
export const voiceService = new WebSpeechVoiceService();
export const ttsService = new WebSpeechTTSService();

// Utility functions
export const getAvailableVoices = (): SpeechSynthesisVoice[] => {
  if (typeof window !== 'undefined' && window.speechSynthesis) {
    return window.speechSynthesis.getVoices();
  }
  return [];
};

export const getVoiceForLanguage = (language: string): SpeechSynthesisVoice | null => {
  const voices = getAvailableVoices();
  const targetLang = LANGUAGE_VOICE_MAP[language] || language;
  
  // Try to find exact match first
  let voice = voices.find(v => v.lang === targetLang);
  
  // If no exact match, try to find similar language
  if (!voice) {
    const langCode = targetLang.split('-')[0];
    voice = voices.find(v => v.lang.startsWith(langCode));
  }
  
  // If still no match, use default voice
  if (!voice) {
    voice = voices.find(v => v.default) || voices[0];
  }
  
  return voice || null;
};

export default {
  voiceService,
  ttsService,
  LANGUAGE_VOICE_MAP,
  getAvailableVoices,
  getVoiceForLanguage
};

