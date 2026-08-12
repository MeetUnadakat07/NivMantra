/**
 * SignUp Card Component
 */
import React, { useState } from 'react';
import { signupUser } from '../services/api.js';

export default function SignUp({ onSuccess, onSwitchToLogin, onClose }) {
    const [fullName, setFullName] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");
        setLoading(true);

        try {
            const data = await signupUser(email, password, fullName);
            localStorage.setItem("nivmantra_token", data.access_token);
            localStorage.setItem("nivmantra_user", JSON.stringify(data.user));
            onSuccess(data.user);
        } catch (err) {
            setError(err.message || "Failed to register account.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md">
            <div className="glass-panel p-8 w-full max-w-md border border-slate-800 shadow-2xl relative">
                <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white text-lg">✕</button>

                <div className="text-center mb-6">
                    <h2 className="text-2xl font-bold text-white">Join NivMantra AI</h2>
                    <p className="text-xs text-slate-400 mt-1">Create your Trader Account & Portfolio Hub</p>
                </div>

                {error && (
                    <div className="p-3 mb-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-xs text-rose-400">
                        {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="block text-xs font-semibold text-slate-300 mb-1">Full Name</label>
                        <input type="text" required
                               placeholder="Rahul Sharma"
                               value={fullName}
                               onChange={(e) => setFullName(e.target.value)}
                               className="w-full px-4 py-2.5 bg-slate-900 border border-slate-800 rounded-xl text-sm text-white focus:outline-none focus:border-indigo-500" />
                    </div>

                    <div>
                        <label className="block text-xs font-semibold text-slate-300 mb-1">Email Address</label>
                        <input type="email" required
                               placeholder="rahul@investor.in"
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
                        {loading ? "Creating Account..." : "Create Account"}
                    </button>
                </form>

                <div className="text-center mt-6 pt-4 border-t border-slate-800 text-xs text-slate-400">
                    Already have an account?{" "}
                    <button onClick={onSwitchToLogin} className="text-indigo-400 hover:underline font-semibold">
                        Sign In
                    </button>
                </div>
            </div>
        </div>
    );
}
