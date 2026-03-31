import { useState, useEffect } from 'react';
import api from '../api/axios';
import Layout from '../components/Layout';
import './Workouts.css';

function Workouts() {
    const [exercises, setExercises] = useState([]);
    const [todaysWorkouts, setTodaysWorkouts] = useState([]);
    const [loading, setLoading] = useState(true);

    // Workout Builder State
    const [stagedExercises, setStagedExercises] = useState([]); // List of { id, name, duration, calories_burned_per_minute }
    const [workoutName, setWorkoutName] = useState('');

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
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
    }, []);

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

    const addToWorkout = (exercise) => {
        const mins = prompt(`Enter duration in minutes for ${exercise.name}:`, "15");
        if (mins && !isNaN(mins)) {
            const newItem = {
                ...exercise,
                instanceId: Date.now(),
                selectedMins: parseInt(mins),
                calcBurn: (exercise.calories_burned_per_minute * parseInt(mins)).toFixed(1)
            };
            setStagedExercises([...stagedExercises, newItem]);
        }
    };

    const removeFromStaged = (instanceId) => {
        setStagedExercises(stagedExercises.filter(e => e.instanceId !== instanceId));
    };

    const handleSaveWorkout = async () => {
        if (stagedExercises.length === 0) return;
        
        try {
            // Log each staged exercise to the today's workout log
            for (const item of stagedExercises) {
                await api.post('workouts/log/', {
                    exercise: item.id,
                    duration_in_minutes: item.selectedMins
                });
            }
            alert(`Workout "${workoutName || 'Untitled Routine'}" saved and logged!`);
            setStagedExercises([]);
            setWorkoutName('');
            fetchData(); // Refresh history
        } catch (err) {
            console.error(err);
            alert("Failed to save workout.");
        }
    };

    const totalBurn = stagedExercises.reduce((acc, curr) => acc + parseFloat(curr.calcBurn), 0);

    return (
        <Layout>
            <div className="workouts-page">
                <div className="page-header flex-header">
                    <div>
                        <h1>Workout & Routine Builder</h1>
                        <p>Construct high-intensity training sessions with AI-verified metrics.</p>
                    </div>
                    <button className="btn-primary" onClick={() => setShowSearchExercise(!showSearchExercise)}>
                        {showSearchExercise ? 'Cancel' : '+ Generate Global Exercise (AI)'}
                    </button>
                </div>

                {showSearchExercise && (
                    <div className="workouts-catalog new-workout-form">
                        <h2>AI Global Exercise Search</h2>
                        <form onSubmit={handleGenerateExercise} className="search-form" style={{ display: 'flex', gap: '10px' }}>
                            <input type="text" placeholder="e.g. Navy SEAL Burpees, Navy SEAL Situps..." required
                                value={searchQuery} onChange={e => setSearchQuery(e.target.value)} 
                                style={{ flex: 1, padding: '0.8rem', borderRadius: '6px', border: '1px solid rgba(255,255,255,0.1)', background: '#121214', color: '#fff' }} />
                            <button type="submit" className="btn-success" disabled={generating}>
                                {generating ? 'AI Processing...' : 'Generate'}
                            </button>
                        </form>
                    </div>
                )}

                <div className="builder-layout">
                    {/* Catalog */}
                    <div className="catalog-section">
                        <h2>Available Exercises</h2>
                        {loading ? <p>Loading catalog...</p> : (
                            <div className="exercise-grid">
                                {exercises.map(exercise => (
                                    <div key={exercise.id} className="exercise-card">
                                        <div className="card-info">
                                            <h4>{exercise.name}</h4>
                                            <p>{exercise.calories_burned_per_minute} kcal / min</p>
                                        </div>
                                        <button className="btn-mini-add" onClick={() => addToWorkout(exercise)}>+</button>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>

                    {/* Builder */}
                    <div className="builder-section">
                        <div className="workout-builder-card">
                            <h3>Current Training Set</h3>
                            
                            <div className="builder-controls">
                                <input type="text" placeholder="Routine Name (e.g. Morning HIIT)" value={workoutName} onChange={e => setWorkoutName(e.target.value)} />
                            </div>

                            <div className="staged-items">
                                {stagedExercises.length === 0 ? <p className="empty-msg">No exercises added. Construct your routine to see predicted burn.</p> : (
                                    stagedExercises.map(item => (
                                        <div key={item.instanceId} className="staged-exercise-row">
                                            <div className="info">
                                                <strong>{item.name}</strong>
                                                <span>{item.selectedMins} min</span>
                                            </div>
                                            <div className="burn">-{item.calcBurn} kcal</div>
                                            <button className="btn-remove" onClick={() => removeFromStaged(item.instanceId)}>✕</button>
                                        </div>
                                    ))
                                )}
                            </div>

                            <div className="workout-summary">
                                <h4>Total Estimated Burn: <span className="highlight-burn">{totalBurn.toFixed(0)} kcal</span></h4>
                                <button className="btn-save-workout" disabled={stagedExercises.length === 0} onClick={handleSaveWorkout}>Save Routine & Log Today</button>
                            </div>
                        </div>

                        {/* TODAY'S LOG MINI */}
                        <div className="logged-workouts-mini">
                            <h3>Logged Today</h3>
                            {todaysWorkouts.length === 0 ? <p className="empty-state">No activity yet.</p> : (
                                <ul className="mini-list">
                                    {todaysWorkouts.map(workout => (
                                        <li key={workout.id}>
                                            <span>{workout.exercise_name}</span>
                                            <strong>{workout.duration_in_minutes}m</strong>
                                        </li>
                                    ))}
                                </ul>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </Layout>
    );
}

export default Workouts;
