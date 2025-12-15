interface TonearmProps {
  isPlaying: boolean;
}

export function Tonearm({ isPlaying }: TonearmProps) {
  return (
    <>
      <style>{`
        .tonearm-container {
          position: absolute;
          top: -20px;
          right: 20px;
          width: 200px;
          height: 300px;
          z-index: 10;
          pointer-events: none;
        }

        .tonearm {
          transform-origin: 85% 10%;
          transform: rotate(-30deg);
          transition: transform 0.8s cubic-bezier(0.4, 0.0, 0.2, 1);
          filter: drop-shadow(0 4px 10px rgba(0,0,0,0.4));
        }

        .tonearm.active {
          transform: rotate(-5deg);
        }

        @media (max-width: 768px) {
          .tonearm-container {
            top: -15px;
            right: 15px;
            width: 160px;
            height: 240px;
          }
        }
      `}</style>

      <div className="tonearm-container" data-testid="tonearm-container">
        <svg
          className={`tonearm ${isPlaying ? 'active' : ''}`}
          viewBox="0 0 200 300"
          data-testid="tonearm"
          aria-label="Tonarm"
        >
          {/* Base/Pivot */}
          <circle
            cx="170"
            cy="30"
            r="12"
            fill="#6366f1"
            stroke="rgba(255,255,255,0.2)"
            strokeWidth="1"
          />
          <circle
            cx="170"
            cy="30"
            r="6"
            fill="rgba(255,255,255,0.1)"
          />

          {/* Arm */}
          <path
            d="M 170 30 Q 160 120 100 220"
            stroke="#cbd5e1"
            strokeWidth="5"
            fill="none"
            strokeLinecap="round"
          />
          <path
            d="M 170 30 Q 160 120 100 220"
            stroke="rgba(255,255,255,0.4)"
            strokeWidth="2"
            fill="none"
            strokeLinecap="round"
          />

          {/* Headshell */}
          <ellipse
            cx="100"
            cy="220"
            rx="8"
            ry="12"
            fill="#94a3b8"
            stroke="rgba(255,255,255,0.3)"
            strokeWidth="1"
          />

          {/* Cartridge */}
          <rect
            x="96"
            y="228"
            width="8"
            height="12"
            fill="#64748b"
            stroke="rgba(255,255,255,0.2)"
            strokeWidth="1"
          />

          {/* Stylus/Needle */}
          <line
            x1="100"
            y1="240"
            x2="100"
            y2="260"
            stroke="#ec4899"
            strokeWidth="2"
            strokeLinecap="round"
          />
          <circle
            cx="100"
            cy="260"
            r="2.5"
            fill="#ec4899"
          />
        </svg>
      </div>
    </>
  );
}
