import { useQuery, useMutation } from "@tanstack/react-query";
import { useToast } from "@/hooks/use-toast";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { HamburgerMenu } from "@/components/hamburger-menu";
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";
import { useState } from "react";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";

interface MemoryEntry {
  id: string;
  userId: string;
  key: string;
  value: string;
  createdAt: string | null;
  updatedAt: string | null;
}

interface MemoryListResponse {
  entries: MemoryEntry[];
}

export default function Memory() {
  const { toast } = useToast();
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editValue, setEditValue] = useState("");
  const [deleteId, setDeleteId] = useState<string | null>(null);
  const [newKey, setNewKey] = useState("");
  const [newValue, setNewValue] = useState("");
  const [showAddForm, setShowAddForm] = useState(false);

  const { data: memoryData, isLoading } = useQuery<MemoryListResponse>({
    queryKey: ["/api/memory"],
  });

  const createMutation = useMutation({
    mutationFn: async (data: { key: string; value: string }) => {
      return apiRequest("POST", "/api/memory", data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/memory"] });
      toast({
        title: "Gespeichert",
        description: "Neue Erinnerung wurde hinzugefügt.",
      });
      setNewKey("");
      setNewValue("");
      setShowAddForm(false);
    },
    onError: () => {
      toast({
        title: "Fehler",
        description: "Erinnerung konnte nicht gespeichert werden.",
        variant: "destructive",
      });
    },
  });

  const updateMutation = useMutation({
    mutationFn: async ({ id, value }: { id: string; value: string }) => {
      return apiRequest("PUT", `/api/memory/${id}`, { value });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/memory"] });
      toast({
        title: "Aktualisiert",
        description: "Erinnerung wurde aktualisiert.",
      });
      setEditingId(null);
      setEditValue("");
    },
    onError: () => {
      toast({
        title: "Fehler",
        description: "Erinnerung konnte nicht aktualisiert werden.",
        variant: "destructive",
      });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: async (id: string) => {
      return apiRequest("DELETE", `/api/memory/${id}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/memory"] });
      toast({
        title: "Gelöscht",
        description: "Erinnerung wurde gelöscht.",
      });
      setDeleteId(null);
    },
    onError: () => {
      toast({
        title: "Fehler",
        description: "Erinnerung konnte nicht gelöscht werden.",
        variant: "destructive",
      });
    },
  });

  const handleEdit = (entry: MemoryEntry) => {
    setEditingId(entry.id);
    setEditValue(entry.value);
  };

  const handleSaveEdit = () => {
    if (editingId && editValue.trim()) {
      updateMutation.mutate({ id: editingId, value: editValue.trim() });
    }
  };

  const handleCancelEdit = () => {
    setEditingId(null);
    setEditValue("");
  };

  const handleDelete = (id: string) => {
    setDeleteId(id);
  };

  const confirmDelete = () => {
    if (deleteId) {
      deleteMutation.mutate(deleteId);
    }
  };

  const handleCreate = () => {
    if (newKey.trim() && newValue.trim()) {
      createMutation.mutate({ key: newKey.trim(), value: newValue.trim() });
    }
  };

  return (
    <>
      <style>{`
        .luna-memory,
        .luna-memory *,
        .luna-memory *::before,
        .luna-memory *::after {
          box-sizing: border-box;
        }

        .luna-memory {
          --primary-color: #a78bfa;
          --primary-light: #c4b5fd;
          --secondary-color: #1e293b;
          --bg-color: #0f172a;
          --text-color: #f8fafc;
          --text-light: #cbd5e1;
          --text-muted: #94a3b8;
          --card-bg: rgba(30, 41, 59, 0.8);
          --input-bg: rgba(15, 23, 42, 0.8);
          --glass-border: rgba(255, 255, 255, 0.1);

          font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', sans-serif;
          background: var(--bg-color);
          background-image:
            radial-gradient(circle at 20% 50%, rgba(167, 139, 250, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(236, 72, 153, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 40% 80%, rgba(139, 92, 246, 0.2) 0%, transparent 50%);
          background-attachment: fixed;
          color: var(--text-color);
          display: flex;
          flex-direction: column;
          min-height: 100vh;
        }

        .luna-memory-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 1.5rem 2rem;
          border-bottom: 1px solid var(--glass-border);
          backdrop-filter: blur(10px);
          background: rgba(15, 23, 42, 0.6);
        }

        .luna-memory-logo {
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }

        .luna-memory-logo-icon {
          width: 40px;
          height: 40px;
          border-radius: 50%;
          overflow: hidden;
        }

        .luna-memory-logo-icon img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .luna-memory-logo-text {
          font-size: 1.25rem;
          font-weight: 700;
          color: var(--text-color);
        }

        .luna-memory-spacer {
          width: 44px;
        }

        .luna-memory-main {
          flex: 1;
          padding: 2rem;
          max-width: 800px;
          width: 100%;
          margin: 0 auto;
        }

        .luna-memory-title {
          font-size: 2rem;
          font-weight: 700;
          margin-bottom: 2rem;
          color: var(--text-color);
        }

        .luna-memory-card {
          background: var(--card-bg);
          backdrop-filter: blur(10px);
          border: 1px solid var(--glass-border);
          border-radius: 16px;
          padding: 1.5rem;
          margin-bottom: 1.5rem;
        }

        .luna-memory-card-title {
          font-size: 1.25rem;
          font-weight: 600;
          margin-bottom: 0.5rem;
          color: var(--text-color);
        }

        .luna-memory-card-desc {
          font-size: 0.875rem;
          color: var(--text-muted);
          margin-bottom: 1.5rem;
        }

        .luna-memory-field {
          margin-bottom: 1rem;
        }

        .luna-memory-label {
          display: block;
          font-size: 0.875rem;
          font-weight: 500;
          color: var(--text-light);
          margin-bottom: 0.5rem;
        }

        .luna-memory-input {
          width: 100%;
          padding: 0.75rem 1rem;
          background: var(--input-bg);
          border: 1px solid var(--glass-border);
          border-radius: 10px;
          color: var(--text-color);
          font-size: 0.9375rem;
          transition: all 0.2s ease;
        }

        .luna-memory-input:focus {
          outline: none;
          border-color: var(--primary-color);
          background: rgba(15, 23, 42, 0.95);
        }

        .luna-memory-btn {
          padding: 0.75rem 1.5rem;
          background: var(--primary-color);
          color: white;
          border: none;
          border-radius: 10px;
          font-size: 0.9375rem;
          font-weight: 500;
          cursor: pointer;
          transition: all 0.2s ease;
        }

        .luna-memory-btn:hover {
          background: var(--primary-light);
          transform: translateY(-2px);
        }

        .luna-memory-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
          transform: none;
        }

        .luna-memory-entry {
          display: flex;
          align-items: flex-start;
          gap: 1rem;
          padding: 1rem;
          background: var(--input-bg);
          border: 1px solid var(--glass-border);
          border-radius: 12px;
          margin-bottom: 0.75rem;
        }

        .luna-memory-entry-content {
          flex: 1;
        }

        .luna-memory-entry-key {
          font-size: 0.95rem;
          font-weight: 600;
          color: var(--primary-color);
          margin-bottom: 0.25rem;
        }

        .luna-memory-entry-value {
          font-size: 0.875rem;
          color: var(--text-light);
          line-height: 1.5;
        }

        .luna-memory-entry-actions {
          display: flex;
          gap: 0.5rem;
        }

        .luna-memory-entry-btn {
          padding: 0.5rem;
          background: transparent;
          border: 1px solid var(--glass-border);
          border-radius: 8px;
          color: var(--text-light);
          cursor: pointer;
          transition: all 0.2s ease;
        }

        .luna-memory-entry-btn:hover {
          background: var(--primary-color);
          color: white;
          border-color: var(--primary-color);
        }

        .luna-memory-entry-btn.delete:hover {
          background: #ef4444;
          border-color: #ef4444;
        }

        .luna-memory-empty {
          text-align: center;
          padding: 3rem 1rem;
          color: var(--text-muted);
        }

        .luna-memory-empty-icon {
          width: 64px;
          height: 64px;
          margin: 0 auto 1rem;
          opacity: 0.5;
        }

        .luna-memory-loading {
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 3rem 1rem;
        }

        .luna-memory-loading-spinner {
          width: 32px;
          height: 32px;
          border: 3px solid var(--glass-border);
          border-top-color: var(--primary-color);
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        @media (max-width: 480px) {
          .luna-memory-header {
            padding: 1rem;
          }
          .luna-memory-main {
            padding: 1rem;
          }
          .luna-memory-title {
            font-size: 1.5rem;
          }
        }
      `}</style>

      <div className="luna-memory">
        <div className="luna-memory-header">
          <HamburgerMenu />
          <div className="luna-memory-logo">
            <div className="luna-memory-logo-icon">
              <img src={lunaAvatar} alt="Luna" />
            </div>
            <span className="luna-memory-logo-text">Luna</span>
          </div>
          <div className="luna-memory-spacer"></div>
        </div>

        <div className="luna-memory-main">
          <h1 className="luna-memory-title">Meine Erinnerungen</h1>

          {/* Add New Memory Card */}
          <div className="luna-memory-card">
            <h2 className="luna-memory-card-title">Neue Erinnerung</h2>
            <p className="luna-memory-card-desc">
              Füge eine neue Erinnerung hinzu, die Luna sich merken soll.
            </p>

            {!showAddForm ? (
              <button
                onClick={() => setShowAddForm(true)}
                className="luna-memory-btn"
              >
                + Erinnerung hinzufügen
              </button>
            ) : (
              <div>
                <div className="luna-memory-field">
                  <label className="luna-memory-label">Was soll ich mir merken?</label>
                  <input
                    type="text"
                    className="luna-memory-input"
                    placeholder="z.B. Lieblingsfarbe, Geburtstag, ..."
                    value={newKey}
                    onChange={(e) => setNewKey(e.target.value)}
                  />
                </div>
                <div className="luna-memory-field">
                  <label className="luna-memory-label">Wert</label>
                  <input
                    type="text"
                    className="luna-memory-input"
                    placeholder="z.B. Blau, 15. März, ..."
                    value={newValue}
                    onChange={(e) => setNewValue(e.target.value)}
                  />
                </div>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <button
                    onClick={handleCreate}
                    disabled={!newKey.trim() || !newValue.trim() || createMutation.isPending}
                    className="luna-memory-btn"
                    style={{ flex: 1 }}
                  >
                    {createMutation.isPending ? "Wird gespeichert..." : "Speichern"}
                  </button>
                  <button
                    onClick={() => {
                      setShowAddForm(false);
                      setNewKey("");
                      setNewValue("");
                    }}
                    className="luna-memory-btn"
                    style={{ flex: 1, background: 'transparent', border: '1px solid var(--glass-border)' }}
                  >
                    Abbrechen
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Memory List Card */}
          <div className="luna-memory-card">
            <h2 className="luna-memory-card-title">Gespeicherte Erinnerungen</h2>
            <p className="luna-memory-card-desc">
              {memoryData?.entries.length || 0} Erinnerungen gespeichert
            </p>

            {isLoading ? (
              <div className="luna-memory-loading">
                <div className="luna-memory-loading-spinner"></div>
              </div>
            ) : memoryData?.entries && memoryData.entries.length > 0 ? (
              <div>
                {memoryData.entries.map((entry) => (
                  <div key={entry.id} className="luna-memory-entry">
                    <div className="luna-memory-entry-content">
                      <div className="luna-memory-entry-key">{entry.key}</div>
                      {editingId === entry.id ? (
                        <input
                          type="text"
                          className="luna-memory-input"
                          value={editValue}
                          onChange={(e) => setEditValue(e.target.value)}
                          autoFocus
                        />
                      ) : (
                        <div className="luna-memory-entry-value">{entry.value}</div>
                      )}
                    </div>
                    <div className="luna-memory-entry-actions">
                      {editingId === entry.id ? (
                        <>
                          <button
                            onClick={handleSaveEdit}
                            className="luna-memory-entry-btn"
                            title="Speichern"
                          >
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                              <polyline points="20 6 9 17 4 12"></polyline>
                            </svg>
                          </button>
                          <button
                            onClick={handleCancelEdit}
                            className="luna-memory-entry-btn"
                            title="Abbrechen"
                          >
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                              <line x1="18" y1="6" x2="6" y2="18"></line>
                              <line x1="6" y1="6" x2="18" y2="18"></line>
                            </svg>
                          </button>
                        </>
                      ) : (
                        <>
                          <button
                            onClick={() => handleEdit(entry)}
                            className="luna-memory-entry-btn"
                            title="Bearbeiten"
                          >
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                              <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                              <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                            </svg>
                          </button>
                          <button
                            onClick={() => handleDelete(entry.id)}
                            className="luna-memory-entry-btn delete"
                            title="Löschen"
                          >
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                              <polyline points="3 6 5 6 21 6"></polyline>
                              <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                            </svg>
                          </button>
                        </>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="luna-memory-empty">
                <svg className="luna-memory-empty-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M12 2a10 10 0 0 1 7.07 17.07" />
                  <path d="M12 2a10 10 0 0 0-7.07 17.07" />
                  <circle cx="12" cy="12" r="3" fill="currentColor" />
                  <path d="M12 9v6" />
                  <path d="M9 12h6" />
                </svg>
                <p>Noch keine Erinnerungen gespeichert.</p>
                <p style={{ fontSize: '0.8rem', marginTop: '0.5rem' }}>
                  Chatte mit Luna und sie wird sich wichtige Dinge merken!
                </p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Delete Confirmation Dialog */}
      <AlertDialog open={!!deleteId} onOpenChange={(open) => !open && setDeleteId(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Erinnerung löschen?</AlertDialogTitle>
            <AlertDialogDescription>
              Diese Aktion kann nicht rückgängig gemacht werden.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Abbrechen</AlertDialogCancel>
            <AlertDialogAction onClick={confirmDelete}>Löschen</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </>
  );
}
