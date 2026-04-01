import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Send, ChevronRight, Loader2, CheckCircle, XCircle } from 'lucide-react';

export default function InterviewSession({ state, setState }) {
  const navigate = useNavigate();
  const questions = state.questions || [];
  
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [evaluation, setEvaluation] = useState(null);

  if (questions.length === 0) {
    return (
      <div className="text-center p-8 glass-card">
        <h2 className="text-xl">No questions available.</h2>
        <button className="btn-secondary mt-4" onClick={() => navigate('/')}>Go Back</button>
      </div>
    );
  }

  const currentQ = questions[currentIndex];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!answer.trim()) return;

    setLoading(true);
    try {
      const res = await axios.post('http://localhost:8000/submit-answer', {
        question: currentQ.question,
        user_answer: answer,
        correct_answer: currentQ.correct_answer
      });
      
      const parsedScore = parseInt(res.data.score);
      
      setEvaluation({
        score: !isNaN(parsedScore) ? parsedScore : 0,
        feedback: res.data.feedback || "No feedback provided.",
        is_correct: res.data.is_correct || false,
        user_answer: answer,
        question: currentQ.question
      });
      
    } catch (err) {
      console.error(err);
      alert('Failed to evaluate answer');
    } finally {
      setLoading(false);
    }
  };

  const handleNext = () => {
    setState(prev => ({
      ...prev,
      results: [...prev.results, evaluation]
    }));
    
    setAnswer('');
    setEvaluation(null);

    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1);
    } else {
      navigate('/feedback');
    }
  };

  return (
    <div className="w-full max-w-3xl mx-auto animation-fade-in flex flex-col items-center">
      
      {/* Progress Track */}
      <div className="w-full flex items-center justify-between mb-8 px-4">
        {questions.map((_, idx) => (
          <div key={idx} className="flex-1 flex items-center">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold border-2 transition-colors duration-300
              ${idx < currentIndex ? 'bg-primary-500 border-primary-500 text-white' : 
                idx === currentIndex ? 'border-primary-500 text-primary-500 bg-primary-500/10' : 
                'border-slate-700 text-slate-500 bg-slate-800'}`}>
              {idx + 1}
            </div>
            {idx < questions.length - 1 && (
              <div className={`flex-1 h-1 mx-2 rounded-full transition-colors duration-300 ${idx < currentIndex ? 'bg-primary-500' : 'bg-slate-800'}`} />
            )}
          </div>
        ))}
      </div>

      <div className="glass-card p-6 md:p-8 w-full relative overflow-hidden">
        {/* Decorative corner blur */}
        <div className="absolute -top-10 -right-10 w-32 h-32 bg-primary-500/10 blur-3xl rounded-full"></div>

        <div className="mb-6">
          <span className="text-primary-500 font-semibold tracking-wider text-sm uppercase">Skill: {currentQ.skill}</span>
          <h2 className="text-2xl font-bold mt-2 text-white leading-snug">{currentQ.question}</h2>
        </div>

        {!evaluation ? (
          <form onSubmit={handleSubmit} className="space-y-4">
            <textarea
              className="input-field min-h-[150px] resize-y text-lg"
              placeholder="Type your answer here..."
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              autoFocus
            />
            <div className="flex justify-end pt-4">
              <button 
                type="submit" 
                disabled={loading || !answer.trim()}
                className="btn-primary flex items-center gap-2"
              >
                {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
                {loading ? 'Evaluating...' : 'Submit Answer'}
              </button>
            </div>
          </form>
        ) : (
          <div className="space-y-6 animation-fade-in border-t border-dark-border pt-6">
            <div className={`p-4 rounded-xl flex items-start gap-4 ${evaluation.is_correct ? 'bg-green-500/10 border border-green-500/20 text-green-400' : 'bg-orange-500/10 border border-orange-500/20 text-orange-400'}`}>
              <div className="mt-1">
                {evaluation.is_correct ? <CheckCircle className="w-6 h-6" /> : <XCircle className="w-6 h-6" />}
              </div>
              <div>
                <h3 className="font-bold text-lg mb-1">
                  {evaluation.is_correct ? 'Good Answer!' : 'Needs Improvement'}
                </h3>
                <p className="opacity-90 leading-relaxed text-slate-300">{evaluation.feedback}</p>
                <div className="mt-3 font-semibold badge bg-dark-bg px-3 py-1 rounded inline-block text-white border border-slate-700">
                  Score: {evaluation.score}/10
                </div>
              </div>
            </div>

            <div className="p-4 bg-slate-900 rounded-xl border border-dark-border">
              <span className="text-xs text-slate-500 font-semibold uppercase tracking-wider block mb-2">Ideal Answer Concept</span>
              <p className="text-slate-300 italic">"{currentQ.correct_answer}"</p>
            </div>

            <div className="flex justify-end pt-4">
              <button 
                onClick={handleNext}
                className="btn-primary flex items-center gap-2"
              >
                {currentIndex < questions.length - 1 ? 'Next Question' : 'Finish Interview'}
                <ChevronRight className="w-5 h-5" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
