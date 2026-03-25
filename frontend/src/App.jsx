import React, { useState } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import {
    Upload, FileText, BarChart3, TrendingUp, AlertCircle,
    CheckCircle2, Loader2, Info, Lightbulb, TrendingDown,
    ArrowRight, MousePointer2
} from 'lucide-react';

const API_URL = 'http://localhost:8000';

const InfoTooltip = ({ title, content }) => {
    const [show, setShow] = useState(false);
    return (
        <div className="relative inline-block ml-2">
            <div
                onMouseEnter={() => setShow(true)}
                onMouseLeave={() => setShow(false)}
                className="cursor-help text-gray-500 hover:text-blue-400 transition-colors"
            >
                <Info size={18} />
            </div>
            <AnimatePresence>
                {show && (
                    <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: 5 }}
                        className="absolute z-50 bottom-full left-1/2 -translate-x-1/2 mb-2 w-64 p-4 bg-[#1f1f23] border border-blue-500/30 rounded-xl shadow-2xl text-xs text-gray-300 backdrop-blur-md"
                    >
                        <div className="font-bold text-blue-400 mb-1">{title}</div>
                        {content}
                        <div className="absolute top-full left-1/2 -translate-x-1/2 border-8 border-transparent border-t-[#1f1f23]"></div>
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
};

const App = () => {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);
    const [showDetails, setShowDetails] = useState(false);

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile && selectedFile.type === 'application/pdf') {
            setFile(selectedFile);
            setError(null);
        } else {
            setError('කරුණාකර වලංගු PDF ගොනුවක් තෝරන්න (Please select a valid PDF file)');
            setFile(null);
        }
    };

    const handleSubmit = async () => {
        if (!file) return;
        setLoading(true);
        setResult(null);
        setError(null);
        const formData = new FormData();
        formData.append('file', file);
        try {
            const response = await axios.post(`${API_URL}/analyze`, formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });
            setResult(response.data);
        } catch (err) {
            setError('විශ්ලේෂණය කිරීමේදී දෝෂයක් ඇති විය (Error during analysis).');
        } finally {
            setLoading(false);
        }
    };

    const getActionRecommendation = (sentiment, prediction) => {
        if (sentiment.label === 'positive' && prediction.predicted_trend === 'UP') {
            return {
                text: "මිලදී ගැනීමට සුදුසු කාලයකි (Strong Buy Case)",
                color: "text-emerald-400",
                bg: "bg-emerald-400/10",
                icon: <TrendingUp className="text-emerald-400" />
            };
        } else if (sentiment.label === 'negative' && prediction.predicted_trend === 'DOWN') {
            return {
                text: "අවධානයෙන් සිටින්න, විකිණීමට සලකා බලන්න (Caution: Consider Selling)",
                color: "text-red-400",
                bg: "bg-red-400/10",
                icon: <TrendingDown className="text-red-400" />
            };
        }
        return {
            text: "වෙළඳපල නිරීක්ෂණය කරන්න (Hold and Watch Market)",
            color: "text-yellow-400",
            bg: "bg-yellow-400/10",
            icon: <ArrowRight className="text-yellow-400" />
        };
    };

    return (
        <div className="min-h-screen p-4 md:p-8 flex flex-col items-center bg-[#070708] text-gray-100 selection:bg-blue-500/30">
            {/* Background Glow */}
            <div className="fixed top-0 left-0 w-full h-full pointer-events-none overflow-hidden -z-10">
                <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-blue-600/10 blur-[120px] rounded-full"></div>
                <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-emerald-600/10 blur-[120px] rounded-full"></div>
            </div>

            {/* Header */}
            <motion.div
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                className="w-full max-w-4xl text-center mb-12"
            >
                <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-bold mb-4 uppercase tracking-wider">
                    <BarChart3 size={14} /> AI Powered Market Intelligence
                </div>
                <h1 className="text-4xl md:text-7xl font-bold tracking-tight mb-6 bg-clip-text text-transparent bg-gradient-to-b from-white to-gray-500">
                    කොටස් වෙළඳපොල <span className="text-blue-500">විශ්ලේෂකයා</span>
                </h1>
                <p className="text-gray-400 text-lg max-w-2xl mx-auto font-light leading-relaxed">
                    Daily Stock Market වාර්තා තත්පර කිහිපයකින් සිංහල භාෂාවෙන් සාරාංශ කර අවබෝධ කරගන්න.
                    <span className="block text-sm text-gray-500 mt-2 italic">(Analyze daily stock market reports in seconds with multilingual AI technology)</span>
                </p>
            </motion.div>

            {/* Main Container */}
            <div className="w-full max-w-5xl grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">

                {/* Left Side: Upload */}
                <motion.div
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="lg:col-span-4 sticky top-8"
                >
                    <div className="bg-[#121214] border border-white/5 p-6 rounded-[2rem] shadow-2xl">
                        <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                            <Upload size={20} className="text-blue-500" /> ගොනු උඩුගත කරන්න
                        </h3>

                        <div
                            className={`border-2 border-dashed rounded-3xl p-8 flex flex-col items-center justify-center transition-all cursor-pointer group mb-6
                ${file ? 'border-emerald-500/40 bg-emerald-500/5' : 'border-gray-800 hover:border-blue-500/50 hover:bg-blue-500/5'}`}
                            onClick={() => document.getElementById('fileInput').click()}
                        >
                            <input type="file" id="fileInput" className="hidden" onChange={handleFileChange} accept=".pdf" />
                            <div className={`p-4 rounded-2xl mb-4 transition-transform group-hover:scale-110 ${file ? 'bg-emerald-500/20' : 'bg-gray-900'}`}>
                                <FileText className={`w-8 h-8 ${file ? 'text-emerald-500' : 'text-gray-500'}`} />
                            </div>
                            <p className="text-sm font-medium text-center line-clamp-1 px-2">
                                {file ? file.name : "PDF වාර්තාව තෝරන්න"}
                            </p>
                            <p className="text-[10px] text-gray-600 mt-2 uppercase tracking-tighter italic">Click to browse files</p>
                        </div>

                        {error && (
                            <div className="mb-4 flex items-start gap-3 text-red-400 bg-red-400/10 p-4 rounded-2xl border border-red-400/20 text-xs leading-relaxed">
                                <AlertCircle size={14} className="shrink-0 mt-0.5" />
                                <span>{error}</span>
                            </div>
                        )}

                        <button
                            onClick={handleSubmit}
                            disabled={!file || loading}
                            className={`w-full py-4 rounded-2xl font-bold transition-all flex items-center justify-center gap-3 relative overflow-hidden group
                ${!file || loading
                                    ? 'bg-gray-800 text-gray-600 cursor-not-allowed'
                                    : 'bg-white text-black hover:bg-blue-500 hover:text-white shadow-xl shadow-white/5 active:scale-[0.98]'}`}
                        >
                            <AnimatePresence mode="wait">
                                {loading ? (
                                    <motion.div
                                        key="loading"
                                        initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                                        className="flex items-center gap-2"
                                    >
                                        <Loader2 size={18} className="animate-spin" /> ඇරඹේ...
                                    </motion.div>
                                ) : (
                                    <motion.div
                                        key="ready"
                                        initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                                        className="flex items-center gap-2"
                                    >
                                        විශ්ලේෂණය අරඹන්න <TrendingUp size={18} />
                                    </motion.div>
                                )}
                            </AnimatePresence>
                        </button>
                    </div>

                    <div className="mt-6 p-4 bg-blue-500/5 border border-blue-500/10 rounded-2xl">
                        <div className="flex gap-3">
                            <Lightbulb className="text-blue-400 shrink-0" size={18} />
                            <p className="text-[11px] text-gray-400 leading-relaxed font-sinhala">
                                මෙම පද්ධතිය උසස් AI මාදිලි (mT5 & FinBERT) භාවිතා කරමින් දිනපතා ASPI දර්ශක සහ වෙළඳපල හැසිරීම් ස්වයංක්‍රීයව විශ්ලේෂණය කරයි.
                            </p>
                        </div>
                    </div>
                </motion.div>

                {/* Right Side: Results */}
                <div className="lg:col-span-8 min-h-[400px]">
                    <AnimatePresence mode="wait">
                        {!result && !loading && (
                            <motion.div
                                initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                                className="h-full flex flex-col items-center justify-center border border-dashed border-gray-800 rounded-[3rem] p-12 text-center"
                            >
                                <div className="w-20 h-20 bg-gray-900 rounded-full flex items-center justify-center mb-6 text-gray-700">
                                    <MousePointer2 size={32} />
                                </div>
                                <h4 className="text-xl font-bold text-gray-500 mb-2">ප්‍රතිඵල බැලීමට වාර්තාවක් එක් කරන්න</h4>
                                <p className="text-gray-600 max-w-sm mx-auto text-sm">Upload a PDF to see abstractive summaries, sentiment analysis, and rate predictions.</p>
                            </motion.div>
                        )}

                        {loading && (
                            <motion.div
                                initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                                className="h-full flex flex-col items-center justify-center space-y-6"
                            >
                                <div className="relative">
                                    <div className="w-24 h-24 border-4 border-blue-500/20 border-t-blue-500 rounded-full animate-spin"></div>
                                    <div className="absolute inset-0 flex items-center justify-center">
                                        <div className="w-12 h-12 bg-blue-500/10 rounded-full animate-pulse"></div>
                                    </div>
                                </div>
                                <div className="text-center">
                                    <h4 className="text-xl font-bold animate-pulse">AI පද්ධතිය ක්‍රියාත්මක වේ...</h4>
                                    <p className="text-gray-500 text-sm mt-2 italic">Thinking: Summarizing text in Sinhala & analyzing financial sentiment...</p>
                                </div>
                            </motion.div>
                        )}

                        {result && (
                            <motion.div
                                key="results"
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                className="space-y-6"
                            >
                                {/* Result Cards Grid */}
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

                                    {/* Summary Card */}
                                    <div className="md:col-span-2 bg-[#121214] border border-white/5 p-8 rounded-[2.5rem] shadow-xl relative overflow-hidden group">
                                        <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:opacity-10 transition-opacity">
                                            <FileText size={120} />
                                        </div>
                                        <div className="flex items-center gap-2 mb-6">
                                            <div className="w-10 h-10 bg-blue-500/10 rounded-xl flex items-center justify-center text-blue-400">
                                                <FileText size={20} />
                                            </div>
                                            <h2 className="text-xl font-bold">සාරාංශය (Summary)</h2>
                                            <InfoTooltip
                                                title="mT5 Summarization"
                                                content="mT5 යනු Google විසින් නිපදවූ බහුභාෂා AI මාදිලියකි. මෙය වාර්තාවේ ඇති වැදගත්ම කරුණු පමණක් වෙන් කර ගනී."
                                            />
                                        </div>
                                        <p className="text-gray-300 text-lg font-sinhala leading-relaxed relative z-10">
                                            {result.abstractive_summary}
                                        </p>
                                    </div>

                                    {/* Sentiment Visualization */}
                                    <div className="bg-[#121214] border border-white/5 p-8 rounded-[2.5rem] shadow-xl relative overflow-hidden group">
                                        <div className="flex items-center gap-2 mb-8 relative z-10">
                                            <div className="w-10 h-10 bg-purple-500/10 rounded-xl flex items-center justify-center text-purple-400">
                                                <BarChart3 size={20} />
                                            </div>
                                            <h2 className="text-xl font-bold">මනෝභාවය (Market Mood)</h2>
                                            <InfoTooltip
                                                title="FinBERT Sentiment"
                                                content="FinBERT යනු මූල්‍ය දත්ත සඳහාම විශේෂිත වූ AI මාදිලියකි. මෙය වෙළඳපල 'ධනාත්මක' ද 'ඍණාත්මක' ද යන්න තීරණය කරයි."
                                            />
                                        </div>

                                        <div className="flex flex-col items-center relative z-10">
                                            {/* Radial Progress Visualization */}
                                            <div className="relative w-48 h-48 mb-6">
                                                <svg className="w-full h-full" viewBox="0 0 100 100">
                                                    {/* Background Circle */}
                                                    <circle
                                                        cx="50" cy="50" r="45"
                                                        fill="none"
                                                        stroke="rgba(255,255,255,0.05)"
                                                        strokeWidth="8"
                                                    />
                                                    {/* Progress Circle (Sentiment Score) */}
                                                    <motion.circle
                                                        cx="50" cy="50" r="45"
                                                        fill="none"
                                                        stroke={
                                                            result.sentiment.label === 'positive' ? '#10b981' :
                                                                result.sentiment.label === 'negative' ? '#ef4444' : '#eab308'
                                                        }
                                                        strokeWidth="8"
                                                        strokeDasharray="283"
                                                        initial={{ strokeDashoffset: 283 }}
                                                        animate={{ strokeDashoffset: 283 - (283 * result.sentiment.score) }}
                                                        transition={{ duration: 1.5, ease: "easeOut" }}
                                                        strokeLinecap="round"
                                                        style={{ transform: 'rotate(-90deg)', transformOrigin: '50% 50%' }}
                                                    />
                                                </svg>

                                                {/* Center Label */}
                                                <div className="absolute inset-0 flex flex-col items-center justify-center">
                                                    <motion.div
                                                        initial={{ scale: 0 }}
                                                        animate={{ scale: 1 }}
                                                        className={`text-3xl font-black ${result.sentiment.label === 'positive' ? 'text-emerald-400' :
                                                            result.sentiment.label === 'negative' ? 'text-red-400' : 'text-yellow-400'
                                                            }`}
                                                    >
                                                        {(result.sentiment.score * 100).toFixed(0)}%
                                                    </motion.div>
                                                    <div className="text-[10px] text-gray-500 uppercase tracking-widest font-bold">Confidence</div>
                                                </div>
                                            </div>

                                            <div className="text-center">
                                                <div className={`text-2xl font-bold mb-1 ${result.sentiment.label === 'positive' ? 'text-emerald-400' :
                                                    result.sentiment.label === 'negative' ? 'text-red-400' : 'text-yellow-400'
                                                    }`}>
                                                    {result.sentiment.label.toUpperCase()}
                                                </div>
                                                <p className="text-xs text-gray-500 max-w-[180px] mx-auto italic">
                                                    {result.sentiment.label === 'positive' ? "වෙළඳපල කෙරෙහි ඉහළ විශ්වාසයක් පවතී." :
                                                        result.sentiment.label === 'negative' ? "වෙළඳපල අවදානම් සහගත තත්වයක පවතී." : "වෙළඳපල මධ්‍යස්ථ මට්ටමක පවතී."}
                                                </p>
                                            </div>
                                        </div>

                                        {/* Background Decorative Gradient */}
                                        <div className={`absolute -bottom-20 -right-20 w-40 h-40 blur-[80px] opacity-20 rounded-full transition-colors duration-500 ${result.sentiment.label === 'positive' ? 'bg-emerald-500' :
                                            result.sentiment.label === 'negative' ? 'bg-red-500' : 'bg-yellow-500'
                                            }`}></div>
                                    </div>

                                    {/* Prediction Insight */}
                                    <div className="bg-[#121214] border border-white/5 p-8 rounded-[2.5rem] shadow-xl">
                                        <div className="flex items-center gap-2 mb-8">
                                            <div className="w-10 h-10 bg-emerald-500/10 rounded-xl flex items-center justify-center text-emerald-400">
                                                <TrendingUp size={20} />
                                            </div>
                                            <h2 className="text-xl font-bold">අනාවැකිය (Forecast)</h2>
                                            <InfoTooltip
                                                title="LSTM Prediction"
                                                content="Long Short-Term Memory (LSTM) යනු දත්තවල රටාවන් (Patterns) හඳුනාගෙන අනාගත මිල ගණන් පුරෝකථනය කරන තාක්ෂණයකි."
                                            />
                                        </div>

                                        <div className="space-y-5">
                                            <div className="flex justify-between items-center p-4 bg-white/5 rounded-2xl">
                                                <span className="text-gray-400 text-sm">පවතින අනුපාතය:</span>
                                                <span className="text-lg font-mono font-bold tracking-tighter">Rs. {result.prediction.current_rate.toFixed(2)}</span>
                                            </div>
                                            <div className="flex justify-between items-center p-4 bg-white/5 rounded-2xl">
                                                <span className="text-gray-400 text-sm">ඉලක්කගත මිල:</span>
                                                <span className="text-lg font-mono font-bold text-emerald-400 tracking-tighter">Rs. {result.prediction.predicted_rate.toFixed(2)}</span>
                                            </div>
                                            {result.prediction.lower_bound && (
                                                <div className="flex justify-between items-center p-4 bg-white/5 rounded-2xl border-t border-white/5">
                                                    <span className="text-gray-400 text-sm italic">පුරෝකථන පරාසය (Range):</span>
                                                    <span className="text-xs font-mono font-bold text-gray-400 tracking-tighter">
                                                        Rs. {result.prediction.lower_bound.toFixed(2)} - {result.prediction.upper_bound.toFixed(2)}
                                                    </span>
                                                </div>
                                            )}
                                        </div>
                                    </div>

                                    {/* Recommendation Card */}
                                    {(() => {
                                        const recommendation = getActionRecommendation(result.sentiment, result.prediction);
                                        return (
                                            <motion.div
                                                initial={{ scale: 0.9, opacity: 0 }}
                                                animate={{ scale: 1, opacity: 1 }}
                                                className={`md:col-span-2 p-8 rounded-[2.5rem] border flex flex-col md:flex-row items-center gap-6 transition-colors shadow-2xl ${recommendation.bg} border-white/5`}
                                            >
                                                <div className="w-16 h-16 rounded-3xl bg-black/40 flex items-center justify-center scale-125 md:scale-100">
                                                    {recommendation.icon}
                                                </div>
                                                <div className="text-center md:text-left">
                                                    <h4 className="text-xs font-bold uppercase tracking-[0.2em] text-gray-400 mb-1">AI Recommendation</h4>
                                                    <p className={`text-2xl font-bold font-sinhala ${recommendation.color}`}>
                                                        {recommendation.text}
                                                    </p>
                                                </div>
                                                <button
                                                    onClick={() => setShowDetails(true)}
                                                    className="md:ml-auto px-8 py-3 bg-black/20 hover:bg-black/40 rounded-full text-xs font-bold transition-all border border-white/5"
                                                >
                                                    විස්තර බලන්න (Details)
                                                </button>
                                            </motion.div>
                                        );
                                    })()}

                                </div>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </div>

            {/* Details Modal */}
            <AnimatePresence>
                {showDetails && result && (
                    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
                        <motion.div
                            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                            onClick={() => setShowDetails(false)}
                            className="absolute inset-0 bg-black/80 backdrop-blur-md"
                        ></motion.div>
                        <motion.div
                            initial={{ opacity: 0, scale: 0.9, y: 20 }}
                            animate={{ opacity: 1, scale: 1, y: 0 }}
                            exit={{ opacity: 0, scale: 0.9, y: 20 }}
                            className="relative w-full max-w-2xl bg-[#121214] border border-white/10 rounded-[2.5rem] shadow-2xl overflow-hidden"
                        >
                            <div className="p-8 border-b border-white/5 flex justify-between items-center">
                                <h3 className="text-2xl font-bold flex items-center gap-3">
                                    <Lightbulb className="text-yellow-400" /> තාක්ෂණික විස්තර (Technical Insights)
                                </h3>
                                <button onClick={() => setShowDetails(false)} className="text-gray-500 hover:text-white">Close</button>
                            </div>
                            <div className="p-8 space-y-6 max-h-[60vh] overflow-y-auto custom-scrollbar">
                                <div className="space-y-4">
                                    <div className="p-4 bg-white/5 rounded-2xl border border-white/5">
                                        <h4 className="text-blue-400 font-bold text-sm mb-2 uppercase tracking-widest flex items-center gap-2">
                                            <FileText size={14} /> mT5 Summarization Engine
                                        </h4>
                                        <p className="text-xs text-gray-400 leading-relaxed font-sinhala">
                                            මෙම සාරාංශනය සකස් කිරීම සඳහා Google mT5 (Multilingual T5) කුඩා මාදිලිය භාවිතා කර ඇත. මෙය වාර්තාවේ මුල් අක්ෂර 1000 ක් විශ්ලේෂණය කර වඩාත් වැදගත් වාක්‍ය ඛණ්ඩ තෝරා ගනී. (Beam Search depth: 5, Repetition Penalty: 2.5)
                                        </p>
                                    </div>

                                    <div className="p-4 bg-white/5 rounded-2xl border border-white/5">
                                        <h4 className="text-purple-400 font-bold text-sm mb-2 uppercase tracking-widest flex items-center gap-2">
                                            <BarChart3 size={14} /> FinBERT Sentiment Metrics
                                        </h4>
                                        <div className="grid grid-cols-2 gap-4">
                                            <div>
                                                <div className="text-[10px] text-gray-500 mb-1">Raw Confident Score</div>
                                                <div className="text-xl font-mono">{(result.sentiment.score * 100).toFixed(4)}%</div>
                                            </div>
                                            <div>
                                                <div className="text-[10px] text-gray-500 mb-1">Market Sentiment Label</div>
                                                <div className="text-xl font-bold uppercase">{result.sentiment.label}</div>
                                            </div>
                                        </div>
                                    </div>

                                    <div className="p-4 bg-white/5 rounded-2xl border border-white/5">
                                        <h4 className="text-emerald-400 font-bold text-sm mb-2 uppercase tracking-widest flex items-center gap-2">
                                            <TrendingUp size={14} /> LSTM Prediction Model
                                        </h4>
                                        <p className="text-xs text-gray-400 leading-relaxed font-sinhala mb-3">
                                            දිගුකාලීන දත්ත රටාවන් හඳුනා ගන්නා LSTM (Long Short-Term Memory) ගණිතමය ආකෘතිය මත පදනම්ව අනාගත මිල මට්ටම පුරෝකථනය කර ඇත.
                                        </p>
                                        <div className="text-[10px] px-3 py-1 bg-emerald-500/10 text-emerald-400 rounded-full inline-block">
                                            Data Fusion: Sentiment + Historical Flow
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <div className="p-8 bg-black/20 border-t border-white/5">
                                <button
                                    onClick={() => setShowDetails(false)}
                                    className="w-full py-4 bg-white text-black font-bold rounded-2xl hover:bg-gray-200 transition-colors"
                                >
                                    තේරුම් ගත්තා (Got it)
                                </button>
                            </div>
                        </motion.div>
                    </div>
                )}
            </AnimatePresence>

            <footer className="mt-20 py-12 text-center text-gray-700 text-[10px] uppercase tracking-[0.3em] font-medium border-t border-white/5 w-full max-w-4xl">
                Built with Antigravity AI • Sinhala Multimodal Intelligence System v2.0
            </footer>
        </div>
    );
};

export default App;
