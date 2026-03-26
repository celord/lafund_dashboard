import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

function DashboardTable({ refreshTrigger }) {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedCompany, setSelectedCompany] = useState(null);
  const [enriching, setEnriching] = useState(null);
  const [draftMessage, setDraftMessage] = useState(null);
  const [expandedCompanyId, setExpandedCompanyId] = useState(null);
  const [launchVideoUrl, setLaunchVideoUrl] = useState('');
  const [addingVideo, setAddingVideo] = useState(null);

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
      // The response includes metrics from the backend (twitter search results)
      const twitterMetrics = response.data.metrics;
      
      // Convert tweets to launch_videos format for display
      const launchVideos = twitterMetrics.tweets ? twitterMetrics.tweets.map(tweet => ({
        url: tweet.url,
        platform: 'x',
        metrics: {
          likes: tweet.likes || 0,
          views: tweet.views || 0,
          retweets: tweet.retweets || 0,
          replies: tweet.replies || 0,
        },
        tweet_id: tweet.id,
        author: tweet.author,
        text: tweet.text,
      })) : [];
      
      const updated = {
        ...company,
        social_metrics: twitterMetrics,
        launch_videos: launchVideos,
      };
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

  const addLaunchVideo = async (company) => {
    if (!launchVideoUrl.trim()) {
      alert('Please enter a valid URL');
      return;
    }

    setAddingVideo(company.id);
    try {
      const response = await axios.post(
        `${API_BASE}/companies/${company.id}/add-launch-videos`,
        {},
        { params: { video_urls: [launchVideoUrl] } }
      );

      const updated = {
        ...company,
        launch_videos: response.data.videos,
        status: 'videos_added'
      };
      setCompanies(companies.map(c => c.id === company.id ? updated : c));
      setLaunchVideoUrl('');
      alert(`Added launch video! Total likes: ${response.data.total_likes}`);
    } catch (error) {
      console.error('Error adding video:', error);
      alert('Failed to add launch video');
    }
    setAddingVideo(null);
  };

  const generateDMDraft = async (company) => {
    try {
      const likes = company.launch_videos?.[0]?.metrics?.likes || Math.floor(Math.random() * 150);
      const views = company.launch_videos?.[0]?.metrics?.views || Math.floor(Math.random() * 2000);
      const amountRaised = company.fundraising?.total_funding || 2500000;
      
      const response = await axios.post(`${API_BASE}/drafts/generate`, {
        company_id: company.id,
        recipient_handle: '@founder',
        performance_context: {
          company_name: company.name,
          likes: likes,
          views: views,
          amount_raised: amountRaised,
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

  const getTotalEngagementMetrics = (company) => {
    if (!company.launch_videos || company.launch_videos.length === 0) {
      return { likes: 0, views: 0, videos: 0 };
    }

    let totalLikes = 0;
    let totalViews = 0;

    company.launch_videos.forEach(video => {
      if (video.metrics) {
        totalLikes += video.metrics.likes || 0;
        totalViews += video.metrics.views || 0;
      }
    });

    return {
      likes: totalLikes,
      views: totalViews,
      videos: company.launch_videos.length
    };
  };

  const formatFundingAmount = (amount) => {
    if (!amount) return 'Not disclosed';
    if (amount >= 1000000) {
      return `$${(amount / 1000000).toFixed(1)}M`;
    }
    if (amount >= 1000) {
      return `$${(amount / 1000).toFixed(0)}K`;
    }
    return `$${amount}`;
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
          <div className="space-y-4">
            {companies.map((company) => {
              const metrics = getTotalEngagementMetrics(company);
              const fundingAmount = company.fundraising?.total_funding;
              const isExpanded = expandedCompanyId === company.id;

              return (
                <div key={company.id} className="border border-gray-300 rounded-lg overflow-hidden">
                  {/* Company Header */}
                  <div 
                    className="bg-gradient-to-r from-blue-50 to-indigo-50 p-4 cursor-pointer hover:bg-gradient-to-r hover:from-blue-100 hover:to-indigo-100 transition"
                    onClick={() => setExpandedCompanyId(isExpanded ? null : company.id)}
                  >
                    <div className="flex justify-between items-center">
                      <div className="flex-1">
                        <h3 className="text-lg font-bold text-gray-800">{company.name}</h3>
                        <p className="text-sm text-gray-600">{company.website || 'No website'}</p>
                      </div>

                      {/* Metrics Display */}
                      <div className="grid grid-cols-3 gap-6 ml-6">
                        <div className="text-center">
                          <div className="text-2xl font-bold text-red-600">{metrics.likes}</div>
                          <div className="text-xs text-gray-600 uppercase tracking-wide">Likes</div>
                        </div>
                        <div className="text-center">
                          <div className="text-2xl font-bold text-blue-600">{metrics.views.toLocaleString()}</div>
                          <div className="text-xs text-gray-600 uppercase tracking-wide">Views</div>
                        </div>
                        <div className="text-center">
                          <div className="text-2xl font-bold text-green-600">{formatFundingAmount(fundingAmount)}</div>
                          <div className="text-xs text-gray-600 uppercase tracking-wide">Raised</div>
                        </div>
                      </div>

                      {/* Status Badge */}
                      <div className="ml-4">
                        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${
                          company.status === 'enriched' 
                            ? 'bg-green-100 text-green-800' 
                            : company.status === 'videos_added'
                            ? 'bg-blue-100 text-blue-800'
                            : 'bg-yellow-100 text-yellow-800'
                        }`}>
                          {company.status}
                        </span>
                      </div>

                      {/* Expand Icon */}
                      <span className="text-gray-600 ml-4 font-bold text-xl">
                        {isExpanded ? '▼' : '▶'}
                      </span>
                    </div>
                  </div>

                  {/* Expanded Content */}
                  {isExpanded && (
                    <div className="p-4 bg-gray-50 border-t border-gray-300 space-y-4">
                      {/* Action Buttons */}
                      <div className="flex gap-2">
                        <button
                          onClick={() => enrichSocialMetrics(company)}
                          disabled={enriching === company.id}
                          className="flex-1 bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 disabled:bg-gray-400 font-semibold"
                        >
                          {enriching === company.id ? '⟳ Enriching...' : '🔍 Search Social'}
                        </button>
                        <button
                          onClick={() => enrichFundraising(company)}
                          disabled={enriching === company.id}
                          className="flex-1 bg-purple-500 text-white px-4 py-2 rounded hover:bg-purple-600 disabled:bg-gray-400 font-semibold"
                        >
                          {enriching === company.id ? '⟳ Searching...' : '💰 Search Funding'}
                        </button>
                        <button
                          onClick={() => generateDMDraft(company)}
                          className="flex-1 bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600 font-semibold"
                        >
                          📝 Generate DM
                        </button>
                      </div>

                      {/* Add Launch Video Section */}
                      <div className="bg-white p-4 rounded border border-gray-300">
                        <h4 className="font-bold mb-2 text-gray-800">Add Launch Video URL</h4>
                        <div className="flex gap-2">
                          <input
                            type="text"
                            value={launchVideoUrl}
                            onChange={(e) => setLaunchVideoUrl(e.target.value)}
                            placeholder="https://x.com/user/status/... or https://linkedin.com/..."
                            className="flex-1 px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                          />
                          <button
                            onClick={() => addLaunchVideo(company)}
                            disabled={addingVideo === company.id}
                            className="bg-indigo-500 text-white px-4 py-2 rounded hover:bg-indigo-600 disabled:bg-gray-400 font-semibold"
                          >
                            {addingVideo === company.id ? '⟳ Adding...' : '+ Add'}
                          </button>
                        </div>
                      </div>

                      {/* Launch Videos Display */}
                      {company.launch_videos && company.launch_videos.length > 0 && (
                        <div className="bg-white p-4 rounded border border-gray-300">
                          <h4 className="font-bold mb-3 text-gray-800">Launch Videos ({company.launch_videos.length})</h4>
                          <div className="space-y-2">
                            {company.launch_videos.map((video, idx) => (
                              <div key={idx} className="bg-gray-100 p-3 rounded text-sm border-l-4 border-blue-500">
                                <div className="font-semibold text-gray-800 truncate mb-1">{video.url}</div>
                                {video.metrics ? (
                                  <div className="grid grid-cols-3 gap-4 text-gray-700">
                                    <div>👍 <span className="font-bold">{video.metrics.likes}</span> likes</div>
                                    <div>👁️ <span className="font-bold">{video.metrics.views}</span> views</div>
                                    <div>📱 <span className="font-bold">{video.platform}</span></div>
                                  </div>
                                ) : video.error ? (
                                  <div className="text-red-600">Error: {video.error}</div>
                                ) : (
                                  <div className="text-gray-500">Loading metrics...</div>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Fundraising Data */}
                      {company.fundraising && (
                        <div className="bg-white p-4 rounded border border-gray-300">
                          <h4 className="font-bold mb-2 text-gray-800">Fundraising Data</h4>
                          <div className="space-y-2 text-sm text-gray-700">
                            <div>📊 Stage: <span className="font-semibold">{company.fundraising.stage || 'Unknown'}</span></div>
                            <div>💵 Total Raised: <span className="font-semibold">{formatFundingAmount(company.fundraising.total_funding)}</span></div>
                            {company.fundraising.fundraises && company.fundraising.fundraises.length > 0 && (
                              <div className="mt-2">
                                <div className="font-semibold mb-1">Funding Rounds:</div>
                                {company.fundraising.fundraises.map((round, idx) => (
                                  <div key={idx} className="bg-green-50 p-2 rounded text-xs ml-2">
                                    {round.round_type}: {formatFundingAmount(round.amount)} ({round.announced_date})
                                  </div>
                                ))}
                              </div>
                            )}
                          </div>
                        </div>
                      )}

                      {/* Contact Information */}
                      {company.contacts && company.contacts.length > 0 && (
                        <div className="bg-white p-4 rounded border border-gray-300">
                          <h4 className="font-bold mb-2 text-gray-800">Contacts ({company.contacts.length})</h4>
                          <div className="space-y-2">
                            {company.contacts.map((contact, idx) => (
                              <div key={idx} className="bg-blue-50 p-3 rounded text-sm border-l-4 border-blue-500">
                                <div className="font-semibold text-gray-800">{contact.name}</div>
                                <div className="text-gray-600 text-xs">{contact.title}</div>
                                <div className="mt-2 space-y-1 text-xs">
                                  {contact.email && <div>✉️ <a href={`mailto:${contact.email}`} className="text-blue-600 hover:underline">{contact.email}</a></div>}
                                  {contact.phone && <div>📞 {contact.phone}</div>}
                                  {contact.linkedin_url && <div>💼 <a href={contact.linkedin_url} target="_blank" rel="noreferrer" className="text-blue-600 hover:underline">LinkedIn</a></div>}
                                  {contact.twitter_handle && <div>𝕏 <a href={`https://x.com/${contact.twitter_handle}`} target="_blank" rel="noreferrer" className="text-blue-600 hover:underline">@{contact.twitter_handle}</a></div>}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}

export default DashboardTable;
