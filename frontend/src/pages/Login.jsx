/**
 * Login Card Component
 */
import React, { useState } from 'react';
import { loginUser } from '../services/api.js';

export default function Login({ onSuccess, onSwitchToSignUp, onClose }) {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");
        setLoading(true);

        try {
            const data = await loginUser(email, password);
            localStorage.setItem("nivmantra_token", data.access_token);
            localStorage.setItem("nivmantra_user", JSON.stringify(data.user));
            onSuccess(data.user);
        } catch (err) {
            setError(err.message || "Failed to log in.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md">
            <div className="glass-panel p-8 w-full max-w-md border border-slate-800 shadow-2xl relative">
                <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white text-lg">✕</button>

                <div className="text-center mb-6">
                    <h2 className="text-2xl font-bold text-white">Sign In to NivMantra</h2>
                    <p className="text-xs text-slate-400 mt-1">Access AI Portfolio Intelligence & Personalized Mentorship</p>
                </div>

                {error && (
                    <div className="p-3 mb-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-xs text-rose-400">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="block text-xs font-semibold text-slate-300 mb-1">Email Address</label>
                        <input type="email" required
                               placeholder="trader@nivmantra.ai"
                               value={email}
                               onChange={(e) => setEmail(e.target.value)}
                               className="w-full px-4 py-2.5 bg-slate-900 border border-slate-800 rounded-xl text-sm text-white focus:outline-none focus:border-indigo-500" />
                    </div>

                    <div>
                        <label className="block text-xs font-semibold text-slate-300 mb-1">Password</label>
                        <input type="password" required
                               placeholder="••••••••"
                               value={password}
                               onChange={(e) => setPassword(e.target.value)}
                               className="w-full px-4 py-2.5 bg-slate-900 border border-slate-800 rounded-xl text-sm text-white focus:outline-none focus:border-indigo-500" />
                    </div>

                    <button type="submit" disabled={loading}
                            className="w-full py-3 bg-gradient-to-r from-indigo-600 to-blue-600 hover:from-indigo-500 hover:to-blue-500 text-white font-bold rounded-xl shadow-lg shadow-indigo-600/30 transition-all text-sm">
                        {loading ? "Authenticating..." : "Sign In"}
                    </button>
                </form>

                <div className="text-center mt-6 pt-4 border-t border-slate-800 text-xs text-slate-400">
                    Don't have an account?{" "}
                    <button onClick={onSwitchToSignUp} className="text-indigo-400 hover:underline font-semibold">
                        Register Now
                    </button>
                </div>
            </div>
        </div>
    );
}
