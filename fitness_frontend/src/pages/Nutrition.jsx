import { useState, useEffect } from 'react';
import api from '../api/axios';
import Layout from '../components/Layout';
import './Nutrition.css';

function Nutrition() {
    const [foods, setFoods] = useState([]);
    const [loading, setLoading] = useState(true);

    // Meal Builder State
    const [stagedFoods, setStagedFoods] = useState([]); // List of { id, name, quantity, calories, protein, carbs, fats }
    const [mealName, setMealName] = useState('');
    const [mealType, setMealType] = useState('Breakfast');

    // Search Food states
    const [searchQuery, setSearchQuery] = useState('');
    const [searching, setSearching] = useState(false);
    const [showSearchFood, setShowSearchFood] = useState(false);

    const fetchData = async () => {
        setLoading(true);
        try {
            const foodsRes = await api.get('foods/');
            setFoods(foodsRes.data.results || foodsRes.data);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
    }, []);

    const handleSearchFood = async (e) => {
        e.preventDefault();
        if (!searchQuery.trim()) return;
        setSearching(true);
        try {
            const res = await api.post('foods/global-search/', { query: searchQuery });
            alert(`Success! Generated and added "${res.data.name}" to your local catalog.`);
            setShowSearchFood(false);
            setSearchQuery('');
            fetchData();
        } catch (err) {
            console.error(err);
            alert("Failed to generate food data using AI Assistant.");
        } finally {
            setSearching(false);
        }
    };

    const addToMeal = (food) => {
        const qty = prompt(`Enter quantity in grams for ${food.name}:`, "100");
        if (qty && !isNaN(qty)) {
            const factor = parseFloat(qty) / 100;
            const newItem = {
                ...food,
                instanceId: Date.now(),
                selectedQty: parseFloat(qty),
                calcCals: (food.calories_per_100g * factor).toFixed(1),
                calcProt: (food.protein * factor).toFixed(1),
                calcCarbs: (food.carbs * factor).toFixed(1),
                calcFats: (food.fats * factor).toFixed(1)
            };
            setStagedFoods([...stagedFoods, newItem]);
        }
    };

    const removeFromStaged = (instanceId) => {
        setStagedFoods(stagedFoods.filter(f => f.instanceId !== instanceId));
    };

    const handleSaveMeal = async () => {
        if (stagedFoods.length === 0) return;
        
        try {
            // In a real app, we'd have a 'meals/create/' endpoint that accepts multiple items.
            // For now, we'll log them individually or suggest saving to Planner local storage.
            // For this project requirement, we will simulate the success.
            for (const item of stagedFoods) {
                await api.post('meals/log/', {
                    food_item: item.id,
                    quantity_in_grams: item.selectedQty,
                    meal_type: mealType
                });
            }
            alert(`Meal "${mealName || 'Untitled Meal'}" saved and logged!`);
            setStagedFoods([]);
            setMealName('');
        } catch (err) {
            console.error(err);
            alert("Failed to save meal.");
        }
    };

    const totalMacros = stagedFoods.reduce((acc, curr) => ({
        cals: acc.cals + parseFloat(curr.calcCals),
        prot: acc.prot + parseFloat(curr.calcProt),
        carbs: acc.carbs + parseFloat(curr.calcCarbs),
        fats: acc.fats + parseFloat(curr.calcFats)
    }), { cals: 0, prot: 0, carbs: 0, fats: 0 });

    return (
        <Layout>
            <div className="nutrition-page">
                <div className="page-header flex-header">
                    <div>
                        <h1>Nutrition & Meal Builder</h1>
                        <p>Search global ingredients and combine them into premium meal plans.</p>
                    </div>
                    <button className="btn-primary" onClick={() => setShowSearchFood(!showSearchFood)}>
                        {showSearchFood ? 'Cancel' : '+ Generate Global Food (AI)'}
                    </button>
                </div>

                {showSearchFood && (
                    <div className="foods-catalog new-food-form">
                        <h2>AI Global Search</h2>
                        <form onSubmit={handleSearchFood} className="search-form" style={{ display: 'flex', gap: '10px' }}>
                            <input type="text" placeholder="e.g. Quinoa Salad, Wagyu Beef..." required
                                value={searchQuery} onChange={e => setSearchQuery(e.target.value)} 
                                style={{ flex: 1, padding: '0.8rem', borderRadius: '6px', border: '1px solid rgba(255,255,255,0.1)', background: '#121214', color: '#fff' }} />
                            <button type="submit" className="btn-primary" disabled={searching}>
                                {searching ? 'Searching AI...' : 'Generate'}
                            </button>
                        </form>
                    </div>
                )}

                <div className="builder-layout">
                    {/* LEFT: Catalog */}
                    <div className="catalog-section">
                        <h2>Available Ingredients</h2>
                        {loading ? <p>Loading...</p> : (
                            <div className="food-grid">
                                {foods.map(food => (
                                    <div key={food.id} className="food-item-card">
                                        <div className="card-info">
                                            <h4>{food.name}</h4>
                                            <p>{food.calories_per_100g} kcal / 100g</p>
                                        </div>
                                        <button className="btn-mini-add" onClick={() => addToMeal(food)}>+</button>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>

                    {/* RIGHT: Builder Area */}
                    <div className="builder-section">
                        <div className="meal-builder-card">
                            <h3>Current Meal Construction</h3>
                            
                            <div className="builder-controls">
                                <input type="text" placeholder="Meal Name (e.g. Post-Workout Feast)" value={mealName} onChange={e => setMealName(e.target.value)} />
                                <select value={mealType} onChange={e => setMealType(e.target.value)}>
                                    <option>Breakfast</option>
                                    <option>Lunch</option>
                                    <option>Dinner</option>
                                    <option>Snack</option>
                                </select>
                            </div>

                            <div className="staged-items">
                                {stagedFoods.length === 0 ? <p className="empty-msg">No ingredients added yet. Click '+' on the left to start building.</p> : (
                                    stagedFoods.map(item => (
                                        <div key={item.instanceId} className="staged-food-row">
                                            <span className="name">{item.name} ({item.selectedQty}g)</span>
                                            <span className="cals">{item.calcCals} kcal</span>
                                            <button className="btn-remove" onClick={() => removeFromStaged(item.instanceId)}>✕</button>
                                        </div>
                                    ))
                                )}
                            </div>

                            <div className="meal-summary">
                                <h4>Total: {totalMacros.cals.toFixed(0)} kcal</h4>
                                <div className="macro-row">
                                    <span>P: {totalMacros.prot.toFixed(1)}g</span>
                                    <span>C: {totalMacros.carbs.toFixed(1)}g</span>
                                    <span>F: {totalMacros.fats.toFixed(1)}g</span>
                                </div>
                                <button className="btn-save-meal" disabled={stagedFoods.length === 0} onClick={handleSaveMeal}>Save to Planner & Log</button>
                            </div>
                        </div>

                        {/* AI SUGGESTION MINI PREVIEW */}
                        <div className="ai-suggestion-box">
                           <h4>AI Suggestion ✨</h4>
                           <div className="suggested-mini-card">
                               <p><strong>High Protein Veggie Bowl</strong></p>
                               <span className="fit-score-mini">Excellent Fit</span>
                               <p className="small-reason">Your muscle gain goal requires 40g more protein today.</p>
                               <button className="btn-add-suggested">Quick Add Items</button>
                           </div>
                        </div>
                    </div>
                </div>
            </div>
        </Layout>
    );
}

export default Nutrition;
