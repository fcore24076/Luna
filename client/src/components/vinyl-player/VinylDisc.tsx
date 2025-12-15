import { Music } from "lucide-react";

interface VinylDiscProps {
  albumImage: string | undefined;
  isPlaying: boolean;
}

export function VinylDisc({ albumImage, isPlaying }: VinylDiscProps) {
  return (
    <>
      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }

        .vinyl-container {
          position: relative;
          width: 280px;
          height: 280px;
          margin: 0 auto;
        }

        .vinyl-disc {
          width: 100%;
          height: 100%;
          border-radius: 50%;
          background: radial-gradient(
            circle,
            #1a1a1a 0%,
            #0a0a0a 30%,
            #000 60%,
            #1a1a1a 100%
          );
          box-shadow:
            0 0 0 2px rgba(255,255,255,0.1),
            0 8px 30px rgba(0,0,0,0.6),
            inset 0 0 60px rgba(0,0,0,0.8);
          position: relative;
          animation: spin 3s linear infinite;
          animation-play-state: paused;
          will-change: transform;
        }

        .vinyl-disc.playing {
          animation-play-state: running;
        }

        .vinyl-grooves {
          position: absolute;
          inset: 0;
          border-radius: 50%;
          background: repeating-radial-gradient(
            circle,
            transparent 0px,
            transparent 2px,
            rgba(255,255,255,0.03) 2px,
            rgba(255,255,255,0.03) 4px
          );
          pointer-events: none;
        }

        .album-center {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          width: 140px;
          height: 140px;
          border-radius: 50%;
          overflow: hidden;
          border: 3px solid rgba(255,255,255,0.2);
          box-shadow: 0 4px 20px rgba(0,0,0,0.5);
          background: rgba(30, 41, 59, 0.9);
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .album-center img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .album-center-fallback {
          color: rgba(255,255,255,0.4);
        }

        .center-hole {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          width: 24px;
          height: 24px;
          border-radius: 50%;
          background: #000;
          border: 1px solid rgba(255,255,255,0.3);
          z-index: 10;
          box-shadow: inset 0 2px 5px rgba(0,0,0,0.8);
        }

        @media (min-width: 768px) {
          .vinyl-container {
            width: 400px;
            height: 400px;
          }

          .album-center {
            width: 200px;
            height: 200px;
          }

          .center-hole {
            width: 32px;
            height: 32px;
          }
        }
      `}</style>

      <div className="vinyl-container" data-testid="vinyl-disc-container">
        <div className={`vinyl-disc ${isPlaying ? 'playing' : ''}`} data-testid="vinyl-disc">
          <div className="vinyl-grooves"></div>
          <div className="album-center">
            {albumImage ? (
              <img src={albumImage} alt="Album Cover" />
            ) : (
              <div className="album-center-fallback">
                <Music size={48} />
              </div>
            )}
          </div>
          <div className="center-hole"></div>
        </div>
      </div>
    </>
  );
}
