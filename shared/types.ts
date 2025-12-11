// Spotify Now Playing Types

export interface Artist {
  id: string;
  name: string;
  external_urls: {
    spotify: string;
  };
}

export interface Album {
  id: string;
  name: string;
  images: Array<{
    url: string;
    height: number;
    width: number;
  }>;
  external_urls: {
    spotify: string;
  };
}

export interface Track {
  id: string;
  name: string;
  artists: Artist[];
  album: Album;
  duration_ms: number;
  external_urls: {
    spotify: string;
  };
}

export interface NowPlayingResponse {
  isPlaying: boolean;
  track: Track | null;
  progress_ms: number | null;
  timestamp: number;
}

export interface ApiError {
  error: string;
  message: string;
}
