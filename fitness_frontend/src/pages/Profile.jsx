import { useState, useEffect } from 'react';
import api from '../api/axios';
import Layout from '../components/Layout';
import './Profile.css';

function Profile() {
    const [profile, setProfile] = useState({
        age: '',
        gender: '',
        height: '',
        weight: '',
        medical_conditions: '',
        fitness_goal: 'maintain',
        preferred_workout_time: ''
    });
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState('');

    useEffect(() => {
        fetchProfile();
    }, []);

    const fetchProfile = async () => {
        try {
            const response = await api.get('profile/');
            setProfile(response.data);
            setLoading(false);
        } catch (error) {
            console.error('Error fetching profile:', error);
            setLoading(false);
        }
    };

    const handleChange = (e) => {
        const { name, value } = e.target;
        setProfile(prev => ({
            ...prev,
            [name]: value
        }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSaving(true);
        setMessage('');
        
        try {
            await api.put('profile/update/', profile);
            setMessage('Profile updated successfully!');
        } catch (error) {
            setMessage('Failed to update profile. Please try again.');
            console.error('Error updating profile:', error);
        } finally {
            setSaving(false);
        }
    };

    if (loading) return <Layout><div className="loading">Loading Profile...</div></Layout>;

    return (
        <Layout>
            <div className="profile-container">
                <div className="profile-header">
                    <h2>👤 Your Profile</h2>
                    <p>Update your personal and fitness details</p>
                </div>
                
                {message && <div className={`message ${message.includes('success') ? 'success' : 'error'}`}>{message}</div>}

                <form className="profile-form" onSubmit={handleSubmit}>
                    <div className="form-row">
                        <div className="input-group">
                            <label>Age</label>
                            <input type="number" name="age" value={profile.age || ''} onChange={handleChange} />
                        </div>
                        <div className="input-group">
                            <label>Gender</label>
                            <select name="gender" value={profile.gender || ''} onChange={handleChange}>
                                <option value="">Select Gender</option>
                                <option value="Male">Male</option>
                                <option value="Female">Female</option>
                                <option value="Other">Other</option>
                            </select>
                        </div>
                    </div>

                    <div className="form-row">
                        <div className="input-group">
                            <label>Height (cm)</label>
                            <input type="number" step="0.1" name="height" value={profile.height || ''} onChange={handleChange} />
                        </div>
                        <div className="input-group">
                            <label>Weight (kg)</label>
                            <input type="number" step="0.1" name="weight" value={profile.weight || ''} onChange={handleChange} />
                        </div>
                    </div>

                    <div className="input-group">
                        <label>Fitness Goal</label>
                        <select name="fitness_goal" value={profile.fitness_goal || 'maintain'} onChange={handleChange}>
                            <option value="lose">Weight Loss</option>
                            <option value="gain">Weight Gain</option>
                            <option value="maintain">Maintain Weight</option>
                            <option value="muscle">Build Muscle</option>
                        </select>
                    </div>

                    <div className="input-group">
                        <label>Preferred Workout Time</label>
                        <input type="text" name="preferred_workout_time" placeholder="e.g., Morning, 6 PM" value={profile.preferred_workout_time || ''} onChange={handleChange} />
                    </div>

                    <div className="input-group full-width">
                        <label>Medical Conditions / Injuries</label>
                        <textarea name="medical_conditions" rows="3" placeholder="List any injuries or conditions for the AI assistant to consider..." value={profile.medical_conditions || ''} onChange={handleChange}></textarea>
                    </div>

                    <div className="form-actions">
                        <button type="submit" className="save-btn" disabled={saving}>
                            {saving ? 'Saving...' : 'Save Profile'}
                        </button>
                    </div>
                </form>
            </div>
        </Layout>
    );
}

export default Profile;
