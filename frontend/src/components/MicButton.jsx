import { Mic, MicOff, Loader2 } from 'lucide-react';

export default function MicButton({ isRecording, pipelineState, duration, onClick, sttConfigured }) {
  const isProcessing = ['Processing', 'Transcribing', 'Searching', 'Generating'].includes(pipelineState);

  const formatTime = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;

  return (
    <div className="flex flex-col items-center gap-4">
      <div className="relative">
        {isRecording && (
          <>
            <div className="absolute inset-0 rounded-full recording-ring bg-red-500/20" style={{ width: 96, height: 96, margin: 'auto', top: 0, bottom: 0, left: 0, right: 0 }} />
            <div className="absolute inset-0 rounded-full recording-ring bg-red-500/10" style={{ width: 96, height: 96, margin: 'auto', top: 0, bottom: 0, left: 0, right: 0, animationDelay: '0.5s' }} />
          </>
        )}
        <button
          onClick={onClick}
          disabled={isProcessing}
          className={`relative w-20 h-20 rounded-full flex items-center justify-center transition-all duration-300 ${
            isRecording
              ? 'bg-red-500 hover:bg-red-600 scale-110'
              : isProcessing
              ? 'bg-vox-card border-2 border-vox-accent/50 cursor-wait'
              : 'bg-gradient-to-br from-cyan-500 to-purple-600 hover:scale-105 mic-pulse'
          }`}
        >
          {isProcessing ? (
            <Loader2 size={28} className="text-vox-accent animate-spin" />
          ) : isRecording ? (
            <MicOff size={28} className="text-white" />
          ) : (
            <Mic size={28} className="text-white" />
          )}
        </button>
      </div>

      {isRecording && (
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1">
            {[0, 1, 2, 3, 4].map(i => (
              <div key={i} className="w-1 bg-red-400 rounded-full wave-bar" style={{ animationDelay: `${i * 0.12}s`, minHeight: 8 }} />
            ))}
          </div>
          <span className="text-red-400 text-sm font-mono">{formatTime(duration)}</span>
          <span className="w-2 h-2 rounded-full bg-red-500 animate-pulse" />
        </div>
      )}

      <p className="text-xs text-gray-500">
        {isRecording ? 'Click to stop recording' :
         isProcessing ? pipelineState + '...' :
         pipelineState === 'Complete' ? 'Click mic for new question' :
         pipelineState === 'Error' ? 'Click mic to try again' :
         sttConfigured ? 'Click to start recording' : 'STT not configured — use text input below'}
      </p>
    </div>
  );
}
