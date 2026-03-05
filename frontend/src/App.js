import React, { useState, useCallback } from 'react';
import AddCompanyForm from './components/AddCompanyForm';
import DashboardTable from './components/DashboardTable';
import './App.css';

function App() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleCompanyAdded = useCallback(() => {
    setRefreshTrigger(prev => prev + 1);
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-4 sm:p-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl sm:text-5xl font-bold text-gray-800 mb-2">LaFund Dashboard</h1>
          <p className="text-lg text-gray-600">Track startup fundraises and engagement metrics across X, LinkedIn, and more</p>
        </div>

        <div className="grid grid-cols-1 gap-6">
          <AddCompanyForm onCompanyAdded={handleCompanyAdded} />
          <DashboardTable key={refreshTrigger} refreshTrigger={refreshTrigger} />
        </div>

        <div className="mt-12 bg-white p-6 sm:p-8 rounded-lg shadow">
          <h2 className="text-2xl font-bold mb-4 text-gray-800">How It Works</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="border-l-4 border-blue-500 pl-4">
              <h3 className="font-bold mb-2">1. Add Company</h3>
              <p className="text-sm text-gray-600">Enter a company name or domain to start tracking</p>
            </div>
            <div className="border-l-4 border-purple-500 pl-4">
              <h3 className="font-bold mb-2">2. Enrich Data</h3>
              <p className="text-sm text-gray-600">Click "Social" and "Funding" buttons to pull data from APIs</p>
            </div>
            <div className="border-l-4 border-green-500 pl-4">
              <h3 className="font-bold mb-2">3. View Metrics</h3>
              <p className="text-sm text-gray-600">See engagement, fundraising, and contact information in one place</p>
            </div>
            <div className="border-l-4 border-orange-500 pl-4">
              <h3 className="font-bold mb-2">4. Generate Outreach</h3>
              <p className="text-sm text-gray-600">Create personalized DMs for underperforming launches</p>
            </div>
          </div>
        </div>

        <div className="mt-8 bg-white p-6 sm:p-8 rounded-lg shadow">
          <h2 className="text-2xl font-bold mb-4 text-gray-800">Features</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="flex items-start space-x-3">
              <span className="text-xl">✓</span>
              <span className="text-gray-700">Track fundraising announcements from Crunchbase, Y Combinator, and more</span>
            </div>
            <div className="flex items-start space-x-3">
              <span className="text-xl">✓</span>
              <span className="text-gray-700">Monitor social media engagement (X/Twitter and LinkedIn)</span>
            </div>
            <div className="flex items-start space-x-3">
              <span className="text-xl">✓</span>
              <span className="text-gray-700">Enrich company data with founder contact information (email, phone, LinkedIn, X)</span>
            </div>
            <div className="flex items-start space-x-3">
              <span className="text-xl">✓</span>
              <span className="text-gray-700">Generate personalized outreach DMs for underperforming launches</span>
            </div>
            <div className="flex items-start space-x-3">
              <span className="text-xl">✓</span>
              <span className="text-gray-700">View comprehensive metrics in one dashboard</span>
            </div>
            <div className="flex items-start space-x-3">
              <span className="text-xl">✓</span>
              <span className="text-gray-700">Built with dev containers for easy local development</span>
            </div>
          </div>
        </div>

        <div className="mt-8 bg-indigo-50 p-6 rounded-lg border border-indigo-200">
          <h3 className="font-bold text-indigo-900 mb-2">Getting Started</h3>
          <p className="text-sm text-indigo-800 mb-3">
            To use all features, configure your API keys in the <code className="bg-white px-2 py-1 rounded">.env</code> file:
          </p>
          <ul className="text-sm text-indigo-800 space-y-1 mb-3">
            <li>• <strong>Twitter/X API:</strong> Set TWITTER_BEARER_TOKEN for social engagement tracking</li>
            <li>• <strong>Crunchbase API:</strong> Set CRUNCHBASE_API_KEY for fundraising data</li>
            <li>• <strong>Apollo.io API:</strong> Set APOLLO_API_KEY for contact enrichment</li>
          </ul>
          <p className="text-xs text-indigo-700">Without API keys, the app will use demo/mock data for demonstration purposes.</p>
        </div>
      </div>
    </div>
  );
}

export default App;
