import { useState, useEffect } from 'react';
import api from '../api/axios';
import Layout from '../components/Layout';
import './Workouts.css';

function Workouts() {
    const [exercises, setExercises] = useState([]);
    const [todaysWorkouts, setTodaysWorkouts] = useState([]);
    const [loading, setLoading] = useState(true);

    // Form states
    const [selectedExerciseId, setSelectedExerciseId] = useState('');
    const [duration, setDuration] = useState('');

    const [searchQuery, setSearchQuery] = useState('');
    const [generating, setGenerating] = useState(false);
    const [showSearchExercise, setShowSearchExercise] = useState(false);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [exRes, workoutsRes] = await Promise.all([
                api.get('exercises/'), // Paginated, using .results
                api.get('workouts/today/')
            ]);
            setExercises(exRes.data.results || exRes.data);
            setTodaysWorkouts(workoutsRes.data.results || workoutsRes.data);
            if (exRes.data.results && exRes.data.results.length > 0) {
                setSelectedExerciseId(exRes.data.results[0].id);
            }
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
    }, []);

    const handleLogWorkout = async (e) => {
        e.preventDefault();
        try {
            await api.post('workouts/log/', {
                exercise: selectedExerciseId,
                duration_in_minutes: duration
            });
            setDuration('');
            fetchData(); // Refresh list
        } catch (err) {
            console.error(err);
            alert('Failed to log workout.');
        }
    };

    const handleGenerateExercise = async (e) => {
        e.preventDefault();
        if (!searchQuery.trim()) return;
        setGenerating(true);
        try {
            const res = await api.post('exercises/global-search/', { query: searchQuery });
            alert(`Success! Generated and added "${res.data.name}" to your local catalog.`);
            setShowSearchExercise(false);
            setSearchQuery('');
            fetchData();
        } catch (err) {
            console.error(err);
            alert('Failed to generate exercise stats using AI.');
        } finally {
            setGenerating(false);
        }
    };

    return (
        <Layout>
            <div className="page-header flex-header">
                <div>
                    <h1>Exercise & Workouts</h1>
                    <p>Search the catalog and log your workouts for today.</p>
                </div>
                <button className="btn-primary" onClick={() => setShowSearchExercise(!showSearchExercise)}>
                    {showSearchExercise ? 'Cancel' : '+ Generate Global Exercise (AI)'}
                </button>
            </div>

            {showSearchExercise && (
                <div className="workouts-catalog new-workout-form">
                    <h2>Generate Precision Routine using AI</h2>
                    <p style={{marginBottom: "10px", fontSize: "0.9rem", color: "var(--text-muted)"}}>Enter any global military drill, yoga pose, or complex routine. The AI will instantly calculate its metrics.</p>
                    <form onSubmit={handleGenerateExercise} className="search-form" style={{ display: 'flex', gap: '10px', marginBottom: '1rem' }}>
                        <input type="text" placeholder="e.g. Navy SEAL burpees, Ashtanga Vinyasa Flow..." required
                            value={searchQuery} onChange={e => setSearchQuery(e.target.value)} 
                            style={{ flex: 1, padding: '0.8rem', borderRadius: '6px', border: '1px solid #ddd' }} />
                        <button type="submit" className="btn-success" disabled={generating}>
                            {generating ? 'AI Thinking...' : 'Generate & Add'}
                        </button>
                    </form>
                </div>
            )}

            <div className="workouts-container">
                <div className="workouts-catalog">
                    <h2>Available Exercises</h2>
                    {loading ? <p>Loading catalog...</p> : (
                        <div className="exercise-grid">
                            {exercises.map(exercise => (
                                <div key={exercise.id} className="exercise-card" onClick={() => setSelectedExerciseId(exercise.id)}>
                                    <h4>{exercise.name}</h4>
                                    <p>{exercise.calories_burned_per_minute} kcal / min</p>
                                    
                                    {exercise.instructions && (
                                        <div className="exercise-instructions">
                                            {exercise.instructions}
                                        </div>
                                    )}

                                    {exercise.video_link && (
                                        <a href={exercise.video_link} target="_blank" rel="noopener noreferrer" className="btn-video" onClick={(e) => e.stopPropagation()}>
                                            ▶ Watch Demonstration
                                        </a>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>

                <div className="workouts-sidebar">
                    <div className="log-form-card">
                        <h2>Log a Workout</h2>
                        <form onSubmit={handleLogWorkout}>
                            <div className="form-group">
                                <label>Exercise</label>
                                <select value={selectedExerciseId} onChange={e => setSelectedExerciseId(e.target.value)} required>
                                    <option value="" disabled>Select an exercise...</option>
                                    {exercises.map(ex => (
                                        <option key={ex.id} value={ex.id}>{ex.name}</option>
                                    ))}
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Duration (minutes)</label>
                                <input type="number" value={duration} onChange={e => setDuration(e.target.value)} required min="1" placeholder="e.g. 30" />
                            </div>
                            <button type="submit" className="btn-primary" disabled={!selectedExerciseId || !duration}>Log Workout</button>
                        </form>
                    </div>

                    <div className="logged-workouts-card">
                        <h2>Today's Workouts</h2>
                        {todaysWorkouts.length === 0 ? <p className="empty-state">No workouts logged today yet.</p> : (
                            <ul className="logged-list">
                                {todaysWorkouts.map(workout => (
                                    <li key={workout.id}>
                                        <div className="workout-info">
                                            <strong>{workout.exercise_name || `Workout #${workout.exercise}`}</strong>
                                            <span>{workout.duration_in_minutes} min</span>
                                        </div>
                                    </li>
                                ))}
                            </ul>
                        )}
                    </div>
                </div>
            </div>
        </Layout>
    );
}

export default Workouts;
