import { useEffect, useId, useMemo, useState } from 'react'
import './BmiBodyCard.css'

// Standard adult BMI categories. `min` is where each class starts.
const CLASSES = [
  { min: 0, label: 'Underweight' },
  { min: 18.5, label: 'Healthy weight' },
  { min: 25, label: 'Overweight' },
  { min: 30, label: 'Obesity Class I' },
  { min: 35, label: 'Obesity Class II' },
  { min: 40, label: 'Obesity Class III' },
]

// Scale shown under the number: 15 to 45, split at the class boundaries.
const SCALE_MIN = 15
const SCALE_MAX = 45
const SEGMENTS = [
  [15, 18.5],
  [18.5, 25],
  [25, 30],
  [30, 35],
  [35, 40],
  [40, 45],
]
const TICKS = [15, 18.5, 25, 30, 35, 40, 45]

const BODY_HEIGHT = 260

// Standard adult BMI ranges shown in the interpretation section (index matches CLASSES).
const RANGES = [
  { range: 'Below 18.5', label: 'Underweight' },
  { range: '18.5–24.9', label: 'Healthy weight' },
  { range: '25–29.9', label: 'Overweight' },
  { range: '30–34.9', label: 'Obesity Class I' },
  { range: '35–39.9', label: 'Obesity Class II' },
  { range: '40 and above', label: 'Obesity Class III' },
]

function getClassIndex(bmi) {
  let index = 0
  CLASSES.forEach((c, i) => {
    if (bmi >= c.min) index = i
  })
  return index
}

function usePrefersReducedMotion() {
  const [reduced, setReduced] = useState(
    () => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches,
  )
  useEffect(() => {
    const mq = window.matchMedia('(prefers-reduced-motion: reduce)')
    const onChange = (e) => setReduced(e.matches)
    mq.addEventListener('change', onChange)
    return () => mq.removeEventListener('change', onChange)
  }, [])
  return reduced
}

// Fixed values so server and client render the same markup.
const BUBBLES = Array.from({ length: 16 }, (_, i) => ({
  left: (i * 37 + 11) % 96,
  size: 6 + ((i * 7) % 14),
  duration: 7 + ((i * 5) % 8),
  delay: -((i * 3) % 12),
}))

export default function BmiBodyCard({ bmi, dateLabel, className = '' }) {
  const clipId = useId().replace(/:/g, '')
  const reducedMotion = usePrefersReducedMotion()

  const value = Number(bmi)
  const hasValue = Number.isFinite(value)
  const classIndex = getClassIndex(hasValue ? value : 0)
  const category = CLASSES[classIndex].label
  const target = hasValue ? Math.min(Math.max((value - SCALE_MIN) / (SCALE_MAX - SCALE_MIN), 0), 1) : 0

  // `fill` starts at 0 and moves to the target after mount, so the CSS
  // transition plays the rise. The number counts up in step with it.
  const [fill, setFill] = useState(0)
  const [shown, setShown] = useState(reducedMotion && hasValue ? value : 0)

  useEffect(() => {
    if (!hasValue) return undefined
    if (reducedMotion) {
      const id = requestAnimationFrame(() => {
        setFill(target)
        setShown(value)
      })
      return () => cancelAnimationFrame(id)
    }
    const start = performance.now()
    const duration = 1800
    let frame
    const id = requestAnimationFrame(() => setFill(target))
    const tick = (now) => {
      const p = Math.min((now - start) / duration, 1)
      const eased = 1 - Math.pow(1 - p, 3)
      setShown(value * eased)
      if (p < 1) frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => {
      cancelAnimationFrame(id)
      cancelAnimationFrame(frame)
    }
  }, [hasValue, value, target, reducedMotion])

  const bubbles = useMemo(() => BUBBLES, [])

  // Never render sample data: without a real, finite BMI the card renders nothing.
  if (!hasValue) return null

  return (
    <section
      className={`bmi-card ${className}`}
      style={{ '--fill': fill }}
      aria-label={`Body mass index ${value.toFixed(1)}, ${category}`}
    >
      <div className="bmi-bg" aria-hidden="true">
        <div className="bmi-flow" />
        <div className="bmi-orb bmi-orb--1" />
        <div className="bmi-orb bmi-orb--2" />
        <div className="bmi-orb bmi-orb--3" />
        {bubbles.map((b, i) => (
          <span
            key={i}
            className="bmi-bubble"
            style={{
              left: `${b.left}%`,
              width: b.size,
              height: b.size,
              animationDuration: `${b.duration}s`,
              animationDelay: `${b.delay}s`,
            }}
          />
        ))}
      </div>

      <div className="bmi-top">
        <h3 className="bmi-top__label">Understand Your BMI</h3>
        <p className="bmi-top__text">Body Mass Index (BMI) is an estimate based on your height and weight. It helps you understand your weight category.</p>
      </div>

      <div className="bmi-content">
        <div className="bmi-figure">
          <svg viewBox={`0 0 120 ${BODY_HEIGHT}`} aria-hidden="true">
            <defs>
              <clipPath id={clipId}>
                <circle cx="60" cy="26" r="18" />
                <rect x="32" y="50" width="56" height="94" rx="22" />
                <rect x="12" y="56" width="16" height="88" rx="8" />
                <rect x="92" y="56" width="16" height="88" rx="8" />
                <rect x="35" y="138" width="23" height="120" rx="11" />
                <rect x="62" y="138" width="23" height="120" rx="11" />
              </clipPath>
            </defs>
            <g clipPath={`url(#${clipId})`}>
              <rect width="120" height={BODY_HEIGHT} fill="rgba(255,255,255,.14)" />
              <g className="bmi-water">
                <g className="bmi-wave">
                  <path
                    d="M-120 0 Q-90 -7 -60 0 T0 0 T60 0 T120 0 T180 0 T240 0 V300 H-120Z"
                    fill="#d9b97a"
                  />
                </g>
              </g>
            </g>
          </svg>
        </div>

        <div className="bmi-info">
          <div className="bmi-label">BODY MASS INDEX</div>
          <div className="bmi-value">{shown.toFixed(1)}</div>
          <span className="bmi-pill">{category}</span>

          <div className="bmi-scale">
            {SEGMENTS.map(([from, to], i) => (
              <div
                key={from}
                className={`bmi-seg ${i === classIndex ? 'is-active' : ''}`}
                style={{ flex: to - from }}
              />
            ))}
            <div className="bmi-marker" />
          </div>
          <div className="bmi-ticks" aria-hidden="true">
            {TICKS.map((t) => (
              <span key={t}>{t}</span>
            ))}
          </div>

          <div className="bmi-note">{dateLabel || 'PERSONAL, NOT PRESCRIPTIVE'}</div>
          <div className="bmi-cta">View assessment <span aria-hidden="true">→</span></div>
        </div>
      </div>

      <div className="bmi-bottom">
        <h3 className="bmi-bottom__heading">How to Interpret Your BMI</h3>
        <ul className="bmi-ranges">
          {RANGES.map((r, i) => (
            <li key={r.label} className={`bmi-range ${i === classIndex ? 'is-active' : ''}`}>
              <span className="bmi-range__value">{r.range}</span>
              <span className="bmi-range__label">{r.label}</span>
            </li>
          ))}
        </ul>
        <p className="bmi-disclaimer">BMI is a screening measure, not a medical diagnosis. It does not directly measure body fat.</p>
      </div>
    </section>
  )
}