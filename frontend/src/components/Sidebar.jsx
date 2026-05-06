// Tree-shakeable imports - only load icons we use (saves ~590KB!)
import Calculator from 'lucide-react/dist/esm/icons/calculator'
import Search from 'lucide-react/dist/esm/icons/search'
import Clock from 'lucide-react/dist/esm/icons/clock'
import Trash2 from 'lucide-react/dist/esm/icons/trash-2'
import Bot from 'lucide-react/dist/esm/icons/bot'
import X from 'lucide-react/dist/esm/icons/x'
import styles from './Sidebar.module.css'

const TOOLS = [
  { icon: <Calculator size={15} />, label: 'Calculator' },
  { icon: <Search size={15} />,     label: 'Web Search' },
  { icon: <Clock size={15} />,      label: 'Date & Time' },
]

export default function Sidebar({ open, model, onClear, onClose }) {
  return (
    <>
      {/* Mobile overlay */}
      {open && <div className={styles.overlay} onClick={onClose} />}

      <aside className={`${styles.sidebar} ${open ? styles.open : ''}`}>
        <div className={styles.header}>
          <div className={styles.logo}>
            <Bot size={22} className={styles.logoIcon} />
            <span>LangChain Agent</span>
          </div>
          <button className={styles.closeBtn} onClick={onClose} aria-label="Close sidebar">
            <X size={16} />
          </button>
        </div>

        <section className={styles.section}>
          <p className={styles.label}>Tools Available</p>
          {TOOLS.map(t => (
            <div key={t.label} className={styles.toolBadge}>
              {t.icon}
              <span>{t.label}</span>
            </div>
          ))}
        </section>

        <section className={styles.section}>
          <p className={styles.label}>Model</p>
          <div className={styles.modelChip}>
            {model || 'Connecting…'}
          </div>
        </section>

        <div className={styles.footer}>
          <button className={styles.clearBtn} onClick={onClear}>
            <Trash2 size={15} />
            Clear Chat
          </button>
        </div>
      </aside>
    </>
  )
}
