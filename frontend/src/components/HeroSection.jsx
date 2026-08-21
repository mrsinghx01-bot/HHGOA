export default function HeroSection() {
  return (
    <div className="text-center pt-4 pb-2">
      <h2 className="text-3xl sm:text-4xl font-bold mb-2">
        Ask your knowledge base.{' '}
        <span className="gradient-text">Just speak.</span>
      </h2>
      <p className="text-gray-400 text-sm max-w-lg mx-auto">
        Voice-enabled retrieval-augmented generation powered by MSMARCO-XI.
        Speak or type your question — get grounded, source-backed answers instantly.
      </p>
    </div>
  );
}
