import React from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../components/Layout';
import './HowFitAIWorks.css';

const HowFitAIWorks = () => {
  const navigate = useNavigate();

  const features = [
    {
      title: "Track Nutrition",
      description: "Log your meals with our AI-powered database that understands global recipes and ingredients.",
      icon: "🥗"
    },
    {
      title: "Plan Workouts",
      description: "Build custom routines or let the AI suggest military-grade drills and yoga flows tailored to you.",
      icon: "💪"
    },
    {
      title: "AI-Based Guidance",
      description: "Receive real-time feedback and 'Fit Scores' on your choices relative to your fitness goals.",
      icon: "🤖"
    },
    {
      title: "Daily Progress Insights",
      description: "Visualize your journey with deep analytics on macros, calories, and performance trends.",
      icon: "📈"
    }
  ];

  const aiPreviewCards = [
    { question: "How many calories should I eat today?", type: "Nutrition" },
    { question: "Suggest a 20-min HIIT workout", type: "Workout" },
    { question: "What should I eat after a heavy leg day?", type: "Recovery" },
    { question: "Should I avoid this high-sugar snack?", type: "Goal Alignment" }
  ];

  return (
    <Layout>
      <div className="how-it-works-page">
        {/* HERO SECTION */}
        <section className="hero-section">
          <div className="hero-content">
            <h1 className="hero-title">Train Smarter with <span className="accent-text">FitAI</span></h1>
            <p className="hero-subtitle">The ultimate fusion of AI intelligence, precision nutrition, and world-class workout programming tailored to your unique biology.</p>
            <div className="hero-buttons">
              <button className="btn-primary-glow" onClick={() => navigate('/dashboard')}>Get Started</button>
              <button className="btn-secondary-outline" onClick={() => navigate('/assistant')}>Try AI Coach</button>
            </div>
          </div>
          <div className="hero-overlay-gradient"></div>
        </section>

        {/* FEATURES SECTION */}
        <section className="section-container">
          <h2 className="section-title">Core Features</h2>
          <div className="features-grid">
            {features.map((f, i) => (
              <div key={i} className="feature-card">
                <div className="feature-icon">{f.icon}</div>
                <h3>{f.title}</h3>
                <p>{f.description}</p>
              </div>
            ))}
          </div>
        </section>

        {/* HOW AI WORKS SECTION */}
        <section className="section-container ai-logic-section">
          <h2 className="section-title">How the AI Optimization Works</h2>
          <div className="logic-flow-container">
            <div className="flow-step">
              <div className="step-circle">1</div>
              <h4>User Profile</h4>
              <p>Goals, Medical History & Preferences</p>
            </div>
            <div className="flow-arrow">→</div>
            <div className="flow-step">
              <div className="step-circle">2</div>
              <h4>Live Data</h4>
              <p>Real-time Food & Workout Logs</p>
            </div>
            <div className="flow-arrow">→</div>
            <div className="flow-step highlight-step">
              <div className="step-circle">3</div>
              <h4>AI Analysis</h4>
              <p>Gemini 2.5 Intelligence Engine</p>
            </div>
            <div className="flow-arrow">→</div>
            <div className="flow-step">
              <div className="step-circle">4</div>
              <h4>Success</h4>
              <p>Personalized Recommendations & Warnings</p>
            </div>
          </div>
          <div className="ai-explanation-box">
            <p>Our AI doesn't just track numbers; it understands **context**. It cross-references your medical restrictions and current goal (e.g., Muscle Gain) with every meal you log, issuing 'Fit Scores' and warnings if a choice might hinder your progress.</p>
          </div>
        </section>

        {/* COMPARISON TABLE */}
        <section className="section-container">
          <h2 className="section-title">FitAI vs. Regular Apps</h2>
          <div className="comparison-wrapper">
            <table className="comparison-table">
              <thead>
                <tr>
                  <th>Feature</th>
                  <th>Regular Apps</th>
                  <th className="highlight-col">FitAI Premium</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>AI Suggestions</td>
                  <td>❌ Static</td>
                  <td className="highlight-col">✅ Real-time Generative</td>
                </tr>
                <tr>
                  <td>Personalization</td>
                  <td>❌ Basic Calorie Math</td>
                  <td className="highlight-col">✅ Goal & Bio-aware</td>
                </tr>
                <tr>
                  <td>Tracking</td>
                  <td>✅ Manual Search</td>
                  <td className="highlight-col">✅ Infinite Global Database</td>
                </tr>
                <tr>
                  <td>Insights</td>
                  <td>❌ Generic Graphs</td>
                  <td className="highlight-col">✅ Predictive Analytics</td>
                </tr>
                <tr>
                  <td>Reusable Plans</td>
                  <td>❌ None</td>
                  <td className="highlight-col">✅ Smart Planner System</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        {/* AI PREVIEW CARDS */}
        <section className="section-container">
          <h2 className="section-title">Ask Anything</h2>
          <div className="preview-grid">
            {aiPreviewCards.map((c, i) => (
              <div key={i} className="preview-card" onClick={() => navigate('/assistant')}>
                <span className="preview-tag">{c.type}</span>
                <p>"{c.question}"</p>
                <div className="preview-arrow">→</div>
              </div>
            ))}
          </div>
        </section>

        {/* CTA SECTION */}
        <section className="cta-footer">
          <h2>Ready to transform your life?</h2>
          <div className="hero-buttons">
            <button className="btn-primary-glow" onClick={() => navigate('/dashboard')}>Go to Dashboard</button>
            <button className="btn-secondary-outline" onClick={() => navigate('/assistant')}>Open AI Coach</button>
          </div>
        </section>
      </div>
    </Layout>
  );
};

export default HowFitAIWorks;
