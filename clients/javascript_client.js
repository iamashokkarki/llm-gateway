class LLMGatewayClient {
    /**
     * Initialize client
     * @param {string} baseUrl - Base URL of API
     * @param {string} apiKey - Optional API key
     */
    constructor(baseUrl = 'http://localhost:8000', apiKey = null) {
        this.baseUrl = baseUrl.replace(/\/$/, '');
        this.apiKey = apiKey;
    }

    /**
     * Send chat request
     * @param {string} prompt - Your question
     * @param {Object} options - Additional options
     * @returns {Promise<ChatResponse>}
     */
    async chat(prompt, options = {}) {
        const {
            provider = null,
            model = null,
            budget = 'balanced',
            userId = null
        } = options;

        const payload = {
            prompt,
            budget
        };

        if (provider) payload.provider = provider;
        if (model) payload.model = model;
        if (userId) payload.user_id = userId;

        const response = await this._request('POST', '/chat', payload);
        
        return new ChatResponse(response);
    }

    /**
     * Get system statistics
     * @returns {Promise<Object>}
     */
    async getStats() {
        return this._request('GET', '/stats');
    }

    /**
     * Get user status
     * @param {string} userId - User ID
     * @returns {Promise<Object>}
     */
    async getUserStatus(userId) {
        return this._request('GET', `/user/${userId}/status`);
    }

    /**
     * Check system health
     * @returns {Promise<Object>}
     */
    async getHealth() {
        return this._request('GET', '/health');
    }

    /**
     * Clear cache (requires admin key)
     * @param {string} adminKey - Admin key
     * @returns {Promise<Object>}
     */
    async clearCache(adminKey) {
        return this._request('POST', '/cache/clear', null, {
            'X-Admin-Key': adminKey
        });
    }

    /**
     * Internal request method
     * @private
     */
    async _request(method, path, body = null, headers = {}) {
        const url = `${this.baseUrl}${path}`;
        
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
                ...headers
            }
        };

        if (this.apiKey) {
            options.headers['Authorization'] = `Bearer ${this.apiKey}`;
        }

        if (body) {
            options.body = JSON.stringify(body);
        }

        const response = await fetch(url, options);
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(`API Error: ${error.message || response.statusText}`);
        }

        return response.json();
    }
}


class ChatResponse {
    constructor(data) {
        this.text = data.response || '';
        this.provider = data.provider || '';
        this.model = data.model || '';
        this.cost = data.cost_usd || 0;
        this.tokens = data.tokens || {};
        this.cached = data.cached || false;
        this.latencyMs = data.latency_ms || 0;
        this.routing = data.routing || null;
        this._raw = data;
    }

    toString() {
        return this.text;
    }
}

/**
 * Convenience function for quick usage
 * @param {string} prompt - Your question
 * @param {Object} options - Options
 * @returns {Promise<ChatResponse>}
 */
async function chat(prompt, options = {}) {
    const client = new LLMGatewayClient();
    return client.chat(prompt, options);
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        LLMGatewayClient,
        ChatResponse,
        chat
    };
}