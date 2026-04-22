/**
 * Overwatch Voice Intelligence Engine
 * Handles synthetic military briefings using Web Speech API
 */

class VoiceEngine {
  constructor() {
    this.synth = window.speechSynthesis;
    this.enabled = false;
    this.voices = [];
    
    // In many browsers, we need to wait for voices to load
    if (this.synth.onvoiceschanged !== undefined) {
      this.synth.onvoiceschanged = () => {
        this.voices = this.synth.getVoices();
      };
    } else {
      this.voices = this.synth.getVoices();
    }
  }

  toggle(state) {
    this.enabled = state;
    if (state) {
      this.speak("Voice intelligence active. Oracle online.");
    }
  }

  speak(text) {
    if (!this.enabled || !text) return;

    // Stop any current speech
    this.synth.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    
    // Try to find a professional sounding voice (natural/male/authoritative)
    // Preference: Google UK English Male, Samantha, or Daniel
    const preferredVoice = this.voices.find(v => 
        v.name.includes('Male') || 
        v.name.includes('Daniel') || 
        v.name.includes('Google UK English')
    );
    
    if (preferredVoice) utterance.voice = preferredVoice;

    utterance.pitch = 0.8; // Deep authoritative tone
    utterance.rate = 0.95;  // Deliberate military pace
    utterance.volume = 0.8;

    this.synth.speak(utterance);
  }

  announceDetection(count, region) {
    const message = `Alert. ${count} anomalies localized in ${region}. Strategic assessment follows. Review and escalate immediately.`;
    this.speak(message);
  }

  announceEscalation(area) {
    const message = `Operational Alert. Commander has escalated high-confidence threat in ${area}. Tactical units standby for deployment.`;
    this.speak(message);
  }
}

export default new VoiceEngine();
