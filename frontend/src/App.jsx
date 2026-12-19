import React, { useState } from 'react';
import Home from './pages/Home.jsx';
import Workspace from './pages/Workspace.jsx';

export default function App() {
  const [activeProject, setActiveProject] = useState(null);
  return activeProject ? (
    <Workspace project={activeProject} onBack={() => setActiveProject(null)} />
  ) : (
    <Home onOpenProject={setActiveProject} />
  );
}
