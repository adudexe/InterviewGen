import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, useNavigate } from 'react-router-dom';
import JobDescriptionInput from './pages/JobDescriptionInput';
import StartInterview from './pages/StartInterview';
import InterviewSession from './pages/InterviewSession';
import Feedback from './pages/Feedback';

function AppContent() {
  const [interviewState, setInterviewState] = useState({
    jd: '',
    difficulty: 'medium',
    skills: [],
    questions: [],
    results: []
  });

  return (
    <div className="min-h-screen relative overflow-hidden flex flex-col">
      {/* Dynamic Background Effects */}
      <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] rounded-full bg-primary-500/20 blur-[120px] pointer-events-none"></div>
      <div className="absolute bottom-[-20%] right-[-10%] w-[50%] h-[50%] rounded-full bg-blue-500/10 blur-[120px] pointer-events-none"></div>
      
      <main className="flex-1 w-full max-w-5xl mx-auto p-4 md:p-8 flex flex-col justify-center relative z-10">
        <Routes>
          <Route path="/" element={<JobDescriptionInput state={interviewState} setState={setInterviewState} />} />
          <Route path="/start" element={<StartInterview state={interviewState} setState={setInterviewState} />} />
          <Route path="/interview" element={<InterviewSession state={interviewState} setState={setInterviewState} />} />
          <Route path="/feedback" element={<Feedback state={interviewState} />} />
        </Routes>
      </main>
    </div>
  );
}

function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;
