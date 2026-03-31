import { useState, useEffect } from 'react';
import api from '../api/axios';
import Layout from '../components/Layout';
import './Foods.css';

function Foods() {
    const [foods, setFoods] = useState([]);
    const [todaysMeals, setTodaysMeals] = useState([]);
    const [loading, setLoading] = useState(true);

    // Form states
    const [selectedFoodId, setSelectedFoodId] = useState('');
    const [quantity, setQuantity] = useState('');
    const [mealType, setMealType] = useState('Breakfast');

    // Search Food states
    const [searchQuery, setSearchQuery] = useState('');
    const [searchResults, setSearchResults] = useState([]);
    const [searching, setSearching] = useState(false);
    const [showSearchFood, setShowSearchFood] = useState(false);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [foodsRes, mealsRes] = await Promise.all([
                api.get('foods/'), // Paginated, using .results
                api.get('meals/today/')
            ]);
            setFoods(foodsRes.data.results || foodsRes.data);
            setTodaysMeals(mealsRes.data.results || mealsRes.data);
            if (foodsRes.data.results && foodsRes.data.results.length > 0) {
                setSelectedFoodId(foodsRes.data.results[0].id);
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

    const handleLogMeal = async (e) => {
        e.preventDefault();
        try {
            await api.post('meals/log/', {
                food_item: selectedFoodId,
                quantity_in_grams: quantity,
                meal_type: mealType
            });
            setQuantity('');
            fetchData(); // Refresh list
        } catch (err) {
            console.error(err);
            alert('Failed to log meal.');
        }
    };

    const handleSearchFood = async (e) => {
        e.preventDefault();
        if (!searchQuery.trim()) return;
        setSearching(true);
        try {
            const res = await api.post('foods/global-search/', { query: searchQuery });
            alert(`Success! Generated and added "${res.data.name}" to your local catalog.`);
            setShowSearchFood(false);
            setSearchQuery('');
            fetchData(); // Refresh the local catalog
        } catch (err) {
            console.error(err);
            alert("Failed to generate food data using AI Assistant.");
        } finally {
            setSearching(false);
        }
    };

    return (
        <Layout>
            <div className="page-header flex-header">
                <div>
                    <h1>Food & Nutrition</h1>
                    <p>Search the catalog and log your meals for today.</p>
                </div>
                <button className="btn-primary" onClick={() => setShowSearchFood(!showSearchFood)}>
                    {showSearchFood ? 'Cancel' : '+ Generate Custom Food (AI)'}
                </button>
            </div>

            {showSearchFood && (
                <div className="foods-catalog new-food-form">
                    <h2>Generate Detailed Food using AI</h2>
                    <form onSubmit={handleSearchFood} className="search-form" style={{ display: 'flex', gap: '10px', marginBottom: '1rem' }}>
                        <input type="text" placeholder="e.g. Authentic Butter Chicken, Vegan Keto Bowl..." required
                            value={searchQuery} onChange={e => setSearchQuery(e.target.value)} 
                            style={{ flex: 1, padding: '0.8rem', borderRadius: '6px', border: '1px solid #ddd' }} />
                        <button type="submit" className="btn-primary" disabled={searching}>
                            {searching ? 'AI Thinking...' : 'Generate & Add'}
                        </button>
                    </form>
                </div>
            )}

            <div className="foods-container">
                <div className="foods-catalog">
                    <h2>Available Foods</h2>
                    {loading ? <p>Loading catalog...</p> : (
                        <div className="food-grid">
                            {foods.map(food => (
                                <div key={food.id} className="food-card" onClick={() => setSelectedFoodId(food.id)}>
                                    <h4>{food.name}</h4>
                                    <p>{food.calories_per_100g} kcal / 100g</p>
                                    <div className="food-macros">
                                        <span>P: {food.protein}g</span>
                                        <span>C: {food.carbs}g</span>
                                        <span>F: {food.fats}g</span>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>

                <div className="foods-sidebar">
                    <div className="log-form-card">
                        <h2>Log a Meal</h2>
                        <form onSubmit={handleLogMeal}>
                            <div className="form-group">
                                <label>Food Item</label>
                                <select value={selectedFoodId} onChange={e => setSelectedFoodId(e.target.value)} required>
                                    <option value="" disabled>Select a food...</option>
                                    {foods.map(food => (
                                        <option key={food.id} value={food.id}>{food.name}</option>
                                    ))}
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Quantity (grams)</label>
                                <input type="number" value={quantity} onChange={e => setQuantity(e.target.value)} required min="1" placeholder="e.g. 150" />
                            </div>
                            <div className="form-group">
                                <label>Meal</label>
                                <select value={mealType} onChange={e => setMealType(e.target.value)}>
                                    <option>Breakfast</option>
                                    <option>Lunch</option>
                                    <option>Dinner</option>
                                    <option>Snack</option>
                                </select>
                            </div>
                            <button type="submit" className="btn-primary" disabled={!selectedFoodId || !quantity}>Log Meal</button>
                        </form>
                    </div>

                    <div className="logged-meals-card">
                        <h2>Today's Meals</h2>
                        {todaysMeals.length === 0 ? <p className="empty-state">No meals logged today yet.</p> : (
                            <ul className="logged-list">
                                {todaysMeals.map(meal => (
                                    <li key={meal.id}>
                                        <div className="meal-info">
                                            <strong>{meal.food_item_name || `Food #${meal.food_item}`}</strong>
                                            <span>{meal.quantity_in_grams}g</span>
                                        </div>
                                        <span className="meal-type-badge">{meal.meal_type}</span>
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

export default Foods;
