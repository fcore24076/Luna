import { SkipBack, SkipForward, Play, Pause } from "lucide-react";
import { Button } from "@/components/ui/button";

interface PlayerControlsProps {
  isPlaying: boolean;
  isControlLoading: boolean;
  onPlay: () => void;
  onPause: () => void;
  onNext: () => void;
  onPrevious: () => void;
}

export function PlayerControls({
  isPlaying,
  isControlLoading,
  onPlay,
  onPause,
  onNext,
  onPrevious,
}: PlayerControlsProps) {
  return (
    <>
      <style>{`
        .vinyl-player-controls {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.75rem;
          padding: 1rem 1.5rem;
          background: rgba(255, 255, 255, 0.05);
          backdrop-filter: blur(10px);
          border: 1px solid rgba(255, 255, 255, 0.1);
          border-radius: 999px;
          width: fit-content;
          margin: 0 auto;
        }

        .vinyl-control-btn {
          background: transparent;
          border: none;
          width: 44px;
          height: 44px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          color: white;
          transition: all 0.2s ease;
        }

        .vinyl-control-btn:hover:not(:disabled) {
          background: rgba(255, 255, 255, 0.1);
          transform: scale(1.05);
        }

        .vinyl-control-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        .vinyl-control-btn.play-pause-btn {
          background: #6366f1;
          color: white;
          width: 52px;
          height: 52px;
        }

        .vinyl-control-btn.play-pause-btn:hover:not(:disabled) {
          background: #818cf8;
          transform: scale(1.1);
        }

        @media (max-width: 768px) {
          .vinyl-player-controls {
            gap: 0.5rem;
            padding: 0.75rem 1.25rem;
          }

          .vinyl-control-btn {
            width: 40px;
            height: 40px;
          }

          .vinyl-control-btn.play-pause-btn {
            width: 48px;
            height: 48px;
          }
        }
      `}</style>

      <div className="vinyl-player-controls" data-testid="vinyl-player-controls">
        <button
          className="vinyl-control-btn"
          onClick={onPrevious}
          disabled={isControlLoading}
          data-testid="btn-previous"
          aria-label="Vorheriger Song"
        >
          <SkipBack size={20} />
        </button>

        <button
          className="vinyl-control-btn play-pause-btn"
          onClick={isPlaying ? onPause : onPlay}
          disabled={isControlLoading}
          data-testid="btn-play-pause"
          aria-label={isPlaying ? "Pause" : "Abspielen"}
        >
          {isPlaying ? <Pause size={24} /> : <Play size={24} />}
        </button>

        <button
          className="vinyl-control-btn"
          onClick={onNext}
          disabled={isControlLoading}
          data-testid="btn-next"
          aria-label="Nächster Song"
        >
          <SkipForward size={20} />
        </button>
      </div>
    </>
  );
}
