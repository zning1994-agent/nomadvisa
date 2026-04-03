"use client";

import { useState, useEffect, useCallback } from "react";
import { api, VisaResult, VisaScore, Destination } from "@/lib/api";

const VISA_TYPE_LABELS: Record<string, string> = {
  tourist: "Tourist",
  digital_nomad: "Digital Nomad Visa",
  freelancer: "Freelancer",
  virtual_work: "Virtual Work",
  ltr: "LTR Visa",
  b211a: "B211A Visa",
  visa_free: "Visa Free",
  premium_visa: "Premium Visa",
  long_stay: "Long Stay",
  e_visa: "E-Visa",
};

const SCORE_COLORS: Record<string, string> = {
  high: "text-green-600",
  medium: "text-yellow-600",
  low: "text-red-500",
};

export default function HomePage() {
  const [origin, setOrigin] = useState("CN");
  const [destination, setDestination] = useState("");
  const [results, setResults] = useState<VisaResult[]>([]);
  const [destinations, setDestinations] = useState<Destination[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searchMode, setSearchMode] = useState<"search" | "score">("search");

  // Auth state
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [user, setUser] = useState<{ email: string } | null>(null);
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");

  const loadDestinations = useCallback(async () => {
    try {
      const data = await api.getDestinations(origin);
      setDestinations(data);
    } catch (e) {
      // ignore
    }
  }, [origin]);

  useEffect(() => {
    loadDestinations();
  }, [loadDestinations]);

  useEffect(() => {
    // Check auth on mount
    if (api.isAuthenticated()) {
      api.me().then((u) => setUser({ email: u.email })).catch(() => api.clearToken());
    }
  }, []);

  async function handleSearch() {
    setLoading(true);
    setError("");
    setResults([]);
    try {
      if (searchMode === "score") {
        const data = await api.getScore(origin, destination || undefined);
        if ("total_score" in data) {
          setResults([{
            id: `${origin}->${destination}:score`,
            origin_country: origin,
            destination_country: data.destination_country,
            destination_name: data.destination_name,
            visa_type: data.visa_type,
            duration_days: data.factors.duration_days,
            duration_days_max: data.factors.duration_days,
            cost_amount: data.factors.cost_amount,
            cost_currency: data.factors.cost_currency,
            cost_note: data.advice,
            application_method: data.factors.application_method,
            processing_days: null,
            income_requirement: data.factors.income_requirement,
            income_currency: null,
            allowed_activities: [],
            restrictions: null,
            renewal_possible: data.factors.renewal_possible,
            freedom_score: data.total_score / 10,
            nomad_friendly: data.breakdown.nomad_friendly / 10,
            cost_of_living: data.breakdown.cost_of_living / 10,
            internet_speed: data.breakdown.internet_speed / 10,
            source_url: null,
            data_confidence: "mock",
            notes: data.advice,
          }]);
        } else {
          // Multiple scores
          setResults([]);
        }
      } else {
        const data = await api.searchVisas(origin, destination || undefined);
        setResults(data.results);
      }
    } catch (e: any) {
      setError(e.message || "Search failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleAuth() {
    setAuthLoading(true);
    setAuthError("");
    try {
      if (authMode === "register") {
        await api.register(email, password);
      } else {
        await api.login(email, password);
      }
      const u = await api.me();
      setUser({ email: u.email });
      setEmail("");
      setPassword("");
    } catch (e: any) {
      setAuthError(e.message);
    } finally {
      setAuthLoading(false);
    }
  }

  function handleLogout() {
    api.clearToken();
    setUser(null);
  }

  function scoreColor(score: number): string {
    if (score >= 80) return "text-green-600";
    if (score >= 65) return "text-yellow-600";
    return "text-red-500";
  }

  function scoreBg(score: number): string {
    if (score >= 80) return "bg-green-50 border-green-200";
    if (score >= 65) return "bg-yellow-50 border-yellow-200";
    return "bg-red-50 border-red-200";
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">🌍 NomadVisa</h1>
            <p className="text-sm text-slate-500">Digital Nomad Visa Search & Scoring</p>
          </div>
          <div className="flex items-center gap-3">
            {user ? (
              <div className="flex items-center gap-3">
                <span className="text-sm text-slate-600">{user.email}</span>
                <button onClick={handleLogout} className="text-sm text-red-500 hover:underline">Logout</button>
              </div>
            ) : (
              <div className="flex items-center gap-2 text-sm">
                <input
                  type="email"
                  placeholder="Email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="border border-slate-300 rounded px-2 py-1 text-sm w-36"
                />
                <input
                  type="password"
                  placeholder="Password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="border border-slate-300 rounded px-2 py-1 text-sm w-28"
                />
                <button
                  onClick={handleAuth}
                  disabled={authLoading}
                  className="bg-blue-600 text-white px-3 py-1 rounded text-sm hover:bg-blue-700 disabled:opacity-50"
                >
                  {authMode === "register" ? "Sign Up" : "Login"}
                </button>
                <button
                  onClick={() => setAuthMode(authMode === "login" ? "register" : "login")}
                  className="text-slate-500 text-xs hover:underline"
                >
                  {authMode === "login" ? "Register" : "Login"}
                </button>
              </div>
            )}
          </div>
        </div>
        {authError && <p className="text-red-500 text-sm px-4 pb-2">{authError}</p>}
      </header>

      <div className="max-w-6xl mx-auto px-4 py-8">
        {/* Search Panel */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 mb-8">
          <h2 className="text-lg font-semibold text-slate-800 mb-4">🔍 Find Your Visa</h2>

          {/* Mode Toggle */}
          <div className="flex gap-2 mb-4">
            <button
              onClick={() => setSearchMode("search")}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
                searchMode === "search"
                  ? "bg-blue-600 text-white"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              Visa Search
            </button>
            <button
              onClick={() => setSearchMode("score")}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
                searchMode === "score"
                  ? "bg-purple-600 text-white"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              🏆 Nomad Score
            </button>
          </div>

          {/* Search Inputs */}
          <div className="flex flex-wrap gap-3 items-end">
            <div>
              <label className="block text-xs text-slate-500 mb-1">From (Origin)</label>
              <select
                value={origin}
                onChange={(e) => { setOrigin(e.target.value); setDestination(""); }}
                className="border border-slate-300 rounded-lg px-3 py-2 text-sm w-32"
              >
                <option value="CN">🇨🇳 China</option>
                <option value="US">🇺🇸 USA</option>
                <option value="GB">🇬🇧 UK</option>
                <option value="DE">🇩🇪 Germany</option>
                <option value="FR">🇫🇷 France</option>
                <option value="JP">🇯🇵 Japan</option>
                <option value="AU">🇦🇺 Australia</option>
              </select>
            </div>

            <div>
              <label className="block text-xs text-slate-500 mb-1">To (Destination)</label>
              <select
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                className="border border-slate-300 rounded-lg px-3 py-2 text-sm w-48"
              >
                <option value="">— All Countries —</option>
                {destinations.map((d) => (
                  <option key={d.code} value={d.code}>{d.name}</option>
                ))}
              </select>
            </div>

            <button
              onClick={handleSearch}
              disabled={loading}
              className="bg-blue-600 text-white px-6 py-2 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 flex items-center gap-2"
            >
              {loading ? "Searching..." : searchMode === "score" ? "Get Score" : "Search"}
            </button>
          </div>

          <p className="text-xs text-slate-400 mt-3">
            Free tier: 5 searches/day (login required for tracking)
          </p>
        </div>

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-4 mb-6">
            <p className="text-red-600 text-sm">{error}</p>
          </div>
        )}

        {/* Results */}
        {results.length > 0 && (
          <div>
            <h3 className="text-lg font-semibold text-slate-800 mb-4">
              {searchMode === "score" ? "🏆 Nomad Scores" : "📋 Search Results"} — {results.length} found
            </h3>
            <div className="space-y-4">
              {results.map((visa) => {
                const score = visa.freedom_score * 10;
                const scoreClass = scoreColor(score);
                const scoreBgClass = scoreBg(score);

                return (
                  <div key={visa.id} className={`rounded-xl border p-5 ${scoreBgClass}`}>
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <h4 className="text-lg font-semibold text-slate-900">{visa.destination_name}</h4>
                          <span className="text-xs bg-slate-200 text-slate-600 px-2 py-0.5 rounded-full">
                            {VISA_TYPE_LABELS[visa.visa_type] || visa.visa_type}
                          </span>
                          <span className="text-xs bg-orange-100 text-orange-600 px-2 py-0.5 rounded-full">
                            {visa.data_confidence}
                          </span>
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-3">
                          <div className="bg-white bg-opacity-60 rounded-lg p-3">
                            <p className="text-xs text-slate-500">Duration</p>
                            <p className="text-sm font-semibold text-slate-800">
                              {visa.duration_days}
                              {visa.duration_days_max && visa.duration_days_max !== visa.duration_days
                                ? `–${visa.duration_days_max}`
                                : ""} days
                            </p>
                          </div>
                          <div className="bg-white bg-opacity-60 rounded-lg p-3">
                            <p className="text-xs text-slate-500">Cost</p>
                            <p className="text-sm font-semibold text-slate-800">
                              {visa.cost_amount === 0 ? "FREE" : `${visa.cost_amount} ${visa.cost_currency}`}
                            </p>
                          </div>
                          <div className="bg-white bg-opacity-60 rounded-lg p-3">
                            <p className="text-xs text-slate-500">Method</p>
                            <p className="text-sm font-semibold text-slate-800">{visa.application_method}</p>
                          </div>
                          <div className="bg-white bg-opacity-60 rounded-lg p-3">
                            <p className="text-xs text-slate-500">Renewable</p>
                            <p className="text-sm font-semibold text-slate-800">
                              {visa.renewal_possible ? "✅ Yes" : "❌ No"}
                            </p>
                          </div>
                        </div>

                        {visa.income_requirement && (
                          <p className="text-sm text-slate-600 mt-2">
                            💰 Income required: {visa.income_requirement.toLocaleString()} {visa.income_currency || ""}/mo
                          </p>
                        )}

                        {visa.cost_note && (
                          <p className="text-sm text-slate-500 mt-1">📝 {visa.cost_note}</p>
                        )}

                        {visa.notes && searchMode === "score" && (
                          <p className="text-sm text-slate-700 mt-2 italic">{visa.notes}</p>
                        )}

                        {visa.nomad_friendly && visa.cost_of_living && visa.internet_speed && (
                          <div className="flex gap-4 mt-3 text-xs text-slate-500">
                            <span>🏝 Nomad Score: {visa.nomad_friendly}/10</span>
                            <span>💵 Cost: {visa.cost_of_living}/10</span>
                            <span>📶 Internet: {visa.internet_speed}/10</span>
                          </div>
                        )}
                      </div>

                      {/* Score Badge */}
                      <div className="text-center">
                        <div className={`text-3xl font-bold ${scoreClass}`}>{score.toFixed(0)}</div>
                        <div className="text-xs text-slate-400">/100</div>
                        <div className="text-xs text-slate-400 mt-1">Freedom</div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Empty State */}
        {!loading && results.length === 0 && !error && (
          <div className="text-center py-20">
            <div className="text-6xl mb-4">🌏</div>
            <h3 className="text-xl font-semibold text-slate-700 mb-2">Ready to explore?</h3>
            <p className="text-slate-500">Search for visa options from {origin} to any destination</p>
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="border-t border-slate-200 mt-16 py-6 text-center text-sm text-slate-400">
        NomadVisa MVP · Data for demonstration only · Always verify with official sources
      </footer>
    </main>
  );
}
