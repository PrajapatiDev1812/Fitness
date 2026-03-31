import { useState, useEffect } from 'react';
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    ResponsiveContainer
} from 'recharts';
import api from '../api/axios';
import './HistoryChart.css';

function HistoryChart() {
    const [historyData, setHistoryData] = useState([]);
    const [period, setPeriod] = useState('1w');
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        const fetchHistory = async () => {
            setLoading(true);
            try {
                const response = await api.get(`stats/history/?period=${period}`);
                // Transform date strings to mm-dd for cleaner X-axis
                const formattedData = response.data.daily_breakdown.map(day => {
                    const dateObj = new Date(day.date);
                    return {
                        ...day,
                        displayDate: `${dateObj.getMonth() + 1}/${dateObj.getDate()}`
                    };
                });
                setHistoryData(formattedData);
            } catch (err) {
                console.error("Failed to load history data", err);
            } finally {
                setLoading(false);
            }
        };

        fetchHistory();
    }, [period]);

    return (
        <div className="history-chart-container">
            <div className="chart-header">
                <h3>Calorie History</h3>
                <div className="period-selector">
                    <button className={period === '1w' ? 'active' : ''} onClick={() => setPeriod('1w')}>1 Week</button>
                    <button className={period === '1m' ? 'active' : ''} onClick={() => setPeriod('1m')}>1 Month</button>
                    <button className={period === '3m' ? 'active' : ''} onClick={() => setPeriod('3m')}>3 Months</button>
                    <button className={period === '4m' ? 'active' : ''} onClick={() => setPeriod('4m')}>4 Months</button>
                    <button className={period === 'all' ? 'active' : ''} onClick={() => setPeriod('all')}>All Time</button>
                </div>
            </div>

            {loading ? (
                <div className="chart-loading">Loading chart...</div>
            ) : (
                <div className="chart-wrapper">
                    <ResponsiveContainer width="100%" height={300}>
                        <BarChart
                            data={historyData}
                            margin={{ top: 20, right: 30, left: 0, bottom: 5 }}
                        >
                            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(255, 255, 255, 0.1)" />
                            <XAxis dataKey="displayDate" tick={{ fill: 'var(--text-muted)' }} axisLine={false} tickLine={false} />
                            <YAxis tick={{ fill: 'var(--text-muted)' }} axisLine={false} tickLine={false} />
                            <Tooltip
                                contentStyle={{ 
                                    backgroundColor: 'var(--bg-card-solid)', 
                                    borderRadius: '8px', 
                                    border: '1px solid var(--border-glass)', 
                                    boxShadow: 'var(--shadow-card)',
                                    color: 'var(--text-main)'
                                }}
                                itemStyle={{ color: 'var(--text-main)' }}
                                cursor={{ fill: 'rgba(255, 255, 255, 0.05)' }}
                            />
                            <Legend wrapperStyle={{ paddingTop: '20px', color: 'var(--text-muted)' }} />
                            <Bar dataKey="calories_consumed" name="Consumed" fill="var(--accent-teal, #00D9F5)" radius={[4, 4, 0, 0]} />
                            <Bar dataKey="calories_burned" name="Burned" fill="var(--accent-green, #00F5A0)" radius={[4, 4, 0, 0]} />
                        </BarChart>
                    </ResponsiveContainer>
                </div>
            )}
        </div>
    );
}

export default HistoryChart;
