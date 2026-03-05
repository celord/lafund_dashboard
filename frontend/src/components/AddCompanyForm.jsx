import React, { useState } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

function AddCompanyForm({ onCompanyAdded }) {
  const [name, setName] = useState('');
  const [website, setWebsite] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim()) {
      alert('Please enter a company name');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE}/companies/`, null, {
        params: { name, website: website || undefined }
      });
      setName('');
      setWebsite('');
      onCompanyAdded(response.data);
    } catch (error) {
      console.error('Error adding company:', error);
      alert('Failed to add company');
    }
    setLoading(false);
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow mb-6">
      <h2 className="text-xl font-bold mb-4">Add Company</h2>
      <div className="space-y-4">
        <input
          type="text"
          placeholder="Company Name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="w-full px-4 py-2 border rounded"
          disabled={loading}
        />
        <input
          type="url"
          placeholder="Website (optional)"
          value={website}
          onChange={(e) => setWebsite(e.target.value)}
          className="w-full px-4 py-2 border rounded"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600 disabled:bg-gray-400"
        >
          {loading ? 'Adding...' : 'Add Company'}
        </button>
      </div>
    </form>
  );
}

export default AddCompanyForm;
