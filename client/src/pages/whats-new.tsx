import { HamburgerMenu } from "@/components/hamburger-menu";
import { changelog } from "@/lib/changelog";
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";

export default function WhatsNew() {
  return (
    <>
      <style>{`
        .luna-whats-new,
        .luna-whats-new *,
        .luna-whats-new *::before,
        .luna-whats-new *::after {
          box-sizing: border-box;
        }
        
        .luna-whats-new {
          --primary-color: #6366f1;
          --primary-light: #818cf8;
          --secondary-color: #1e293b;
          --bg-color: #0f172a;
          --text-color: #f8fafc;
          --text-light: #cbd5e1;
          --text-muted: #94a3b8;
          --card-bg: rgba(30, 41, 59, 0.8);
          --glass-border: rgba(255, 255, 255, 0.1);
          
          font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', sans-serif;
          background: var(--bg-color);
          background-image: 
            radial-gradient(circle at 20% 50%, rgba(99, 102, 241, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(236, 72, 153, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 40% 80%, rgba(139, 92, 246, 0.2) 0%, transparent 50%);
          background-attachment: fixed;
          color: var(--text-color);
          display: flex;
          flex-direction: column;
          min-height: 100vh;
          min-height: 100dvh;
        }

        .luna-whats-new-header {
          padding: 1.5rem 2rem;
          display: flex;
          align-items: center;
          gap: 1rem;
          position: relative;
          z-index: 100;
        }
        
        .luna-whats-new-logo {
          display: flex;
          align-items: center;
          gap: 0.8rem;
          flex: 1;
          justify-content: center;
        }
        
        .luna-whats-new-logo-icon {
          width: 48px;
          height: 48px;
          border-radius: 50%;
          overflow: hidden;
        }
        
        .luna-whats-new-logo-icon img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        
        .luna-whats-new-logo-text {
          font-size: 1.8rem;
          font-weight: 800;
          color: var(--text-color);
          letter-spacing: -1px;
        }
        
        .luna-whats-new-spacer {
          width: 44px;
        }

        .luna-whats-new-main {
          flex: 1;
          padding: 1rem 1.5rem 2rem;
          max-width: 700px;
          margin: 0 auto;
          width: 100%;
          overflow-y: auto;
        }

        .luna-whats-new-title {
          font-size: 1.5rem;
          font-weight: 700;
          color: var(--text-color);
          margin-bottom: 1.5rem;
          text-align: center;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.5rem;
        }

        .luna-whats-new-title svg {
          color: var(--primary-color);
        }

        .luna-changelog-card {
          background: var(--card-bg);
          border: 1px solid var(--glass-border);
          border-radius: 16px;
          padding: 1.5rem;
          margin-bottom: 1.25rem;
          backdrop-filter: blur(10px);
        }

        .luna-changelog-header {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          margin-bottom: 0.75rem;
          flex-wrap: wrap;
        }

        .luna-changelog-badge {
          background: rgba(99, 102, 241, 0.2);
          color: var(--primary-light);
          padding: 0.25rem 0.625rem;
          border-radius: 6px;
          font-size: 0.75rem;
          font-weight: 600;
        }

        .luna-changelog-date {
          display: flex;
          align-items: center;
          gap: 0.375rem;
          font-size: 0.8rem;
          color: var(--text-muted);
        }

        .luna-changelog-date svg {
          width: 14px;
          height: 14px;
        }

        .luna-changelog-title {
          font-size: 1.2rem;
          font-weight: 600;
          color: var(--text-color);
          margin-bottom: 0.375rem;
        }

        .luna-changelog-desc {
          font-size: 0.9rem;
          color: var(--text-muted);
          margin-bottom: 1rem;
        }

        .luna-changelog-changes {
          list-style: none;
          padding: 0;
          margin: 0;
        }

        .luna-changelog-change {
          display: flex;
          align-items: flex-start;
          gap: 0.625rem;
          padding: 0.5rem 0;
          font-size: 0.9rem;
          color: var(--text-light);
        }

        .luna-changelog-change svg {
          color: var(--primary-color);
          width: 18px;
          height: 18px;
          flex-shrink: 0;
          margin-top: 2px;
        }

        @media (max-width: 480px) {
          .luna-whats-new-header {
            padding: 0.8rem 1rem;
          }
          
          .luna-whats-new-logo-text {
            font-size: 1.3rem;
          }
          
          .luna-whats-new-logo-icon {
            width: 32px;
            height: 32px;
          }
          
          .luna-whats-new-spacer {
            width: 36px;
          }
          
          .luna-whats-new-main {
            padding: 1rem;
          }
          
          .luna-changelog-card {
            padding: 1.25rem;
          }
        }
      `}</style>
      
      <div className="luna-whats-new">
        <header className="luna-whats-new-header">
          <HamburgerMenu />
          <div className="luna-whats-new-logo">
            <div className="luna-whats-new-logo-icon">
              <img src={lunaAvatar} alt="Luna" />
            </div>
            <span className="luna-whats-new-logo-text">Luna</span>
          </div>
          <div className="luna-whats-new-spacer" />
        </header>

        <main className="luna-whats-new-main">
          <h1 className="luna-whats-new-title" data-testid="text-whats-new-title">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/>
              <path d="M5 3v4"/>
              <path d="M19 17v4"/>
              <path d="M3 5h4"/>
              <path d="M17 19h4"/>
            </svg>
            Was gibt's Neues?
          </h1>
          
          {changelog.map((entry, index) => (
            <div key={entry.version} className="luna-changelog-card" data-testid={`changelog-entry-${index}`}>
              <div className="luna-changelog-header">
                <span className="luna-changelog-badge">v{entry.version}</span>
                <span className="luna-changelog-date">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                    <line x1="16" y1="2" x2="16" y2="6"></line>
                    <line x1="8" y1="2" x2="8" y2="6"></line>
                    <line x1="3" y1="10" x2="21" y2="10"></line>
                  </svg>
                  {entry.date}
                </span>
              </div>
              <h2 className="luna-changelog-title">{entry.title}</h2>
              <p className="luna-changelog-desc">{entry.description}</p>
              <ul className="luna-changelog-changes">
                {entry.changes.map((change, changeIndex) => (
                  <li key={changeIndex} className="luna-changelog-change">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                      <polyline points="22 4 12 14.01 9 11.01"></polyline>
                    </svg>
                    <span>{change}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </main>
      </div>
    </>
  );
}
