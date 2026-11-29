import { useMemo } from 'react'

export default function Background() {
  const particles = useMemo(
    () =>
      Array.from({ length: 26 }, (_, i) => ({
        id: i,
        left: Math.random() * 100,
        dur: 14 + Math.random() * 18,
        delay: -Math.random() * 30,
        size: 2 + Math.random() * 2,
      })),
    [],
  )
  return (
    <div className="bg-scene" aria-hidden>
      <div className="blob a" />
      <div className="blob b" />
      <div className="blob c" />
      {particles.map((p) => (
        <span
          key={p.id}
          className="particle"
          style={{ left: `${p.left}%`, animationDuration: `${p.dur}s`, animationDelay: `${p.delay}s`, width: p.size, height: p.size }}
        />
      ))}
    </div>
  )
}
