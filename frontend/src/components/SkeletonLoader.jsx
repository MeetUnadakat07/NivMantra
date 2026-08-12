/**
 * Skeleton Loader Component for loading states
 */
import React from 'react';

export function SkeletonCard() {
    return (
        <div className="glass-panel p-6 animate-pulse">
            <div className="h-6 bg-slate-800 rounded w-1/3 mb-4"></div>
            <div className="h-10 bg-slate-800 rounded w-1/2 mb-6"></div>
            <div className="grid grid-cols-3 gap-4">
                <div className="h-16 bg-slate-800/60 rounded"></div>
                <div className="h-16 bg-slate-800/60 rounded"></div>
                <div className="h-16 bg-slate-800/60 rounded"></div>
            </div>
        </div>
    );
}

export function LoadingSpinner({ text = "Loading market intelligence..." }) {
    return (
        <div className="flex flex-col items-center justify-center p-12 text-slate-400">
            <div className="w-10 h-10 border-4 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin mb-3"></div>
            <span className="text-xs font-medium">{text}</span>
        </div>
    );
}
