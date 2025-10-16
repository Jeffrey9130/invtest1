const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface LoginRequest {
  username: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

class APIClient {
  private token: string | null = null;

  setToken(token: string) {
    this.token = token;
    localStorage.setItem('token', token);
  }

  getToken(): string | null {
    if (!this.token) {
      this.token = localStorage.getItem('token');
    }
    return this.token;
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem('token');
  }

  private async request(endpoint: string, options: RequestInit = {}) {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (response.status === 401) {
      this.clearToken();
      window.location.href = '/login';
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || 'Request failed');
    }

    return response.json();
  }

  async login(data: LoginRequest): Promise<TokenResponse> {
    const formData = new URLSearchParams();
    formData.append('username', data.username);
    formData.append('password', data.password);

    const response = await fetch(`${API_URL}/api/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData,
    });

    if (!response.ok) {
      throw new Error('Login failed');
    }

    return response.json();
  }

  async getCurrentUser() {
    return this.request('/api/auth/me');
  }

  async getWarehouseHealth() {
    return this.request('/api/health/warehouse');
  }

  async getScenarios() {
    return this.request('/api/scenarios/');
  }

  async createScenario(data: any) {
    return this.request('/api/scenarios/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getSKUMaster() {
    return this.request('/api/data/sku-master');
  }

  async getWarehouseMaster() {
    return this.request('/api/data/warehouse-master');
  }

  async getCurrentInventory() {
    return this.request('/api/data/current-inventory');
  }

  async getDemandForecast() {
    return this.request('/api/data/demand-forecast');
  }

  async getTransportCost() {
    return this.request('/api/data/transport-cost');
  }

  async getHoldingCost() {
    return this.request('/api/data/holding-cost');
  }

  async getShortageCost() {
    return this.request('/api/data/shortage-cost');
  }

  async getWarehouseCapacity() {
    return this.request('/api/data/warehouse-capacity');
  }

  async uploadData(file: File) {
    const formData = new FormData();
    formData.append('file', file);

    const headers: Record<string, string> = {};
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    const response = await fetch(`${API_URL}/api/data/upload`, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Upload failed' }));
      throw new Error(error.detail || 'Upload failed');
    }

    return response.json();
  }

  async executeSolve(algorithm: string, scenarioId: number) {
    return this.request('/api/solve/execute', {
      method: 'POST',
      body: JSON.stringify({ algorithm, scenario_id: scenarioId }),
    });
  }

  async getSolveHistory() {
    return this.request('/api/solve/history');
  }

  async getSolveResult(id: number) {
    return this.request(`/api/solve/history/${id}`);
  }
}

export const api = new APIClient();
