import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

function DashboardTable({ refreshTrigger }) {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedCompany, setSelectedCompany] = useState(null);
  const [enriching, setEnriching] = useState(null);
  const [draftMessage, setDraftMessage] = useState(null);

  useEffect(() => {
    fetchCompanies();
  }, [refreshTrigger]);

  const fetchCompanies = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE}/companies/`);
      setCompanies(response.data.items || []);
    } catch (error) {
      console.error('Error fetching companies:', error);
    }
    setLoading(false);
  };

  const enrichSocialMetrics = async (company) => {
    setEnriching(company.id);
    try {
      const response = await axios.post(`${API_BASE}/companies/${company.id}/enrich-social`);
      const updated = { ...company, ...response.data.metrics };
      setCompanies(companies.map(c => c.id === company.id ? updated : c));
      alert('Social metrics enriched! Check the company details.');
    } catch (error) {
      console.error('Error enriching metrics:', error);
      alert('Failed to enrich social metrics. Make sure your API keys are configured.');
    }
    setEnriching(null);
  };

  const enrichFundraising = async (company) => {
    setEnriching(company.id);
    try {
      const response = await axios.post(`${API_BASE}/companies/${company.id}/enrich-fundraising`);
      const updated = { ...company, fundraising: response.data.data };
      setCompanies(companies.map(c => c.id === company.id ? updated : c));
      alert('Fundraising data enriched!');
    } catch (error) {
      console.error('Error enriching fundraising:', error);
      alert('Failed to enrich fundraising data.');
    }
    setEnriching(null);
  };

  const generateDMDraft = async (company) => {
    try {
      const likes = Math.floor(Math.random() * 150);
      const views = Math.floor(Math.random() * 2000);
      
      const response = await axios.post(`${API_BASE}/drafts/generate`, {
        company_id: company.id,
        recipient_handle: '@founder',
        performance_context: {
          company_name: company.name,
          likes: likes,
          views: views,
          amount_raised: 2500000,
          product_name: 'their product'
        }
      });
      
      setDraftMessage(response.data);
      setSelectedCompany(company);
    } catch (error) {
      console.error('Error generating draft:', error);
      alert('Failed to generate DM draft');
    }
  };

  if (draftMessage) {
    return (
      <div className="w-full">
        <div className="bg-white p-6 rounded-lg shadow">
          <button 
            onClick={() => setDraftMessage(null)}
            className="mb-4 bg-gray-300 text-gray-800 px-4 py-2 rounded hover:bg-gray-400"
          >
            ← Back to Dashboard
          </button>
          
          <h2 className="text-2xl font-bold mb-4">DM Draft for {selectedCompany?.name}</h2>
          
          <div className="bg-gray-50 p-6 rounded border-l-4 border-blue-500 mb-6">
            <p className="whitespace-pre-wrap text-gray-800 font-mono">{draftMessage.draft_message}</p>
          </div>
          
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <h3 className="font-bold mb-2">Performance Metrics</h3>
              <ul className="text-sm space-y-1 text-gray-600">
                <li>Likes: {draftMessage.performance_metrics.likes}</li>
                <li>Views: {draftMessage.performance_metrics.views}</li>
                <li>Amount Raised: ${draftMessage.performance_metrics.amount_raised?.toLocaleString()}</li>
              </ul>
            </div>
            
            <div>
              <h3 className="font-bold mb-2">Actions</h3>
              <button 
                onClick={() => {
                  navigator.clipboard.writeText(draftMessage.draft_message);
                  alert('Draft copied to clipboard!');
                }}
                className="w-full bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 mb-2"
              >
                Copy to Clipboard
              </button>
              <button 
                className="w-full bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600"
                onClick={() => alert('In production, this would send the DM via Twitter API')}
              >
                Send DM (Demo)
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full">
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-2xl font-bold mb-4">Companies Dashboard</h2>
        
        {loading ? (
          <p className="text-gray-500">Loading companies...</p>
        ) : companies.length === 0 ? (
          <p className="text-gray-500">No companies added yet. Add one above to get started!</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full border-collapse border border-gray-300">
              <thead className="bg-gray-100">
                <tr>
                  <th className="border border-gray-300 px-4 py-2 text-left">Company</th>
                  <th className="border border-gray-300 px-4 py-2 text-left">Status</th>
                  <th className="border border-gray-300 px-4 py-2 text-left">Social Engagement</th>
                  <th className="border border-gray-300 px-4 py-2 text-left">Actions</th>
                </tr>
              </thead>
              <tbody>
                {companies.map((company) => (
                  <tr key={company.id} className="hover:bg-gray-50">
                    <td className="border border-gray-300 px-4 py-2 font-semibold">{company.name}</td>
                    <td className="border border-gray-300 px-4 py-2">
                      <span className={`px-2 py-1 rounded text-sm ${
                        company.status === 'enriched' 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {company.status}
                      </span>
                    </td>
                    <td className="border border-gray-300 px-4 py-2 text-sm">
                      {company.social_metrics?.twitter ? (
                        <div className="space-y-1">
                          <div>Tweets found: {company.social_metrics.twitter.videos_found || 0}</div>
                        </div>
                      ) : (
                        <span className="text-gray-400">Not enriched</span>
                      )}
                    </td>
                    <td className="border border-gray-300 px-4 py-2 space-x-2">
                      <button
                        onClick={() => enrichSocialMetrics(company)}
                        disabled={enriching === company.id}
                        className="bg-blue-500 text-white px-3 py-1 rounded hover:bg-blue-600 disabled:bg-gray-400 text-sm"
                      >
                        {enriching === company.id ? 'Enriching...' : 'Social'}
                      </button>
                      <button
                        onClick={() => enrichFundraising(company)}
                        disabled={enriching === company.id}
                        className="bg-purple-500 text-white px-3 py-1 rounded hover:bg-purple-600 disabled:bg-gray-400 text-sm"
                      >
                        {enriching === company.id ? 'Enriching...' : 'Funding'}
                      </button>
                      <button
                        onClick={() => generateDMDraft(company)}
                        className="bg-green-500 text-white px-3 py-1 rounded hover:bg-green-600 text-sm"
                      >
                        DM Draft
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default DashboardTable;
