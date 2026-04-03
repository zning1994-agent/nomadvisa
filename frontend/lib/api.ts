"use client";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface VisaResult {
  id: string;
  origin_country: string;
  destination_country: string;
  destination_name: string;
  visa_type: string;
  duration_days: number;
  duration_days_max: number | null;
  cost_amount: number;
  cost_currency: string;
  cost_note: string | null;
  application_method: string;
  processing_days: number | null;
  income_requirement: number | null;
  income_currency: string | null;
  allowed_activities: string[];
  restrictions: string | null;
  renewal_possible: boolean;
  freedom_score: number;
  nomad_friendly: number | null;
  cost_of_living: number | null;
  internet_speed: number | null;
  source_url: string | null;
  data_confidence: string;
  notes: string | null;
}

export interface VisaSearchResponse {
  total: number;
  results: VisaResult[];
}

export interface VisaScore {
  destination_country: string;
  destination_name: string;
  visa_type: string;
  total_score: number;
  breakdown: {
    freedom_score: number;
    nomad_friendly: number;
    cost_of_living: number;
    internet_speed: number;
  };
  factors: {
    duration_days: number;
    cost_amount: number;
    cost_currency: string;
    application_method: string;
    income_requirement: number | null;
    renewal_possible: boolean;
  };
  advice: string;
}

export interface Destination {
  code: string;
  name: string;
}

export interface AuthUser {
  id: number;
  email: string;
  created_at: string;
}

class ApiClient {
  private token: string | null = null;

  constructor() {
    if (typeof window !== "undefined") {
      this.token = localStorage.getItem("nomadvisa_token");
    }
  }

  setToken(token: string) {
    this.token = token;
    if (typeof window !== "undefined") {
      localStorage.setItem("nomadvisa_token", token);
    }
  }

  clearToken() {
    this.token = null;
    if (typeof window !== "undefined") {
      localStorage.removeItem("nomadvisa_token");
    }
  }

  private headers(): Record<string, string> {
    const h: Record<string, string> = {
      "Content-Type": "application/json",
    };
    if (this.token) {
      h["Authorization"] = `Bearer ${this.token}`;
    }
    return h;
  }

  async register(email: string, password: string) {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: "POST",
      headers: this.headers(),
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Registration failed");
    }
    const data = await res.json();
    this.setToken(data.access_token);
    return data;
  }

  async login(email: string, password: string) {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: this.headers(),
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Login failed");
    }
    const data = await res.json();
    this.setToken(data.access_token);
    return data;
  }

  async me(): Promise<AuthUser> {
    const res = await fetch(`${API_BASE}/auth/me`, {
      headers: this.headers(),
    });
    if (!res.ok) throw new Error("Not authenticated");
    return res.json();
  }

  async searchVisas(origin: string, destination?: string, visaType?: string): Promise<VisaSearchResponse> {
    const params = new URLSearchParams({ origin });
    if (destination) params.set("destination", destination);
    if (visaType) params.set("visa_type", visaType);
    const res = await fetch(`${API_BASE}/visas/search?${params}`, {
      headers: this.headers(),
    });
    if (res.status === 429) {
      const err = await res.json();
      throw new Error(err.detail?.message || "Daily search limit reached");
    }
    if (!res.ok) throw new Error("Search failed");
    return res.json();
  }

  async getDestinations(origin: string): Promise<Destination[]> {
    const res = await fetch(`${API_BASE}/visas/destinations?origin=${origin}`, {
      headers: this.headers(),
    });
    if (!res.ok) throw new Error("Failed to load destinations");
    return res.json();
  }

  async getScore(origin: string, destination?: string): Promise<VisaScore | { scores: VisaScore[]; total: number }> {
    const params = new URLSearchParams({ origin });
    if (destination) params.set("destination", destination);
    const res = await fetch(`${API_BASE}/visas/score?${params}`, {
      headers: this.headers(),
    });
    if (res.status === 429) throw new Error("Daily search limit reached");
    if (!res.ok) throw new Error("Score lookup failed");
    return res.json();
  }

  isAuthenticated(): boolean {
    return !!this.token;
  }
}

export const api = new ApiClient();
