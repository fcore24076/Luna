import { useState } from "react";
import { Link, useLocation } from "wouter";
import { menuItems } from "@/lib/menuConfig";
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";

export function HamburgerMenu() {
  const [open, setOpen] = useState(false);
  const [location] = useLocation();

  return (
    <>
      <style>{`
        .luna-menu-btn {
          background: rgba(255, 255, 255, 0.05);
          color: #cbd5e1;
          border: 1px solid rgba(255, 255, 255, 0.1);
          border-radius: 12px;
          width: 44px;
          height: 44px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 1.2rem;
          cursor: pointer;
          transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
          backdrop-filter: blur(10px);
        }
        
        .luna-menu-btn:hover {
          color: white;
          transform: translateY(-2px);
          box-shadow: 0 8px 25px rgba(0,0,0,0.3);
          border-color: #6366f1;
          background: #6366f1;
        }
        
        .luna-menu-overlay {
          position: fixed;
          inset: 0;
          background: rgba(0, 0, 0, 0.6);
          backdrop-filter: blur(4px);
          z-index: 1000;
          opacity: 0;
          visibility: hidden;
          transition: all 0.3s ease;
        }
        
        .luna-menu-overlay.open {
          opacity: 1;
          visibility: visible;
        }
        
        .luna-menu-panel {
          position: fixed;
          top: 0;
          left: 0;
          bottom: 0;
          width: 280px;
          background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
          border-right: 1px solid rgba(255, 255, 255, 0.1);
          z-index: 1001;
          transform: translateX(-100%);
          transition: transform 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
          display: flex;
          flex-direction: column;
        }
        
        .luna-menu-panel.open {
          transform: translateX(0);
        }
        
        .luna-menu-header {
          padding: 1.5rem;
          border-bottom: 1px solid rgba(255, 255, 255, 0.1);
          display: flex;
          align-items: center;
          justify-content: space-between;
        }
        
        .luna-menu-logo {
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }
        
        .luna-menu-avatar {
          width: 40px;
          height: 40px;
          border-radius: 50%;
          overflow: hidden;
        }
        
        .luna-menu-avatar img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        
        .luna-menu-title {
          font-size: 1.25rem;
          font-weight: 700;
          color: #f8fafc;
        }
        
        .luna-menu-close {
          background: transparent;
          border: none;
          color: #94a3b8;
          width: 36px;
          height: 36px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          border-radius: 8px;
          transition: all 0.2s ease;
        }
        
        .luna-menu-close:hover {
          background: rgba(255, 255, 255, 0.1);
          color: #f8fafc;
        }
        
        .luna-menu-nav {
          flex: 1;
          padding: 1rem;
          display: flex;
          flex-direction: column;
          gap: 0.25rem;
        }
        
        .luna-menu-item {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          padding: 0.875rem 1rem;
          border-radius: 10px;
          color: #cbd5e1;
          text-decoration: none;
          font-size: 0.95rem;
          font-weight: 500;
          transition: all 0.2s ease;
          cursor: pointer;
        }
        
        .luna-menu-item:hover {
          background: rgba(99, 102, 241, 0.15);
          color: #f8fafc;
        }
        
        .luna-menu-item.active {
          background: rgba(99, 102, 241, 0.25);
          color: #f8fafc;
        }
        
        .luna-menu-item svg {
          width: 20px;
          height: 20px;
          flex-shrink: 0;
        }
        
        @media (max-width: 480px) {
          .luna-menu-btn {
            width: 36px;
            height: 36px;
            font-size: 1rem;
          }
          
          .luna-menu-panel {
            width: 260px;
          }
        }
      `}</style>
      
      <button 
        className="luna-menu-btn" 
        onClick={() => setOpen(true)}
        data-testid="button-hamburger-menu"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <line x1="3" y1="12" x2="21" y2="12"></line>
          <line x1="3" y1="6" x2="21" y2="6"></line>
          <line x1="3" y1="18" x2="21" y2="18"></line>
        </svg>
      </button>
      
      <div 
        className={`luna-menu-overlay ${open ? 'open' : ''}`} 
        onClick={() => setOpen(false)}
      />
      
      <div className={`luna-menu-panel ${open ? 'open' : ''}`}>
        <div className="luna-menu-header">
          <div className="luna-menu-logo">
            <div className="luna-menu-avatar">
              <img src={lunaAvatar} alt="Luna" />
            </div>
            <span className="luna-menu-title">Luna</span>
          </div>
          <button className="luna-menu-close" onClick={() => setOpen(false)}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>
        
        <nav className="luna-menu-nav">
          {menuItems.map((item) => {
            const isActive = location === item.path;
            const Icon = item.icon;
            
            if (item.isLogout) {
              return (
                <div
                  key={item.id}
                  className="luna-menu-item"
                  onClick={async () => {
                    setOpen(false);
                    try {
                      await fetch('/api/logout', { method: 'POST', credentials: 'include' });
                    } catch {}
                    window.location.href = '/api/replit-logout';
                  }}
                  data-testid={`menu-item-${item.id}`}
                >
                  <Icon />
                  {item.label}
                </div>
              );
            }
            
            return (
              <Link key={item.id} href={item.path}>
                <div
                  className={`luna-menu-item ${isActive ? 'active' : ''}`}
                  onClick={() => setOpen(false)}
                  data-testid={`menu-item-${item.id}`}
                >
                  <Icon />
                  {item.label}
                </div>
              </Link>
            );
          })}
        </nav>
      </div>
    </>
  );
}
