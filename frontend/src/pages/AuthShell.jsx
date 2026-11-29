import { motion } from 'framer-motion'
import { Brain, ShieldCheck, FileSearch, Sparkles } from 'lucide-react'

const perks = [
  { icon: FileSearch, t: 'Ask your documents', d: 'Grounded answers with page-level citations.' },
  { icon: ShieldCheck, t: 'Private by design', d: 'Your files and vectors are isolated per account.' },
  { icon: Sparkles, t: 'Multi-format', d: 'PDF, images (OCR), DOCX and TXT.' },
]

export default function AuthShell({ title, subtitle, children }) {
  return (
    <div className="min-h-full grid lg:grid-cols-2 items-center gap-10 px-6 py-10 max-w-6xl mx-auto">
      <motion.div initial={{ opacity: 0, x: -30 }} animate={{ opacity: 1, x: 0 }} className="hidden lg:block">
        <div className="w-14 h-14 rounded-2xl grid place-items-center glow-violet mb-6" style={{ background: 'linear-gradient(135deg,#8b5cf6,#22d3ee)' }}>
          <Brain size={30} />
        </div>
        <h1 className="text-5xl font-bold leading-tight tracking-tight">
          Turn documents <br /> into <span className="text-gradient">answers.</span>
        </h1>
        <p className="mt-4 text-white/55 max-w-md">DocuMind AI is your private knowledge workspace. Upload files, let AI index them, and chat with your own content.</p>
        <div className="mt-8 space-y-3 max-w-md">
          {perks.map(({ icon: Icon, t, d }, i) => (
            <motion.div key={t} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 + i * 0.1 }} className="glass rounded-2xl p-4 flex gap-4">
              <div className="w-10 h-10 shrink-0 rounded-xl grid place-items-center bg-cyan-400/10 text-cyan-300"><Icon size={19} /></div>
              <div><p className="font-medium">{t}</p><p className="text-sm text-white/50">{d}</p></div>
            </motion.div>
          ))}
        </div>
      </motion.div>

      <div style={{ perspective: 1000 }} className="w-full max-w-md mx-auto">
        <motion.div
          initial={{ opacity: 0, rotateY: -12, y: 20 }}
          animate={{ opacity: 1, rotateY: 0, y: 0 }}
          transition={{ type: 'spring', stiffness: 120, damping: 16 }}
          className="glass glow-violet rounded-3xl p-8"
        >
          <h2 className="text-2xl font-bold">{title}</h2>
          <p className="text-sm text-white/50 mt-1 mb-6">{subtitle}</p>
          {children}
        </motion.div>
      </div>
    </div>
  )
}
