const API_BASE = 'http://127.0.0.1:5000';

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export const sendChat = async (messages: ChatMessage[]): Promise<string> => {
  try {
    console.log('Sending chat request to:', `${API_BASE}/api/chat`);
    console.log('Messages:', messages);
    
    const res = await fetch(`${API_BASE}/api/chat`, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      },
      body: JSON.stringify({ messages })
    });
    
    console.log('Response status:', res.status);
    console.log('Response headers:', res.headers);
    
    if (!res.ok) {
      const text = await res.text();
      console.error('Response error:', text);
      throw new Error(`Server error: ${res.status} - ${text}`);
    }
    
    const data = await res.json();
    console.log('Response data:', data);
    
    if (!data.success) {
      throw new Error(data.error || 'Chat request failed');
    }
    
    return data.reply as string;
  } catch (error) {
    console.error('Chat service error:', error);
    throw error;
  }
};


