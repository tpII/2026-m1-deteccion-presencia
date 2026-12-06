import { UserCheck, UserX } from 'lucide-react';

export function PresenceBadge({ presence }: { presence: boolean }) {
  const badgeStyle = { padding: '0.35rem 0.8rem', fontSize: '0.82rem' };

  if (presence) {
    return (
      <span className="glass-badge presence-active" style={{ ...badgeStyle, fontWeight: 600 }}>
        <UserCheck size={14} />
        <span>PRESENCIA</span>
      </span>
    );
  }

  return (
    <span className="glass-badge presence-inactive" style={{ ...badgeStyle, fontWeight: 500 }}>
      <UserX size={14} />
      <span>AUSENCIA</span>
    </span>
  );
}
