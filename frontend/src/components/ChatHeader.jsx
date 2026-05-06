// Tree-shakeable import
import Menu from 'lucide-react/dist/esm/icons/menu'
import styles from './ChatHeader.module.css'

const STATUS_CONFIG = {
  loading:  { color: '#8892b0', label: 'Connecting…' },
  online:   { color: '#4caf50', label: 'Online',   glow: '#4caf5055' },
  offline:  { color: '#e05252', label: 'Offline',  glow: '#e0525255' },
  thinking: { color: '#ffc107', label: 'Thinking…', glow: '#ffc10755', pulse: true },
}

export default function ChatHeader({ status, onMenuToggle }) {
  const cfg = STATUS_CONFIG[status] || STATUS_CONFIG.loading

  return (
    <header className={styles.header}>
      <button className={styles.menuBtn} onClick={onMenuToggle} aria-label="Toggle sidebar">
        <Menu size={20} />
      </button>

      <h1 className={styles.title}>AI Agent Chat</h1>

      <div className={styles.statusWrap}>
        <span
          className={`${styles.dot} ${cfg.pulse ? styles.pulse : ''}`}
          style={{ background: cfg.color, boxShadow: cfg.glow ? `0 0 7px ${cfg.glow}` : 'none' }}
          title={cfg.label}
        />
        <span className={styles.statusLabel}>{cfg.label}</span>
      </div>
    </header>
  )
}
