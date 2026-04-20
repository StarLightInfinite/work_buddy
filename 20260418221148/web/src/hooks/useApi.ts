import { useState, useEffect, useCallback } from 'react';

const API_BASE_URL = 'http://localhost:8000';

export function useGameData(params?: {
  platform?: string;
  game_id?: string;
  start_date?: string;
  end_date?: string;
  limit?: number;
}) {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const queryParams = new URLSearchParams();
      if (params?.platform) queryParams.append('platform', params.platform);
      if (params?.game_id) queryParams.append('game_id', params.game_id);
      if (params?.start_date) queryParams.append('start_date', params.start_date);
      if (params?.end_date) queryParams.append('end_date', params.end_date);
      if (params?.limit) queryParams.append('limit', params.limit.toString());
      
      const response = await fetch(`${API_BASE_URL}/api/data?${queryParams}`);
      if (!response.ok) throw new Error('Failed to fetch data');
      
      const result = await response.json();
      setData(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }, [params?.platform, params?.game_id, params?.start_date, params?.end_date, params?.limit]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return { data, loading, error, refetch: fetchData };
}

export function usePlatforms() {
  const [platforms, setPlatforms] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const fetchPlatforms = async () => {
      setLoading(true);
      try {
        const response = await fetch(`${API_BASE_URL}/api/platforms`);
        if (response.ok) {
          const data = await response.json();
          setPlatforms(data);
        }
      } catch (err) {
        console.error('Failed to fetch platforms:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchPlatforms();
  }, []);

  return { platforms, loading };
}

export function usePlatformStats() {
  const [stats, setStats] = useState([]);
  const [loading, setLoading] = useState(false);

  const fetchStats = useCallback(async () => {
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/stats/platforms`);
      if (response.ok) {
        const data = await response.json();
        setStats(data);
      }
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStats();
  }, [fetchStats]);

  return { stats, loading, refetch: fetchStats };
}

export async function triggerScrape(platform: string, game_id?: string, url?: string) {
  const response = await fetch(`${API_BASE_URL}/api/scrape`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ platform, game_id, url }),
  });
  
  if (!response.ok) throw new Error('Scrape failed');
  return response.json();
}

export async function triggerScrapeAll() {
  const response = await fetch(`${API_BASE_URL}/api/scrape/all`, {
    method: 'POST',
  });
  
  if (!response.ok) throw new Error('Scrape all failed');
  return response.json();
}
