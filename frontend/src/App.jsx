import { useState, useEffect } from 'react';
import Header from './components/Header';
import HeroSection from './components/HeroSection';
import MicButton from './components/MicButton';
import QueryInput from './components/QueryInput';
import AnswerCard from './components/AnswerCard';
import SourcesPanel from './components/SourcesPanel';
import LatencyPanel from './components/LatencyPanel';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import { getConfigStatus, queryRAG, transcribeAudio } from './services/api';
import { useAudioRecorder } from './hooks/useAudioRecorder';

const STATES = {
  READY: 'Ready',
  LISTENING: 'Listening',
  PROCESSING: 'Processing',
  TRANSCRIBING: 'Transcribing',
  SEARCHING: 'Searching',
  GENERATING: 'Generating',
  COMPLETE: 'Complete',
  ERROR: 'Error',
};

export default function App() {
  const [page, setPage] = useState('main');
  const [status, setStatus] = useState(null);
  const [pipelineState, setPipelineState] = useState(STATES.READY);
  const [query, setQuery] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [transcript, setTranscript] = useState('');
  const { isRecording, duration, startRecording, stopRecording } = useAudioRecorder();

  useEffect(() => {
    getConfigStatus().then(setStatus).catch(() => setStatus({ demo_mode: true, index_ready: false }));
  }, []);

  const handleMicClick = async () => {
    if (isRecording) {
      setPipelineState(STATES.PROCESSING);
      try {
        const blob = await stopRecording();
        if (!blob) return;
        setPipelineState(STATES.TRANSCRIBING);
        const sttResult = await transcribeAudio(blob);
        const text = sttResult.text;
        setTranscript(text);
        setQuery(text);
        await runQuery(text);
      } catch (err) {
        setError(err.message);
        setPipelineState(STATES.ERROR);
      }
    } else {
      setError('');
      setResult(null);
      setTranscript('');
      try {
        await startRecording();
        setPipelineState(STATES.LISTENING);
      } catch (err) {
        setError(err.message);
        setPipelineState(STATES.ERROR);
      }
    }
  };

  const runQuery = async (text) => {
    if (!text || !text.trim()) { setError('Please enter a question'); return; }
    setError('');
    setPipelineState(STATES.SEARCHING);
    try {
      setPipelineState(STATES.GENERATING);
      const res = await queryRAG(text.trim());
      setResult(res);
      setPipelineState(STATES.COMPLETE);
    } catch (err) {
      setError(err.message);
      setPipelineState(STATES.ERROR);
    }
  };

  const handleTextSubmit = () => {
    setTranscript(query);
    runQuery(query);
  };

  const handleReset = () => {
    setPipelineState(STATES.READY);
    setResult(null);
    setError('');
    setQuery('');
    setTranscript('');
  };

  if (page === 'analytics') {
    return (
      <div className="min-h-screen bg-vox-bg">
        <Header status={status} page={page} setPage={setPage} />
        <AnalyticsDashboard onBack={() => setPage('main')} />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-vox-bg">
      <Header status={status} page={page} setPage={setPage} />

      <main className="max-w-5xl mx-auto px-4 py-8 space-y-6">
        {status?.demo_mode && (
          <div className="glass-card p-3 text-center border-yellow-500/30 bg-yellow-500/5">
            <span className="text-yellow-400 text-sm font-medium">⚡ Demo Mode</span>
            <span className="text-gray-400 text-sm ml-2">Configure LLM_API_KEY in .env for live mode</span>
          </div>
        )}

        {!status?.index_ready && (
          <div className="glass-card p-3 text-center border-red-500/30 bg-red-500/5">
            <span className="text-red-400 text-sm font-medium">⚠ Index Not Loaded</span>
            <span className="text-gray-400 text-sm ml-2">Run: python scripts/download_dataset.py && python scripts/build_index.py</span>
          </div>
        )}

        <HeroSection />

        <div className="glass-card p-8">
          <MicButton
            isRecording={isRecording}
            pipelineState={pipelineState}
            duration={duration}
            onClick={handleMicClick}
            sttConfigured={status?.stt_configured}
          />

          {transcript && (
            <div className="mt-4 p-3 rounded-lg bg-vox-bg/60 border border-vox-border">
              <p className="text-xs text-gray-500 mb-1">Transcript</p>
              <p className="text-gray-200 text-sm">{transcript}</p>
            </div>
          )}

          <QueryInput
            query={query}
            setQuery={setQuery}
            onSubmit={handleTextSubmit}
            disabled={pipelineState === STATES.GENERATING || pipelineState === STATES.SEARCHING}
          />
        </div>

        {error && (
          <div className="glass-card p-4 border-red-500/30 bg-red-500/5">
            <p className="text-red-400 text-sm">{error}</p>
            <button onClick={handleReset} className="text-xs text-gray-400 mt-2 hover:text-white transition">Try again</button>
          </div>
        )}

        {result && (
          <>
            <AnswerCard result={result} />
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <SourcesPanel sources={result.sources} />
              <LatencyPanel latency={result.latency} guardrails={result.guardrails} />
            </div>
            <div className="text-center">
              <button onClick={handleReset} className="px-6 py-2 rounded-lg bg-vox-accent/20 text-vox-accent hover:bg-vox-accent/30 transition text-sm font-medium">
                Ask Another Question
              </button>
            </div>
          </>
        )}
      </main>
    </div>
  );
}
