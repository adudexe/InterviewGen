import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Settings, Play, CheckCircle2 } from 'lucide-react';

export default function StartInterview({ state, setState }) {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  const startInterview = async () => {
    setLoading(true);
    try {
      const response = await axios.post('http://localhost:8000/start-interview', {
        job_description: state.jd,
        difficulty: state.difficulty,
        num_questions: state.numQuestions || 5
      });
      
      setState(prev => ({
        ...prev,
        questions: response.data.questions,
        results: []
      }));
      
      navigate('/interview');
    } catch (err) {
      console.error(err);
      alert('Failed to start interview.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-2xl mx-auto animation-fade-in">
      <div className="glass-card p-6 md:p-8">
        <div className="flex items-center gap-4 mb-6 pb-6 border-b border-dark-border">
          <div className="p-3 bg-primary-500/20 text-primary-500 rounded-lg">
            <Settings className="w-6 h-6 animate-[spin_4s_linear_infinite]" />
          </div>
          <div>
            <h2 className="text-2xl font-bold">Analysis Complete</h2>
            <p className="text-slate-400">We've extracted the core skills from the JD.</p>
          </div>
        </div>

        <div className="mb-8">
          <h3 className="text-lg font-semibold mb-4 text-slate-200">Skills Detected</h3>
          {state.skills.length > 0 ? (
            <div className="flex flex-wrap gap-2">
              {state.skills.map((skill, idx) => (
                <span key={idx} className="px-3 py-1.5 bg-slate-800 border border-slate-700 rounded-full text-sm font-medium flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-primary-500" />
                  {skill}
                </span>
              ))}
            </div>
          ) : (
            <div className="text-slate-500 text-sm italic">No specific skills detected or fallback used.</div>
          )}
        </div>

        <div className="bg-slate-900/50 p-6 rounded-xl border border-dark-border mb-8 text-center">
          <p className="text-slate-400 mb-2">We will prepare questions tailored to these topics</p>
          <div className="text-3xl font-bold text-white">Difficulty: <span className="text-primary-500 capitalize">{state.difficulty}</span></div>
        </div>

        <button 
          onClick={startInterview}
          disabled={loading}
          className="btn-primary w-full flex items-center justify-center gap-2 text-lg"
        >
          {loading ? 'Preparing Questions...' : (
            <>
              <Play className="w-5 h-5" /> Start Mock Interview
            </>
          )}
        </button>
      </div>
    </div>
  );
}
