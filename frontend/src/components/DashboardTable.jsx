import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

function DashboardTable() {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedCompany, setSelectedCompany] = useState(null);

  useEffect(() => {
    fetchCompanies();
  }, []);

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

  const generateDMDraft = async (company) => {
    try {
      const response = await axios.post(`${API_BASE}/drafts/generate`, {
        company_id: company.id,
        recipient_handle: '@founder',
        performance_context: {
          company_name: company.name,
          likes: Math.floor(Math.random() * 100),
          views: Math.floor(Math.random() * 1000),
          amount_raised: 2000000
        }
      });
      alert('DM Draft:\n\n' + response.data.draft_message);
    } catch (error) {
      console.error('Error generating draft:', error);
    }
  };

  return (
    <div className="w-full">
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-2xl font-bold mb-4">Companies Dashboard</h2>
        
        {loading ? (
          <p>Loading companies...</p>
        ) : companies.length === 0 ? (
          <p className="text-gray-500">No companies added yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full border-collapse border border-gray-300">
              <thead className="bg-gray-100">
                <tr>
                  <th className="border border-gray-300 px-4 py-2 text-left">Company</th>
                  <th className="border border-gray-300 px-4 py-2 text-left">Status</th>
                  <th className="border border-gray-300 px-4 py-2 text-left">Actions</th>
                </tr>
              </thead>
              <tbody>
                {companies.map((company) => (
                  <tr key={company.id} className="hover:bg-gray-50">
                    <td className="border border-gray-300 px-4 py-2">{company.name}</td>
                    <td className="border border-gray-300 px-4 py-2">{company.status}</td>
                    <td className="border border-gray-300 px-4 py-2 space-x-2">
                      <button
                        onClick={() => generateDMDraft(company)}
                        className="bg-blue-500 text-white px-3 py-1 rounded hover:bg-blue-600"
                      >
                        Draft DM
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
