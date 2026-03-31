import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import './Planner.css';

const Planner = () => {
  const [activeTab, setActiveTab] = useState('meals'); // 'meals' or 'exercises'
  const [filter, setFilter] = useState('all'); // 'all', 'suggested', 'saved', 'favorites', 'blocklist'
  const [userGoal, setUserGoal] = useState('Muscle Gain'); // 'Weight Loss', 'Muscle Gain', 'Maintenance'

  // Mock data for initial UI development
  const mockData = {
    meals: {
      suggested: [
        { 
            id: 1, 
            name: "High Protein Breakfast", 
            calories: 450, 
            macros: "P:40g C:30g F:12g", 
            fitScore: userGoal === 'Muscle Gain' ? 'Excellent Fit' : 'Moderate Fit', 
            reason: userGoal === 'Muscle Gain' ? "Superior protein ratio for muscle synthesis." : "High calorie density; monitor closely.",
            type: "Non-Veg" 
        },
        { 
            id: 2, 
            name: "Lean Green Lunch", 
            calories: 320, 
            macros: "P:15g C:25g F:8g", 
            fitScore: userGoal === 'Weight Loss' ? 'Excellent Fit' : 'Good Fit', 
            reason: userGoal === 'Weight Loss' ? "Perfect low-calorie volume meal for satiety." : "Clean ingredients, but could use more protein.",
            type: "Veg" 
        },
        { 
            id: 6, 
            name: "Double Fudge Brownie", 
            calories: 380, 
            macros: "P:2g C:60g F:15g", 
            fitScore: 'Avoid', 
            reason: "High empty sugar content; conflicts with all health goals.",
            type: "Veg",
            warning: true 
        }
      ],
      saved: [
        { id: 3, name: "Standard Oatmeal", calories: 300, date: "2026-03-31", type: "Breakfast" }
      ],
      favorites: [
        { id: 4, name: "Grilled Salmon", calories: 400, type: "Dinner" }
      ],
      blocklist: [
        { id: 5, name: "Peanut Butter", reason: "Allergy" }
      ]
    },
    exercises: {
      suggested: [
        { id: 101, name: "Navy SEAL Burpees", intensity: "High", duration: "15 min", calories: 180, fitScore: "Excellent Fit", reason: "Max calorie burn for intensity" },
        { id: 102, name: "Yin Yoga", intensity: "Low", duration: "30 min", calories: 90, fitScore: "Good Fit", reason: "Perfect for recovery day" },
        { id: 106, name: "Heavy Squats", intensity: "Extreme", duration: "45 min", calories: 300, fitScore: "Caution", reason: "Matches goal but consider your back injury", warning: true }
      ],
      saved: [
        { id: 103, name: "Monday Full Body", exCount: 8, duration: "60 min" }
      ],
      favorites: [
        { id: 104, name: "Pushups", intensity: "Med" }
      ],
      blocklist: [
        { id: 105, name: "Deadlift", reason: "Lower back pain" }
      ]
    }
  };

  const getFitScoreColor = (score) => {
    switch(score) {
      case 'Excellent Fit': return '#00c853';
      case 'Good Fit': return '#b2ff59';
      case 'Moderate Fit': return '#ffd600';
      case 'Caution': return '#ff6d00';
      case 'Avoid': return '#d50000';
      default: return '#fff';
    }
  };

  const renderContent = () => {
    const currentData = mockData[activeTab];
    let sections = [];

    if (filter === 'all' || filter === 'suggested') {
      sections.push({ title: `Suggested ${activeTab === 'meals' ? 'Meals' : 'Exercises'}`, items: currentData.suggested, type: 'suggested' });
    }
    if (filter === 'all' || filter === 'saved') {
      sections.push({ title: `Saved ${activeTab === 'meals' ? 'Meal Plans' : 'Workouts'}`, items: currentData.saved, type: 'saved' });
    }
    if (filter === 'all' || filter === 'favorites') {
      sections.push({ title: "Favorites", items: currentData.favorites, type: 'favorites' });
    }
    if (filter === 'all' || filter === 'blocklist') {
      sections.push({ title: "Blocklist (Excluded)", items: currentData.blocklist, type: 'blocklist' });
    }

    return sections.map((sec, idx) => (
      <div key={idx} className="planner-section">
        <h3 className="section-subtitle">{sec.title}</h3>
        <div className="planner-grid">
          {sec.items.map(item => (
            <div key={item.id} className={`planner-card ${sec.type === 'blocklist' ? 'blocked-item' : ''}`}>
              <div className="card-header">
                <h4>{item.name}</h4>
                {item.fitScore && (
                  <span className="fit-score-label" style={{ backgroundColor: getFitScoreColor(item.fitScore) }}>
                    {item.fitScore}
                  </span>
                )}
                {item.type && <span className="type-badge">{item.type}</span>}
              </div>

              {item.reason && <p className="ai-reason">✨ {item.reason}</p>}
              
              <div className="card-details">
                {item.calories && <span>🔥 {item.calories} kcal</span>}
                {item.macros && <span>📊 {item.macros}</span>}
                {item.intensity && <span>⚡ {item.intensity} Intensity</span>}
                {item.duration && <span>🕒 {item.duration}</span>}
                {item.date && <span>📅 {item.date}</span>}
              </div>

              {sec.type === 'blocklist' && (
                  <div className="block-reason-box">
                      <strong>Reason for exclusion:</strong> {item.reason}
                  </div>
              )}

              <div className="card-actions">
                {sec.type === 'suggested' && (
                  <>
                    <button className="btn-add">Add to Plan</button>
                    <button className="btn-fav">⭐</button>
                    <button className="btn-block-action">🚫 Block</button>
                  </>
                )}
                {sec.type === 'saved' && (
                  <>
                    <button className="btn-view">View Details</button>
                    <button className="btn-del">Delete</button>
                  </>
                )}
                {sec.type === 'favorites' && (
                  <button className="btn-add">Add to Plan</button>
                )}
                {sec.type === 'blocklist' && (
                   <button className="btn-unblock">Unblock</button>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    ));
  };

  return (
    <Layout>
      <div className="planner-page">
        <header className="planner-header">
          <div className="planner-title-group">
            <h1>Fitness Planner</h1>
            <p>Strategize your path to peak performance with unified meal and workout scheduling.</p>
          </div>
          
          <div className="planner-main-toggle">
            <button className={activeTab === 'meals' ? 'active' : ''} onClick={() => setActiveTab('meals')}>Meals</button>
            <button className={activeTab === 'exercises' ? 'active' : ''} onClick={() => setActiveTab('exercises')}>Exercises</button>
          </div>
        </header>

        <nav className="planner-filters">
            {['all', 'suggested', 'saved', 'favorites', 'blocklist'].map(f => (
                <button key={f} className={`filter-chip ${filter === f ? 'active' : ''}`} onClick={() => setFilter(f)}>
                    {f.charAt(0).toUpperCase() + f.slice(1)}
                </button>
            ))}
        </nav>

        <div className="planner-content">
          {renderContent()}
        </div>
      </div>
    </Layout>
  );
};

export default Planner;
