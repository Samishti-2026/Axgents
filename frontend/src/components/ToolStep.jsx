import { useState } from 'react'
// Tree-shakeable imports
import Calculator from 'lucide-react/dist/esm/icons/calculator'
import Search from 'lucide-react/dist/esm/icons/search'
import Clock from 'lucide-react/dist/esm/icons/clock'
import Wrench from 'lucide-react/dist/esm/icons/wrench'
import ChevronDown from 'lucide-react/dist/esm/icons/chevron-down'
import ChevronUp from 'lucide-react/dist/esm/icons/chevron-up'
import styles from './ToolStep.module.css'

const TOOL_META = {
  calculator:           { icon: <Calculator size={13} />, label: 'Calculator' },
  web_search:           { icon: <Search size={13} />,     label: 'Web Search' },
  get_current_datetime: { icon: <Clock size={13} />,      label: 'Date & Time' },
}

export default function ToolStep({ step }) {
  const [expanded, setExpanded] = useState(false)
  const meta = TOOL_META[step.tool] || { icon: <Wrench size={13} />, label: step.tool }

  return (
    <div className={styles.step}>
      <button className={styles.header} onClick={() => setExpanded(e => !e)}>
        <span className={styles.icon}>{meta.icon}</span>
        <span className={styles.label}>Used <strong>{meta.label}</strong></span>
        <span className={styles.chevron}>
          {expanded ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
        </span>
      </button>

      {expanded && (
        <div className={styles.body}>
          <div className={styles.row}>
            <span className={styles.key}>Input</span>
            <pre className={styles.pre}>{String(step.input)}</pre>
          </div>
          <div className={styles.row}>
            <span className={styles.key}>Output</span>
            <pre className={styles.pre}>{String(step.output)}</pre>
          </div>
        </div>
      )}
    </div>
  )
}
