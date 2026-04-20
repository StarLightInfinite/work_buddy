export interface GameData {
  id: number;
  platform: string;
  game_name: string | null;
  game_id: string;
  collection_time: string;
  reserve_count: number | null;
  download_count: number | null;
  rating: number | null;
  game_size: string | null;
  rank: number | null;
  comment_count: number | null;
  follow_count: number | null;
  update_time: string | null;
  created_at: string;
}

export interface PlatformStats {
  platform: string;
  game_count: number;
  latest_collection: string | null;
}

export interface ScrapeResult {
  platform: string;
  status: string;
  message?: string;
}

export interface ApiResponse<T> {
  data: T;
  message?: string;
}
