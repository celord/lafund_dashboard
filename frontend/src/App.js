import React, { useState } from 'react';
import AddCompanyForm from './components/AddCompanyForm';
import DashboardTable from './components/DashboardTable';
import './App.css';

function App() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleCompanyAdded = () => {
    setRefreshTrigger(prev => prev + 1);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">LaFund Dashboard</h1>
          <p className="text-gray-600">Track startup fundraises and engagement metrics across X, LinkedIn, and more</p>
        </div>

        <div className="grid grid-cols-1 gap-6">
          <AddCompanyForm onCompanyAdded={handleCompanyAdded} />
          <DashboardTable key={refreshTrigger} />
        </div>

        <div className="mt-12 bg-white p-6 rounded-lg shadow">
          <h2 className="text-xl font-bold mb-4">Features</h2>
          <ul className="space-y-2 text-gray-700">
            <li>✓ Track fundraising announcements from Crunchbase, YCombinator, and more</li>
            <li>✓ Monitor social media engagement (X and LinkedIn)</li>
            <li>✓ Enrich company data with founder contact information</li>
            <li>✓ Generate personalized outreach DMs for underperforming launches</li>
            <li>✓ View comprehensive metrics in one dashboard</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default App;
