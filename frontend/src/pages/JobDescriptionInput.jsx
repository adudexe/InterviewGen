import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Briefcase, Loader2 } from 'lucide-react';

export default function JobDescriptionInput({ state, setState }) {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleParse = async (e) => {
    e.preventDefault();
    if (!state.jd.trim()) {
      setError('Please paste a Job Description.');
      return;
    }

    setLoading(true);
    setError('');
    
    try {
      // Endpoint to backend. Let's assume backend is running on port 8000
      const response = await axios.post('http://localhost:8000/parse-jd', {
        job_description: state.jd,
        difficulty: state.difficulty,
        num_questions: state.numQuestions || 5
      });

      setState(prev => ({
        ...prev,
        skills: response.data.skills_detected,
      }));
      
      navigate('/start');
    } catch (err) {
      console.error(err);
      setError('Failed to parse JD. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-2xl mx-auto animation-fade-in">
      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center p-4 bg-primary-500/10 rounded-full mb-4">
          <Briefcase className="w-8 h-8 text-primary-500" />
        </div>
        <h1 className="text-4xl font-bold mb-4 tracking-tight">Interview Prep AI</h1>
        <p className="text-slate-400 text-lg">Paste a job description to generate a tailored mock interview using RAG and LLMs.</p>
      </div>

      <div className="glass-card p-6 md:p-8">
        <form onSubmit={handleParse} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Job Description</label>
            <textarea
              className="input-field min-h-[200px] resize-y"
              placeholder="Paste the requirements, responsibilities, and qualifications here..."
              value={state.jd}
              onChange={(e) => setState({...state, jd: e.target.value})}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">Difficulty Level</label>
              <select 
                className="input-field appearance-none"
                value={state.difficulty}
                onChange={(e) => setState({...state, difficulty: e.target.value})}
              >
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">Number of Questions</label>
              <input 
                type="number"
                min="1"
                max="15"
                className="input-field"
                value={state.numQuestions || 5}
                onChange={(e) => setState({...state, numQuestions: parseInt(e.target.value) || 5})}
              />
            </div>
          </div>

          {error && <div className="p-3 bg-red-500/10 border border-red-500/50 rounded-lg text-red-500 text-sm text-center">{error}</div>}

          <button 
            type="submit" 
            disabled={loading || !state.jd.trim()}
            className="btn-primary w-full flex items-center justify-center gap-2"
          >
            {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : null}
            {loading ? 'Analyzing JD & Retrieving Topics...' : 'Parse Job Description'}
          </button>
        </form>
      </div>
    </div>
  );
}
