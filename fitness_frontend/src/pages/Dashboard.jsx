import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/axios';
import HistoryChart from '../components/HistoryChart';
import Layout from '../components/Layout';
import './Dashboard.css';

function Dashboard() {
    const [progress, setProgress] = useState(null);
    const [dailyStats, setDailyStats] = useState(null);
    const [loading, setLoading] = useState(true);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchDashboardData = async () => {
            try {
                const [progRes, dailyRes] = await Promise.all([
                    api.get('profile/progress/'),
                    api.get('stats/daily/')
                ]);
                setProgress(progRes.data);
                setDailyStats(dailyRes.data);
            } catch (err) {
                console.error("Failed to load dashboard data", err);
            } finally {
                setLoading(false);
            }
        };

        fetchDashboardData();
    }, []);

    if (loading) return <div className="loading">Loading your FitAI Dashboard...</div>;

    const bmr = progress?.estimated_bmr_calories || 2000;
    const consumed = dailyStats?.calories_consumed || 0;
    const burned = dailyStats?.calories_burned || 0;
    const net = dailyStats?.net_calories || 0;

    return (
        <Layout>
            {/* The Hero Gradient Section matching StudentHub reference */}
            <div className="hero-section">
                <h1>Your Complete Fitness Experience</h1>
                <p>Manage your daily nutrition, track workout goals, and thrive with our all-in-one platform</p>
                <div className="hero-buttons">
                    <button className="btn-yellow" onClick={() => navigate('/nutrition')}>➜ Get Started</button>
                    <button className="btn-outline-white" onClick={() => navigate('/how-fitai-works')}>▶ Learn More</button>
                </div>
            </div>

            <div className="dashboard-content">
                {/* 4 Stats Cards matched exactly to reference style */}
                <div className="stats-card-grid">
                    <div className="stat-card">
                        <h2>{bmr} kcal</h2>
                        <p>Daily BMR Goal</p>
                    </div>
                    <div className="stat-card">
                        <h2>{consumed}</h2>
                        <p>Calories Consumed</p>
                    </div>
                    <div className="stat-card">
                        <h2>{burned}</h2>
                        <p>Calories Burned</p>
                    </div>
                    <div className="stat-card">
                        <h2>{net}</h2>
                        <p>Net Balance Total</p>
                    </div>
                </div>

                {/* Sub Content */}
                <div className="card-grid">
                    {progress && (
                        <div className="dashboard-card action-card">
                            <h3>BMR & Goal Advisor 🤖</h3>
                            <p><strong>Goal:</strong> {progress.goal}</p>
                            <p><strong>Current Weight:</strong> {progress.current_weight_kg} kg</p>
                            <div className="ai-advice">
                                <p>{progress.advice}</p>
                            </div>
                        </div>
                    )}

                    {dailyStats && (
                        <div className="dashboard-card macros-card">
                            <h3>Today's Macros Overview</h3>
                            <div className="macro-badges">
                                <span className="badge protein">P: {dailyStats.macros.protein_g}g</span>
                                <span className="badge carbs">C: {dailyStats.macros.carbs_g}g</span>
                                <span className="badge fats">F: {dailyStats.macros.fats_g}g</span>
                            </div>
                        </div>
                    )}
                </div>

                <HistoryChart />
            </div>
        </Layout>
    );
}

export default Dashboard;
